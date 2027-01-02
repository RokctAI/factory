"""Sharpen the mouth of a talking-face clip with Real-ESRGAN (BSD-3-Clause, code and weights).

MuseTalk draws lips at 256x256, so they look soft when the face is shown large.
Each frame: find the face's points, draw the lower face again larger and sharper,
bring it back to size, and paste back ONLY the mouth and chin with a soft mask, so the
eyes and identity stay exactly as LivePortrait drew them.

GFPGAN did this until January 2027; its licence names two parts by others that are for
non-commercial use only.

  python sharpen.py in.mp4 out.mp4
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


def main(src, dst):
    torch.set_num_threads(int(os.environ.get('TORCH_THREADS', os.cpu_count() or 4)))
    fa = FaceAnalysisDIY(); net = load(os.environ['SHARPEN_WEIGHTS']); mask = mouth_mask()
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
    W, H = int(cap.get(3)), int(cap.get(4))
    out = cv2.VideoWriter(dst, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
    n = 0; t0 = time.time()
    while True:
        ok, f = cap.read()
        if not ok:
            break
        faces = fa.get(f)
        if faces:
            A, _ = cv2.estimateAffinePartial2D(faces[0]['kps'].astype(np.float32), FFHQ5, method=cv2.LMEDS)
            mb = cv2.warpAffine(mask, cv2.invertAffineTransform(A), (W, H))
            ys, xs = np.nonzero(mb > .002); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            m = mb[y0:y1, x0:x1, None]; part = f[y0:y1, x0:x1]
            f[y0:y1, x0:x1] = (part * (1 - m) + sharpen(net, part) * m).clip(0, 255).astype(np.uint8)
        out.write(f); n += 1
    out.release()
    print(f'sharpened {n} frames, {(time.time() - t0) / max(n, 1):.1f} s/frame')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
