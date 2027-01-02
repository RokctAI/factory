"""TEMPORARY: new finder on every portrait, beside the finished packs."""
import os, sys, json, glob
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
agent, voices, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
import lpcore
from face_finder import FaceAnalysisDIY
fa = FaceAnalysisDIY(); rep = {}
for i, face in enumerate(sorted(glob.glob(f'{voices}/team/*/CAPS/*/face/normal'))):
    who = face.split('/')[-3]; kind = face.split('/')[-5]
    card = f'{agent}/lms/team/{kind}/CAPS/{who}/appearance/renders/card_1080x1440.webp'
    img = cv2.imread(card); found = fa.get(img)
    if not found:
        rep[who] = 'no face'; print(who, 'no face'); continue
    f = found[0]; F = lpcore.Face(card); x0, y0, x1, y1 = F.view_box()
    im = cv2.cvtColor(F.render()[y0:y1, x0:x1], cv2.COLOR_RGB2BGR); im = cv2.resize(im, (480, 640), interpolation=cv2.INTER_AREA)
    old = cv2.imread(face + '/base.webp')
    g = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    M = np.eye(2, 3, dtype=np.float32)
    try:
        cc, M = cv2.findTransformECC(g(old), g(im), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), None, 5)
    except cv2.error:
        cc = -1
    al = cv2.warpAffine(im, M, (480, 640), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    c = lambda p: (M[:, :2] @ np.array(p) + M[:, 2] - np.array(p)).round(1).tolist()
    rep[who] = {'faces': len(found), 'score': round(f['det_score'], 3), 'ecc': round(float(cc), 4), 'scale': round(float(np.sqrt(abs(np.linalg.det(M[:, :2])))), 4),
                'shift_mid': c([240, 320]), 'diff_raw': round(float(np.abs(im.astype(int) - old).mean()), 2), 'diff_aligned': round(float(np.abs(al.astype(int) - old).mean()), 2),
                'kps': f['kps'].round(1).tolist()}
    print(who, json.dumps(rep[who]), flush=True)
    cv2.imwrite(f'{out}/{who}.jpg', np.hstack([old, im]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    if who in ('tutor_001', 'assistant_001'):
        lm = f['landmark_2d_106']; b = lm.min(0) - 30; e = lm.max(0) + 30; k = 1500 / (e[1] - b[1])
        x0, y0 = b.astype(int).clip(0); x1, y1 = e.astype(int); z = cv2.resize(img[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        for j, p in enumerate(lm):
            q = tuple(int(v) for v in (p - [x0, y0]) * k); cv2.circle(z, q, 3, (0, 255, 0), -1)
            cv2.putText(z, str(j), (q[0] + 3, q[1] - 3), 0, .42, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.imwrite(f'{out}/points_{who}.jpg', z)
json.dump(rep, open(f'{out}/report.json', 'w'), indent=1)
