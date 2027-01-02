"""Draw a talking line as one moving face: head, eyes, brows, cheeks, jaw, beard and lips together.

Ditto (Ant Group, Apache-2.0) turns the voice into movement; LivePortrait (MIT) draws the
portrait with that movement. Of Ditto only its movement model and its ear (HuBERT) are
loaded; its InsightFace parts are never fetched.

  python whole_face.py --portrait card.webp --wav voice16k.wav --letters letters.json --out dir
      [--lips .95] [--head .85] [--face .8] [--seed 5] ...
The settings stand as Ray chose them on 2 January 2027 ("2 it is then").
Writes dir/f_00000.png ... (25 a second, head-and-shoulders 3:4), dir/base.png, the same
cut of the portrait itself, and dir/motion.npz. The first and the last frame are the portrait.
Needs LP_SRC, FACE_DETECTOR (setup.sh), DITTO_SRC and DITTO_WEIGHTS."""
import os, sys, json, pickle, argparse, time
import numpy as np, cv2, torch, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FPS, QUIET, TAIL = 25, 10, 14             # frames of silence put before the line (the face at rest) and drawn after it
LIPS, EYES = [6, 12, 14, 17, 19, 20], [11, 13, 15, 16, 18]


class OnlyNumbers(pickle.Unpickler):
    """Ditto's settings come as a pickle, which can run code: let numpy arrays through, nothing else."""
    def find_class(self, module, name):
        if (module, name) in {(m, n) for m in ('numpy', 'numpy.core.multiarray', 'numpy._core.multiarray')
                              for n in ('ndarray', 'dtype', '_reconstruct', 'scalar')}:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f'{module}.{name} is not allowed')


def degrees(p):
    p = np.asarray(p, np.float32).reshape(1, -1)
    if p.shape[1] != 66:
        return float(p[0, 0])
    e = np.exp(p - p.max()); return float((e / e.sum() * np.arange(66)).sum() * 3 - 97.5)


def at_rest(f, calm, close):
    """Who smiles with the teeth showing in the portrait can't shut the lips on m, b and p from there.
    Returns the lips at rest: (expression, push of the points), None for who rests with closed lips."""
    L = f.crop['lmk_crop']; gap = float(np.linalg.norm(L[90] - L[102]) / np.linalg.norm(L[48] - L[66]))
    if gap < .04 or not (calm or close):
        return None
    with torch.no_grad():
        push = f.w.retarget_lip(f.x_s, torch.tensor([[gap, 0.]], dtype=torch.float32)).reshape(1, 21, 3).float()
    return calm, push * close


