"""Does the mouth match the voice? Numbers for one clip, no picture kept.
  python sync_check.py clip.mp4 voice16k.wav letters.json [--crop x0,y0,x1,y1] [--start s]
 - shut: of the m, b and p in the line, how many find the lips shut (gap under 4 % of the mouth's width)
 - lag: how late the lips are against the letters (ms; minus = early)
 - judge: SyncNet's own offset (ms) and confidence, when SYNCNET_SRC and SYNCNET_WEIGHTS are set.
   Only a ruler: nothing of it goes into a face.
 - beard: how much the chin and cheeks flicker where the skin itself doesn't move (grey levels)"""
import os, sys, json, argparse
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.environ['LP_SRC']); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_finder import FaceAnalysisDIY
OPEN = {'a': 1, 'o': .8, 'e': .6, 'i': .6, 'u': .4, 'y': .5, 'l': .5, 'r': .4, 'h': .5, 'm': 0, 'b': 0, 'p': 0, 'f': .1, 'v': .1, 'w': .2}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('clip'); ap.add_argument('wav'); ap.add_argument('letters')
    ap.add_argument('--crop'); ap.add_argument('--start', type=float, default=0); ap.add_argument('--name', default='')
    a = ap.parse_args(); L = json.load(open(a.letters)); y, sr = sf.read(a.wav, dtype='float32')
    cap = cv2.VideoCapture(a.clip); F = []; N = int(len(y) / sr * 25); k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        k += 1
        if k <= round(a.start * 25): continue
        if a.crop: x0, y0, x1, y1 = map(int, a.crop.split(',')); f = f[y0:y1, x0:x1]
        F.append(f)
        if len(F) >= N: break
    fa = FaceAnalysisDIY(); P = np.stack([fa.get(f)[0]['landmark_2d_106'] for f in F])
    gap = np.linalg.norm(P[:, 90] - P[:, 102], axis=1) / np.linalg.norm(P[:, 48] - P[:, 66], axis=1)
    n = len(gap); r = dict(name=a.name, frames=n, gap_low=float(np.percentile(gap, 5)), gap_high=float(np.percentile(gap, 95)))
    mbp = [(c, s, e) for c, s, e in L if c in 'mbp' and s * 25 < n - 1]
    low = [float(gap[max(0, int((s - .1) * 25)):int((e + .06) * 25) + 1].min()) for c, s, e in mbp]
    r['mbp'] = len(low); r['shut'] = int(sum(g < .04 for g in low)); r['mbp_gap'] = float(np.mean(low))
    t = np.arange(n) / 25.; want = np.zeros(n)
    for c, s, e in L:
        want = np.maximum(want, OPEN.get(c, .3) * np.exp(-.5 * ((t - (s + e) / 2) / .05) ** 2))
    lags = np.arange(-10, 11); sm = lambda v: (v - v.mean()) / (v.std() + 1e-9); g2 = sm(gap)
    cc = [float((sm(np.roll(want, l))[10:-10] * g2[10:-10]).mean()) for l in lags]
    r['lag_ms'] = int(lags[int(np.argmax(cc))] * 40); r['match'] = max(cc); r['match_at_0'] = cc[10]
    # head and beard
    nose = P[:, 201]; r['head_move_px'] = float(np.linalg.norm(nose - nose.mean(0), axis=1).mean()); r['face_w'] = float(np.ptp(P[0, :, 0]))
    dis = cv2.DISOpticalFlow_create(1); G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]; h, w = G[0].shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); fl_, soft = [], []
    for i in range(1, n, 2):
        v = dis.calc(G[i], G[i - 1], None); back = cv2.remap(G[i - 1], gx + v[..., 0], gy + v[..., 1], cv2.INTER_LINEAR)
        m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [cv2.convexHull(P[i, 108:145].astype(np.int32))], 1)
        m[:int(P[i, 201, 1])] = 0; lips = np.zeros_like(m); cv2.fillPoly(lips, [cv2.convexHull(P[i, 48:108].astype(np.int32))], 1)
        m &= 1 - cv2.dilate(lips, np.ones((5, 5), np.uint8))
        fl_.append(float(np.abs(back.astype(np.float32) - G[i])[m > 0].mean())); soft.append(float(cv2.Laplacian(G[i].astype(np.float32), cv2.CV_32F)[m > 0].std()))
    r['beard_flicker'] = float(np.mean(fl_)); r['beard_fine'] = float(np.mean(soft))
    say = lambda q: print(json.dumps({k: round(v, 3) if isinstance(v, float) else v for k, v in q.items()}), flush=True)
    say(r)
    if os.environ.get('SYNCNET_SRC'):
        say(dict(name=a.name, **judge(F, P, y)))


