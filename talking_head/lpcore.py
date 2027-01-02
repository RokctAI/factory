"""Thin LivePortrait helper: load the models once and cut the portrait's face out.
LP_SRC must point at a LivePortrait checkout with its pretrained_weights/."""
import os, sys
import numpy as np, cv2, torch

LP = os.environ['LP_SRC']
sys.path.insert(0, LP)
_cwd = os.getcwd(); os.chdir(LP)   # LivePortrait resolves its weights relative to the cwd
from src.config.inference_config import InferenceConfig
from src.config.crop_config import CropConfig
from src.live_portrait_wrapper import LivePortraitWrapper
from src.utils.cropper import Cropper
from src.utils.crop import prepare_paste_back
os.chdir(_cwd)
torch.set_num_threads(int(os.environ.get('TORCH_THREADS', os.cpu_count() or 4)))


class Face:
    def __init__(self, img_path):
        img_path = os.path.abspath(img_path)
        cwd = os.getcwd(); os.chdir(LP)
        try:
            icfg = InferenceConfig(flag_force_cpu=True, flag_use_half_precision=False, flag_stitching=True)
            ccfg = CropConfig(flag_force_cpu=True)
            self.w = LivePortraitWrapper(icfg)
            self.cropper = Cropper(crop_cfg=ccfg, flag_force_cpu=True)
            mask = cv2.imread(os.path.join(LP, 'src/utils/resources/mask_template.png'), cv2.IMREAD_COLOR)
        finally:
            os.chdir(cwd)
        img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
        self.img = img
        self.crop = self.cropper.crop_source_image(img, ccfg)
        if self.crop is None:
            raise SystemExit(f'no face found in {os.path.basename(img_path)}')
        x = self.w.prepare_source(self.crop['img_crop_256x256'])
        self.kp = self.w.get_kp_info(x)
        self.f3d = self.w.extract_feature_3d(x)
        self.x_s = self.w.transform_keypoint(self.kp)
        self.mask = prepare_paste_back(mask, self.crop['M_c2o'], dsize=(img.shape[1], img.shape[0]))

    def view_box(self, width_faces=1.05):
        """Head-and-shoulders 3:4 box around the face, in card pixels."""
        M = self.crop['M_c2o']
        cx, cy = M[:2, :2] @ np.array([256, 256]) + M[:2, 2]
        side = np.linalg.norm(M[:2, 0]) * 512
        H, W = self.img.shape[:2]
        cw = min(W, int(side * width_faces)) // 2 * 2; ch = min(H, int(cw * 4 / 3)) // 2 * 2
        x0 = int(np.clip(cx - cw / 2, 0, W - cw)); y0 = int(np.clip(cy - ch * 0.42, 0, H - ch))
        return x0, y0, x0 + cw, y0 + ch