def movement(raw, wav, seed, steps):
    """Ditto: the voice -> [frames] of expression (21x3) and head pose, as differences from rest."""
    src, w = os.environ['DITTO_SRC'], os.environ['DITTO_WEIGHTS']
    sys.path.insert(0, src)
    from core.atomic_components.audio2motion import Audio2Motion
    from core.atomic_components.condition_handler import ConditionHandler
    from core.atomic_components.wav2feat import Wav2Feat
    cfg = OnlyNumbers(open(f'{w}/ditto_cfg/v0.4_hubert_cfg_pytorch.pkl', 'rb')).load()
    d = cfg['default_kwargs']
    torch.manual_seed(seed); np.random.seed(seed)
    ear = Wav2Feat(w2f_cfg=dict(model_path=f'{w}/ditto_pytorch/aux_models/hubert_streaming_fix_kv.onnx', device='cpu'), w2f_type='hubert')
    y, sr = sf.read(wav, dtype='float32'); assert sr == 16000
    n = int(np.ceil(len(y) / sr * FPS)) + TAIL
    y = np.concatenate([np.zeros(QUIET * 640, np.float32), y, np.zeros((TAIL + 8) * 640, np.float32)])
    heard = ear.wav2feat(y, 16000)
    cond = ConditionHandler(use_emo=True, use_sc=True, use_eye_open=True, use_eye_ball=True, seq_frames=80)
    cond.setup({'x_s_info_lst': [raw], 'sc': raw['kp'].flatten()}, d['emo'], eye_f0_mode=False, ch_info=d['ch_info'])
    a2m = Audio2Motion(dict(model_path=f'{w}/ditto_pytorch/models/lmdm_v0.4_hubert.pth', device='cpu',
                            motion_feat_dim=265, audio_feat_dim=1103, seq_frames=80))
    a2m.lmdm.model.device = 'cpu'                                             # it starts out as 'cuda', whatever it is told
    a2m.setup(cond.x_s_info_0, overlap_v2=d['overlap_v2'], fix_kp_cond=d['fix_kp_cond'], fix_kp_cond_dim=d['fix_kp_cond_dim'],
              sampling_timesteps=steps, online_mode=False, v_min_max_for_clip=d['v_min_max_for_clip'], smo_k_d=d['smo_k_d'])
    C = cond(heard, 0); seq = None
    for i in range(0, len(C), a2m.valid_clip_len):
        c = C[i:i + 80]; c = np.concatenate([c, np.repeat(c[-1:], 80 - len(c), 0)]) if len(c) < 80 else c
        seq = a2m(c[None].astype(np.float32), seq)
    seq = a2m._smo(seq[:, :len(C)], 0, len(C))
    info = a2m.cvt_fmt(seq)
    exp = np.stack([i['exp'].reshape(21, 3) for i in info])
    pose = np.array([[degrees(i[k]) for k in ('pitch', 'yaw', 'roll')] + list(i['t'].reshape(3)[:2]) + [float(i['scale'].reshape(-1)[0])] for i in info])
    rest = slice(2, QUIET - 2)
    exp -= exp[rest].mean(0); pose -= pose[rest].mean(0)
    ratio = float(d['ch_info']['x_s_info_lst'][0]['scale'].reshape(-1)[0]) / float(raw['scale'].reshape(-1)[0])
    return exp[QUIET:QUIET + n] * ratio, pose[QUIET:QUIET + n] * np.array([ratio] * 3 + [1] * 3), np.asarray(d['delta_eye_arr']).reshape(-1, 21, 3), y[QUIET * 640:]


def ends(n, lead, out):
    """1 while the line is spoken, easing from 0 over the first `lead` frames and back to 0 over the last `out`:
    every clip starts and stops on the portrait itself, which the app shows between lines."""
    i = np.arange(n); k = np.clip(np.minimum(i / lead, (n - 1 - i) / out), 0, 1); return k * k * (3 - 2 * k)


def blinks(n, eye, seed):
    """Uneven blinks, one now and then doubled, none in the first or last half second."""
    r = np.random.default_rng(seed); out = np.zeros((n, 21, 3)); at = []; t = int(r.integers(20, 45))
    while t < n - len(eye) - 8:
        at.append(t); out[t:t + len(eye)] = eye
        t += len(eye) + (int(r.integers(3, 8)) if r.random() < .15 else int(r.integers(45, 120)))
    return out, at


def closures(letters, y, n):
    """How far the lips must be shut, 0..1 a frame: on every m, b and p, at the moment within the
    letter's own span when the hiss and ring of the voice dip (shut lips muffle it)."""
    import scipy.signal as S
    hp = S.sosfiltfilt(S.butter(4, 1200, 'hp', fs=16000, output='sos'), y)
    hop = 80                                                                  # 5 ms
    e = np.sqrt(np.convolve(hp ** 2, np.ones(320) / 320, 'same'))[::hop]
    w = np.zeros(n); at = []
    for i, (c, s, t) in enumerate(letters):
        if c not in 'mbp' or (c == 'p' and i + 1 < len(letters) and letters[i + 1][0] == 'h' and letters[i + 1][1] - t < .05):
            continue
        a, b = int((s - .09) / .005), int((t + .03) / .005); a = max(a, 0)
        if b <= a: continue
        m = (a + int(np.argmin(e[a:b]))) * .005; at.append((c, round(m, 3)))
        f = np.arange(n) / FPS
        w = np.maximum(w, np.clip(1.55 - np.abs(f - m) / .05, 0, 1))          # shut for two or three frames, 40 ms either way to get there
    return w, at


