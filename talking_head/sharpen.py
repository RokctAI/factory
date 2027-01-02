"""Sharpen the lower face of a talking-face clip, without any face-drawing model.

MuseTalk draws lips at 256x256 and smears everything round them: a beard looks painted.
  - The lips and teeth: Real-ESRGAN (BSD-3-Clause, code and weights) draws them larger
    and sharper, and they come back to size.
  - Round the lips: the fine detail (hairs, pores) of LivePortrait's own frame, which
    still holds the portrait's, is laid over MuseTalk's colours and shapes.
Only the mouth and chin change, with a soft edge; eyes and identity stay exactly as
LivePortrait drew them.

GFPGAN did this until January 2027; its licence names two parts by others that are for
non-commercial use only.

  python sharpen.py lips.mp4 out.mp4 face.mp4
<face.mp4> is LivePortrait's clip that the lips were drawn on, frame for frame.
Needs LP_SRC and FACE_DETECTOR (face_finder.py) and SHARPEN_WEIGHTS (setup.sh)."""
import os, sys, time
import numpy as np, cv2, torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0, os.environ['LP_SRC'])
from src.utils.face_analysis_diy import FaceAnalysisDIY

FFHQ5 = np.array([[192.98138, 239.94708], [318.90277, 240.1936], [256.63416, 314.01935],
                  [201.26117, 371.41043], [313.08905, 371.15118]], np.float32)


class Compact(nn.Module):
    """realesr-general-x4v3: plain convolutions, then four times the size."""
    def __init__(self, feat=64, convs=32, up=4):
        super().__init__(); self.up = up
        body = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(feat)]
        for _ in range(convs):
            body += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(feat)]
        self.body = nn.ModuleList(body + [nn.Conv2d(feat, 3 * up * up, 3, 1, 1)])

    def forward(self, x):
        y = x
        for m in self.body:
            y = m(y)
        return F.pixel_shuffle(y, self.up) + F.interpolate(x, scale_factor=self.up, mode='nearest')


def load(path):
    """Half the model that smooths noise away, half the one that leaves it: the first alone
    made skin look like wax and drew black lines between the teeth (tried 2 January 2027)."""
    both = [torch.load(os.path.join(os.path.dirname(path), f), map_location='cpu', weights_only=True)['params']
            for f in (os.path.basename(path), 'realesr-general-wdn-x4v3.pth')]
    net = Compact(); net.load_state_dict({k: (both[0][k] + both[1][k]) / 2 for k in both[0]})
    return net.eval()


def sharpen(net, bgr):
    """The same picture at the same size, drawn four times larger and brought back."""
    x = torch.from_numpy(bgr[:, :, ::-1].copy()).permute(2, 0, 1)[None].float() / 255
    with torch.no_grad():
        y = net(F.pad(x, (8, 8, 8, 8), mode='reflect'))[0].clamp(0, 1)
    y = (y[:, 32:-32, 32:-32].permute(1, 2, 0).numpy()[:, :, ::-1] * 255)
    return cv2.resize(y, bgr.shape[1::-1], interpolation=cv2.INTER_AREA)


def mouth_mask():
    yy, xx = np.mgrid[0:512, 0:512]
    m = (((xx - 256) / 150.) ** 2 + ((yy - 390) / 115.) ** 2 <= 1).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 18)


LIPS = list(range(48, 84))      # the outer edge of the lips in the 203 points


def lips_mask(shape, faces):
    """1 where either frame has lips: their old and new edges must not both show."""
    m = np.zeros(shape[:2], np.float32); wide = 0
    for f in faces:
        p = f['landmark_2d_106'][LIPS]; wide = max(wide, np.ptp(p[:, 0]))
        cv2.fillPoly(m, [cv2.convexHull(p.round().astype(np.int32))], 1.)
    r = max(3, int(wide * .09)); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.GaussianBlur(cv2.dilate(m, k), (0, 0), r * .45)


def fine(bgr, s):
    x = bgr.astype(np.float32); return x - cv2.GaussianBlur(x, (0, 0), s)


def main(src, dst, drawn_on):
    torch.set_num_threads(int(os.environ.get('TORCH_THREADS', os.cpu_count() or 4)))
    fa = FaceAnalysisDIY(); net = load(os.environ['SHARPEN_WEIGHTS']); mask = mouth_mask()
    cap, own = cv2.VideoCapture(src), cv2.VideoCapture(drawn_on); fps = cap.get(cv2.CAP_PROP_FPS)
    W, H = int(cap.get(3)), int(cap.get(4))
    out = cv2.VideoWriter(dst, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
    n = 0; t0 = time.time()
    while True:
        (ok, f), (ok2, g) = cap.read(), own.read()
        if not ok:
            break
        there, before = fa.get(f), fa.get(g) if ok2 else []
        if there and before:
            A, _ = cv2.estimateAffinePartial2D(there[0]['kps'].astype(np.float32), FFHQ5, method=cv2.LMEDS)
            mb = cv2.warpAffine(mask, cv2.invertAffineTransform(A), (W, H))
            lips = lips_mask(f.shape, (there[0], before[0]))[..., None]
            s = W / 160.                               # finer than this is hair and skin, coarser is shape
            r = (f + fine(g, s) - fine(f, s)) * (1 - lips)
            ys, xs = np.nonzero(lips[..., 0] > .002); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            r[y0:y1, x0:x1] += sharpen(net, f[y0:y1, x0:x1]) * lips[y0:y1, x0:x1]
            f = (f * (1 - mb[..., None]) + r * mb[..., None]).clip(0, 255).astype(np.uint8)
        out.write(f); n += 1
    out.release()
    print(f'sharpened {n} frames, {(time.time() - t0) / max(n, 1):.1f} s/frame')


if __name__ == '__main__':
    main(*sys.argv[1:4])
