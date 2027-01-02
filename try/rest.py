"""TEMPORARY: one sheet of a portrait with its lips at rest, in a few strengths."""
import sys, os
sys.path.insert(0, 'talking_head')
import numpy as np, cv2, torch
from lpcore import Face
f = Face(sys.argv[1]); out = sys.argv[2]
L = f.crop['lmk_crop']; r = float(np.linalg.norm(L[90] - L[102]) / np.linalg.norm(L[48] - L[66])); print('gap at rest', round(r, 3), 'scale', float(f.kp['scale']))
LIPS = [6, 12, 14, 17, 19, 20]; rows = []
with torch.no_grad():
    d = f.w.retarget_lip(f.x_s, torch.tensor([[r, 0.]], dtype=torch.float32)).reshape(1, 21, 3)
    print('lip move', [round(float(v), 4) for v in d[0, :, 1]])
    for k in (0, .35, .7, 1):
        row = []
        for c in (0, .6, 1, 1.3):
            kp = dict(f.kp); e = f.kp['exp'].clone(); e[0, LIPS] *= 1 - k; kp['exp'] = e
            im = f.w.parse_output(f.w.warp_decode(f.f3d, f.x_s, f.w.stitching(f.x_s, f.w.transform_keypoint(kp) + d * c))['out'])[0]
            row.append(im[90:430, 86:426])
        rows.append(np.hstack(row))
cv2.imwrite(out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