def body(im, t, head, neck, breath):
    """The shoulders live too: they breathe, and follow the head a little (`head`: its way from rest,
    in pixels). Nothing above `neck` (a row) moves, so the face stays as it was drawn."""
    h, w = im.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    k = np.clip((gy - neck) / (h * .16), 0, 1); k = k * k * (3 - 2 * k)
    up = breath * h * (.0022 * np.sin(2 * np.pi * t / 3.9) + .0009 * np.sin(2 * np.pi * t / 9.1 + 1)) - head[1] * .12
    return cv2.remap(im, np.float32(gx - k * head[0] * .22), np.float32(gy + k * up), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--portrait', required=True); ap.add_argument('--wav', required=True)
    ap.add_argument('--letters', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--lips', type=float, default=.95); ap.add_argument('--head', type=float, default=.85)
    ap.add_argument('--face', type=float, default=.8); ap.add_argument('--seed', type=int, default=5)
    ap.add_argument('--close', type=float, default=1.); ap.add_argument('--detail', type=float, default=1.)
    ap.add_argument('--calm', type=float, default=.5); ap.add_argument('--calm-close', type=float, default=.8)
    ap.add_argument('--body', type=float, default=1.)
    ap.add_argument('--steps', type=int, default=50); ap.add_argument('--width', type=int, default=480)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); t0 = time.time()
    from lpcore import Face
    from src.utils.crop import paste_back
    f = Face(a.portrait)
    x = f.w.prepare_source(f.crop['img_crop_256x256'])
    with torch.no_grad():
        raw = {k: v.float().cpu().numpy() for k, v in f.w.motion_extractor(x).items()}
    rest_lips = at_rest(f, a.calm, a.calm_close)
    if rest_lips:                                                             # the voice moves a calm mouth, not a laughing one
        e = raw['exp'].reshape(1, 21, 3).copy(); e[0, LIPS] *= 1 - rest_lips[0]; raw['exp'] = e.reshape(raw['exp'].shape)
    dexp, dpose, eye, y = movement(raw, a.wav, a.seed, a.steps)
    n = len(dexp); print(f'movement: {n} frames in {time.time() - t0:.0f}s', flush=True)
    bl, when = blinks(n, eye, [a.seed, n])   # no two lines blink alike
    calmer = ends(n, 6, 9)
    speak, sway = ends(n, 4, TAIL - 4), ends(n, 15, TAIL + 8)
    dexp *= speak[:, None, None]; dpose *= sway[:, None]
    shut, at = closures(json.load(open(a.letters)), y, n)
    gain = np.full((21, 1), a.face); gain[LIPS] = a.lips; gain[EYES] = 0
    move = dexp * gain
    press = np.zeros((21, 3)); press[19, 1] = -.006                           # a touch tighter than the portrait's own closed lips
    s = (shut * a.close)[:, None, None]; lip = np.zeros((21, 1)); lip[LIPS] = 1
    move = move * (1 - s * lip) + press * s + bl
    np.savez(os.path.join(a.out, 'motion.npz'), exp=move, pose=dpose, shut=shut, blinks=when, closures=np.array([m for _, m in at]))
    x0, y0, x1, y1 = f.view_box(); W = a.width // 2 * 2; H = int(W * 4 / 3) // 2 * 2
    still = cv2.resize(f.img[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_AREA); touch = ends(n, 3, 5)
    cv2.imwrite(os.path.join(a.out, 'base.png'), cv2.cvtColor(still, cv2.COLOR_RGB2BGR))
    own = cv2.resize(f.crop['img_crop'], (512, 512)).astype(np.float32)
    grey = lambda im: cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    draw = lambda xd: f.w.parse_output(f.w.warp_decode(f.f3d, f.x_s, xd)['out'])[0]
    # the chin's row and how far the head goes, in the picture's own pixels (the shoulders follow late)
    chin = f.crop.get('lmk_crop'); M = f.crop['M_c2o']
    chin = float(np.asarray(chin)[:, 1].max()) if chin is not None else 380.
    neck = ((M[:2, :2] @ np.array([256., chin]) + M[:2, 2])[1] - y0) * H / (y1 - y0) + H * .02
    px = np.linalg.norm(M[:2, 0]) * 512 * W / (x1 - x0)
    way = np.stack([dpose[:, 1] * -.002 * px * a.head, dpose[:, 0] * .002 * px * a.head], 1); past = way[0].copy(); slow = []
    for v in way:
        past = past * .8 + v * .2; slow.append(past.copy())
    way = np.stack(slow)
    with torch.no_grad():
        rest = draw(f.w.stitching(f.x_s, f.x_s.clone())); missing = own - rest.astype(np.float32)   # what the drawing lost of the portrait
        flow_of = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); past = None
        gx, gy = np.meshgrid(np.arange(512, dtype=np.float32), np.arange(512, dtype=np.float32))
        for i in range(n):
            kp = dict(f.kp); own_exp = f.kp['exp'].clone(); push = 0
            if rest_lips:                                                     # from the portrait's smile into the calm mouth, and back at the end
                k = calmer[i]
                own_exp[0, LIPS] *= 1 - rest_lips[0] * k; push = rest_lips[1] * k
            kp['exp'] = own_exp + torch.tensor(move[i][None], dtype=torch.float32)
            pitch, yaw = dpose[i, 0] * a.head, dpose[i, 1] * a.head
            for j, v in ((11, 0), (15, 0)):                                   # the eyes stay on the pupil while the head turns
                kp['exp'][0, j, 0] += yaw * .26 * .00085; kp['exp'][0, j, 1] += pitch * .28 * -.001
            for k, v in zip(('pitch', 'yaw', 'roll'), dpose[i, :3]): kp[k] = f.kp[k] + float(v * a.head)
            kp['t'] = f.kp['t'].clone(); kp['t'][0, :2] += torch.tensor(dpose[i, 3:5] * a.head, dtype=torch.float32)
            kp['scale'] = f.kp['scale'] + float(dpose[i, 5] * a.head * .5)   # half: leaning in, not growing
            im = draw(f.w.stitching(f.x_s, f.w.transform_keypoint(kp) + push))
            if a.detail:
                # the portrait's own fine detail (beard, pores) rides on the moving skin: where did each spot come from?
                fl = cv2.GaussianBlur(flow_of.calc(grey(im), grey(rest), None), (0, 0), 4)
                fl = fl if past is None else .5 * past + .5 * fl; past = fl
                mx, my = gx + fl[..., 0], gy + fl[..., 1]
                off = np.abs(cv2.remap(rest, mx, my, cv2.INTER_LINEAR).astype(np.float32) - im).max(2)
                sure = np.clip(1.6 - cv2.GaussianBlur(cv2.dilate(off, np.ones((5, 5))), (0, 0), 3) / 22, 0, 1)[..., None]
                im = (im + a.detail * sure * cv2.remap(missing, mx, my, cv2.INTER_LINEAR)).clip(0, 255).astype(np.uint8)
            full = paste_back(im, f.crop['M_c2o'], f.img, f.mask)[y0:y1, x0:x1]
            full = cv2.resize(full, (W, H), interpolation=cv2.INTER_AREA)
            if a.body:
                full = body(full, i / FPS, way[i] * sway[i] * a.body, neck, sway[i] * a.body)
            k = touch[i]
            full = (full * k + still * (1 - k)).round().astype(np.uint8) if k < 1 else full   # the last step onto the portrait
            cv2.imwrite(os.path.join(a.out, f'f_{i:05d}.png'), cv2.cvtColor(full, cv2.COLOR_RGB2BGR))
    print(f'drawn: {n} frames, {(time.time() - t0) / n:.1f} s a frame in all, {len(at)} closures, {len(when)} blinks')


if __name__ == '__main__':
    main()