class TensorsOnly:
    """torch.load for SyncNet's old file format, letting through tensors and nothing that runs code."""
    import pickle as _p
    PickleError, UnpicklingError = _p.PickleError, _p.UnpicklingError

    class Unpickler(_p.Unpickler):
        def find_class(self, module, name):
            if (module, name) == ('collections', 'OrderedDict') or (module == 'torch._utils' and name.startswith('_rebuild_tensor')) \
                    or (module in ('torch', 'torch.cuda') and name.endswith('Storage')):
                return super().find_class('torch' if module == 'torch.cuda' else module, name)
            raise TensorsOnly.UnpicklingError(f'{module}.{name} is not allowed')

    @classmethod
    def load(cls, f, **k):
        return cls.Unpickler(f, **k).load()


def judge(F, P, y):
    import torch
    from python_speech_features import mfcc
    sys.path.insert(0, os.environ['SYNCNET_SRC']); from SyncNetModel import S
    net = S(num_layers_in_fc_layers=1024); net.load_state_dict(torch.load(os.environ['SYNCNET_WEIGHTS'], map_location='cpu', weights_only=False, pickle_module=TensorsOnly)); net.eval()
    lo, hi = P.min(1), P.max(1); hi_, lo_ = np.median(hi, 0), np.median(lo, 0)
    lo_[1] -= .25 * (hi_[1] - lo_[1]); bs = max(hi_ - lo_) / 2; mx, my = (hi_ + lo_) / 2; cs = .4
    im = []
    for f in F:
        b = int(bs * (1 + 2 * cs)); q = cv2.copyMakeBorder(f, b, b, b, b, cv2.BORDER_CONSTANT, value=(110, 110, 110))
        c = q[int(b + my - bs):int(b + my + bs * (1 + 2 * cs)), int(b + mx - bs * (1 + cs)):int(b + mx + bs * (1 + cs))]
        im.append(cv2.resize(c, (224, 224)))
    V = torch.from_numpy(np.stack(im).transpose(3, 0, 1, 2)[None].astype(np.float32))
    M = torch.from_numpy(mfcc((y * 32767).astype(np.int16), 16000).T[None, None].astype(np.float32))
    last = min(len(im), len(y) // 640) - 5; A, B = [], []
    with torch.no_grad():
        for i in range(0, last, 20):
            s = range(i, min(last, i + 20))
            A.append(net.forward_lip(torch.cat([V[:, :, v:v + 5] for v in s]))); B.append(net.forward_aud(torch.cat([M[..., v * 4:v * 4 + 20] for v in s])))
    A, B = torch.cat(A), torch.cat(B); k = 15; Bp = torch.nn.functional.pad(B, (0, 0, k, k))
    d = torch.stack([torch.nn.functional.pairwise_distance(A[[i]].repeat(2 * k + 1, 1), Bp[i:i + 2 * k + 1]) for i in range(len(A))], 1).mean(1)
    j = int(d.argmin()); return dict(judge_offset_ms=(k - j) * 40, judge_conf=float(d.median() - d[j]), judge_dist=float(d[j]))


if __name__ == '__main__':
    main()
