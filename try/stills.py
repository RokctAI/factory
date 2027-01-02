"""TEMPORARY: still pictures of one portrait in a few moods, each held against the portrait by numbers."""
import sys, os, json
sys.path.insert(0, 'talking_head')
import numpy as np, cv2, torch
from lpcore import Face
from face_finder import FaceAnalysisDIY
from src.utils.crop import paste_back


def edit(self, aaa=0, eee=0, woo=0, smile=0, blink=0, brow=0, look_x=0, look_y=0,
           pitch=0, yaw=0, roll=0):
    e = self.kp['exp'].clone()
    # smile
    e[0,20,1]+=smile*-0.01; e[0,14,1]+=smile*-0.02; e[0,17,1]+=smile*0.0065; e[0,17,2]+=smile*0.003
    e[0,13,1]+=smile*-0.00275; e[0,16,1]+=smile*-0.00275; e[0,3,1]+=smile*-0.0035; e[0,7,1]+=smile*-0.0035
    # aaa: jaw open
    e[0,19,1]+=aaa*0.001; e[0,19,2]+=aaa*0.0001; e[0,17,1]+=aaa*-0.0001
    pitch = pitch - aaa*0.05
    # eee: lips spread
    e[0,20,2]+=eee*-0.001; e[0,20,1]+=eee*-0.001; e[0,14,1]+=eee*-0.001
    # woo: lips rounded
    e[0,14,1]+=woo*0.001; e[0,3,1]+=woo*-0.0005; e[0,7,1]+=woo*-0.0005; e[0,17,2]+=woo*-0.0005
    # brows (+ raise)
    if brow > 0: e[0,1,1]+=brow*0.001; e[0,2,1]+=brow*-0.001
    else: e[0,1,0]+=brow*-0.001; e[0,2,0]+=brow*0.001; e[0,1,1]+=brow*0.0003; e[0,2,1]+=brow*-0.0003
    # gaze (look_x + right, look_y + up)
    if look_x > 0: e[0,11,0]+=look_x*0.0007; e[0,15,0]+=look_x*0.001
    else: e[0,11,0]+=look_x*0.001; e[0,15,0]+=look_x*0.0007
    e[0,11,1]+=look_y*-0.001; e[0,15,1]+=look_y*-0.001
    blink = blink - look_y/2.
    # blink (negative closes)
    e[0,11,1]-=blink*0.001; e[0,13,1]+=blink*0.0003; e[0,15,1]-=blink*0.001; e[0,16,1]+=blink*0.0003
    e[0,1,1]+=blink*-0.00025; e[0,2,1]+=blink*0.00025
    kp = dict(self.kp); kp['exp'] = e
    kp['pitch'] = self.kp['pitch'] + pitch; kp['yaw'] = self.kp['yaw'] + yaw; kp['roll'] = self.kp['roll'] + roll
    x_d = self.w.stitching(self.x_s, self.w.transform_keypoint(kp))
    out = self.w.warp_decode(self.f3d, self.x_s, x_d)
    return self.w.parse_output(out['out'])[0]


MOODS = {
  'calm': {},
  'board': dict(yaw=12, pitch=5, look_x=-9, look_y=-5), 'board_strong': dict(yaw=17, pitch=7, look_x=-12, look_y=-7),
  'smile': dict(smile=.9, brow=3, pitch=-1),
  'think': dict(look_x=9, look_y=9, yaw=-8, roll=-4, pitch=-4, brow=5), 'think_b': dict(look_x=-9, look_y=9, yaw=8, roll=4, pitch=-4, brow=5),
  'nod': dict(pitch=10, look_y=7, smile=.4),
  'listen': dict(roll=7, brow=6, smile=.25, yaw=4, look_x=-3), 'listen_b': dict(roll=-8, brow=7, smile=.3, yaw=-4, pitch=-2, look_x=3),
  'pleased': dict(smile=1.1, brow=7, pitch=-4, eee=3),
}
f = Face(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
x0, y0, x1, y1 = f.view_box(); W, H = 480, 640
own = cv2.resize(f.crop['img_crop'], (512, 512)).astype(np.float32)
grey = lambda im: cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
gx, gy = np.meshgrid(np.arange(512, dtype=np.float32), np.arange(512, dtype=np.float32))
sf = cv2.FaceRecognizerSF.create(os.environ['SFACE'], '')
fa = FaceAnalysisDIY(); nums = {}


def who(bgr):
    k = fa.get(bgr)[0]; b = k['bbox']; p = np.asarray(k['kps'], np.float32).reshape(-1, 2)
    row = np.concatenate([[b[0], b[1], b[2] - b[0], b[3] - b[1]], p.reshape(-1), [1.]]).astype(np.float32)[None]
    return sf.feature(sf.alignCrop(bgr, row)).copy(), k


with torch.no_grad():
    rest = edit(f); missing = own - rest.astype(np.float32); flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    me = None
    todo = [(k, m, 1.) for k, m in MOODS.items()] + [(f'{k}_{q:02d}', m, q / 11) for k, m in MOODS.items() if k != 'calm' for q in range(1, 11)]
    for name, m, u in todo:
        u = u * u * (3 - 2 * u); im = edit(f, **{a: b * u for a, b in m.items()})
        fl = cv2.GaussianBlur(flow.calc(grey(im), grey(rest), None), (0, 0), 4); mx, my = gx + fl[..., 0], gy + fl[..., 1]
        off = np.abs(cv2.remap(rest, mx, my, cv2.INTER_LINEAR).astype(np.float32) - im).max(2)
        sure = np.clip(1.6 - cv2.GaussianBlur(cv2.dilate(off, np.ones((5, 5))), (0, 0), 3) / 22, 0, 1)[..., None]
        im = (im + sure * cv2.remap(missing, mx, my, cv2.INTER_LINEAR)).clip(0, 255).astype(np.uint8)
        full = cv2.resize(paste_back(im, f.crop['M_c2o'], f.img, f.mask)[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_AREA)
        bgr = cv2.cvtColor(full, cv2.COLOR_RGB2BGR); cv2.imwrite(f'{out}/{name}.png', bgr)
        if name[-2:].isdigit(): continue
        v, k = who(bgr)
        if me is None: me, k0 = v, k
        P = k['landmark_2d_106']; J = P[108:145]; c = np.zeros((H, W), np.uint8); cv2.fillPoly(c, [cv2.convexHull(J.astype(np.int32))], 1); c[:int(P[201][1])] = 0
        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(float); g = cv2.Laplacian(grey(full).astype(np.float32), cv2.CV_32F)
        nums[name] = dict(same=round(float(sf.match(me, v, 0)), 3), beard_light=round(float(lab[..., 0][c > 0].mean()), 1), beard_fine=round(float(g[c > 0].std()), 1),
                          jaw=round(float(np.ptp(J[:, 0]) / np.ptp(k0['landmark_2d_106'][108:145][:, 0])), 3))
        print(name, nums[name], flush=True)
json.dump(nums, open(f'{out}/numbers.json', 'w'))
