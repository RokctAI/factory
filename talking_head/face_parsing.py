"""The mask that says where MuseTalk's redrawn lips go onto the face, from the face's
own points (face_finder.py) in place of MuseTalk's face-parse network, whose weights
were taught on CelebAMask-HQ, a set for non-commercial use only.
Same call, same size and the same edge shaping as MuseTalk's FaceParsing ('jaw' mode);
setup.sh copies it over musetalk/utils/face_parsing/__init__.py."""
import os, sys
import numpy as np, cv2
from PIL import Image

# LivePortrait's 203 points: the jaw from ear to ear, and around the nose
JAW = list(range(108, 145))


class FaceParsing:
    def __init__(self, left_cheek_width=80, right_cheek_width=80):
        sys.path.insert(0, os.environ['LP_SRC'])
        from src.utils.face_analysis_diy import FaceAnalysisDIY
        self.fa = FaceAnalysisDIY()
        k = np.zeros((33, 33), np.uint8)                       # MuseTalk's cone with a tail
        for row in range(33):
            w = 2 * (min(row, 20) - 10) + 1
            if w > 0:
                k[row, 16 - w // 2:16 + w // 2 + 1] = 1
        self.kernel = k
        self.cheek_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 3))
        self.cheeks = np.full((512, 512), 255, np.uint8)
        self.cheeks[:, 256 - left_cheek_width + 1:256 + right_cheek_width] = 0

    def __call__(self, image, size=(512, 512), mode='jaw'):
        im = np.asarray(image.convert('RGB').resize(size, Image.BILINEAR))
        found = self.fa.get(im[:, :, ::-1].copy())
        out = np.zeros((512, 512), np.uint8)
        if found:
            p = found[0]['landmark_2d_106']; kps = found[0]['kps']
            skin = out.copy(); jaw = p[JAW]
            top = np.array([[jaw[0, 0], 0], [jaw[-1, 0], 0]], np.float32)   # only the lower half is used
            cv2.fillPoly(skin, [np.concatenate([jaw, top[::-1]]).round().astype(np.int32)], 255)
            skin[nose_mask(p, kps) > 0] = 0
            grown = cv2.dilate(skin, self.kernel)
            thin = cv2.erode(grown, self.cheek_kernel, iterations=2)
            out = np.where(self.cheeks > 0, thin, grown)
            out[nose_mask(p, kps) > 0] = 0
        return Image.fromarray(out)


def nose_mask(p, kps):
    m = np.zeros((512, 512), np.uint8)
    eye = kps[:2].mean(0); mouth = kps[3:].mean(0); nose = kps[2]
    w = .33 * np.linalg.norm(kps[1] - kps[0]); low = nose[1] + .30 * (mouth[1] - nose[1])
    cv2.fillPoly(m, [np.array([[eye[0] - w * .4, eye[1]], [eye[0] + w * .4, eye[1]], [nose[0] + w, nose[1]],
                               [nose[0] + w * .8, low], [nose[0] - w * .8, low], [nose[0] - w, nose[1]]]).round().astype(np.int32)], 255)
    return m
