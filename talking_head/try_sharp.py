"""TEMPORARY: ways to sharpen, on the same undrawn lips."""
import os, sys, types, glob, urllib.request, time, importlib.util
import numpy as np, cv2, torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sharpen as S
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); tmp = os.environ['RUNNER_TEMP']
def get(u):
    p = os.path.join(tmp, u.rsplit('/', 1)[1]); os.path.exists(p) or urllib.request.urlretrieve(u, p); return p
RE = 'https://github.com/xinntao/Real-ESRGAN/releases/download/'
a = torch.load(os.environ['SHARPEN_WEIGHTS'], map_location='cpu', weights_only=True)['params']
b = torch.load(get(RE + 'v0.2.5.0/realesr-general-wdn-x4v3.pth'), map_location='cpu', weights_only=True)['params']
def compact(k):
    n = S.Compact(); n.load_state_dict({q: k * a[q] + (1 - k) * b[q] for q in a}); return n.eval()
class RDB(nn.Module):
    def __init__(s):
        super().__init__()
        for i in range(5): setattr(s, f'conv{i+1}', nn.Conv2d(64 + 32 * i, 32 if i < 4 else 64, 3, 1, 1))
    def forward(s, x):
        xs = [x]
        for i in range(4): xs.append(F.leaky_relu(getattr(s, f'conv{i+1}')(torch.cat(xs, 1)), .2))
        return s.conv5(torch.cat(xs, 1)) * .2 + x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1, s.rdb2, s.rdb3 = RDB(), RDB(), RDB()
    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * .2 + x
class X2(nn.Module):
    def __init__(s):
        super().__init__(); s.conv_first = nn.Conv2d(12, 64, 3, 1, 1); s.body = nn.Sequential(*[RRDB() for _ in range(23)])
        for n in ('conv_body', 'conv_up1', 'conv_up2', 'conv_hr'): setattr(s, n, nn.Conv2d(64, 64, 3, 1, 1))
        s.conv_last = nn.Conv2d(64, 3, 3, 1, 1)
    def forward(s, x):
        l = lambda v: F.leaky_relu(v, .2)
        f = s.conv_first(F.pixel_unshuffle(x, 2)); f = f + s.conv_body(s.body(f))
        f = l(s.conv_up1(F.interpolate(f, scale_factor=2))); f = l(s.conv_up2(F.interpolate(f, scale_factor=2)))
        return s.conv_last(l(s.conv_hr(f)))
x2 = X2(); x2.load_state_dict(torch.load(get(RE + 'v0.2.1/RealESRGAN_x2plus.pth'), map_location='cpu', weights_only=True)['params_ema']); x2.eval()
def by_x2(bgr):
    h, w = bgr.shape[:2]; x = torch.from_numpy(bgr[:, :, ::-1].copy()).permute(2, 0, 1)[None].float() / 255
    x = F.pad(x, (8, 8 + w % 2, 8, 8 + h % 2), mode='reflect')
    with torch.no_grad(): y = x2(x)[0].clamp(0, 1)
    return cv2.resize((y[:, 16:16 + 2 * h, 16:16 + 2 * w].permute(1, 2, 0).numpy()[:, :, ::-1] * 255), (w, h), interpolation=cv2.INTER_AREA)
for n, at in {'basicsr': {}, 'basicsr.utils': {}, 'basicsr.utils.registry': {'ARCH_REGISTRY': types.SimpleNamespace(register=lambda *a, **k: (lambda c: c))}}.items():
    m = sys.modules.setdefault(n, types.ModuleType(n)); [setattr(m, k, v) for k, v in at.items()]
sp = importlib.util.spec_from_file_location('rfa', get('https://raw.githubusercontent.com/TencentARC/GFPGAN/master/gfpgan/archs/restoreformer_arch.py')); rfa = importlib.util.module_from_spec(sp); sp.loader.exec_module(rfa)
rf = rfa.RestoreFormer(); sd = torch.load(get('https://github.com/TencentARC/GFPGAN/releases/download/v1.3.4/RestoreFormer.pth'), map_location='cpu', weights_only=True)
rf.load_state_dict(sd.get('params_ema', sd.get('params', sd)), strict=False); rf.eval()
fa = S.FaceAnalysisDIY(); mask = S.mouth_mask(); n1, n5, n0 = compact(1.), compact(.5), compact(0.); spent = {}
for clip in sorted(glob.glob(src + '/*/clips/lips.mp4')):
    who = clip.split('/')[-3].split('-')[-1]; cap = cv2.VideoCapture(clip); i = -1
    while True:
        ok, f = cap.read(); i += 1
        if not ok: break
        if i not in (30, 60, 80, 110): continue
        H, W = f.shape[:2]; A, _ = cv2.estimateAffinePartial2D(fa.get(f)[0]['kps'].astype(np.float32), S.FFHQ5, method=cv2.LMEDS); Ai = cv2.invertAffineTransform(A)
        mb = cv2.warpAffine(mask, Ai, (W, H))[..., None]
        def whole(name, fn):
            t = time.time(); r = fn(f); spent.setdefault(name, []).append(time.time() - t)
            cv2.imwrite(f'{out}/{who}_{i}_{name}.png', (f * (1 - mb) + r * mb).clip(0, 255).astype(np.uint8))
        whole('0none', lambda f: f.astype(np.float32)); whole('1compact', lambda f: S.sharpen(n1, f)); whole('2half', lambda f: S.sharpen(n5, f)); whole('3wdn', lambda f: S.sharpen(n0, f)); whole('4x2', by_x2)
        def byrf(f):
            c = cv2.warpAffine(f, A, (512, 512), borderMode=cv2.BORDER_REPLICATE); x = torch.from_numpy(c[:, :, ::-1].copy()).permute(2, 0, 1)[None].float() / 127.5 - 1
            with torch.no_grad(): y = rf(x)[0][0]
            return cv2.warpAffine(((y.clamp(-1, 1) + 1) * 127.5).permute(1, 2, 0).numpy()[:, :, ::-1].copy(), Ai, (W, H)).astype(np.float32)
        whole('5rf', byrf)
print({k: round(float(np.mean(v)), 2) for k, v in spent.items()})
