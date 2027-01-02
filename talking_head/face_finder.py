"""Find a face and its points with models that allow business use.

  Google's BlazeFace (face_detector.tflite inside MediaPipe's face_landmarker.task,
  Apache-2.0, code and weights) finds the face;
  LivePortrait's own landmark.onnx (MIT, KwaiVGI) places 203 points on it.

It stands in for InsightFace's buffalo_l, whose models are for non-commercial
research only. setup.sh copies it over LivePortrait's src/utils/face_analysis_diy.py,
so LivePortrait, MuseTalk's box, sharpen.py and face_pack.py all ask this one finder.
No package beyond opencv and onnxruntime. Needs LP_SRC and FACE_DETECTOR (setup.sh)."""
import os
import numpy as np, cv2

# LivePortrait's 203 points: eye corners and lids, mouth corners, nose tip
L_EYE, R_EYE, NOSE, MOUTH = [0, 6, 12, 18], [24, 30, 36, 42], 201, [48, 66]
JAW, NOSE_EDGE = list(range(108, 145)), list(range(185, 197))   # ear to ear; round the nose and its wings
SIZE = 128                      # BlazeFace short range


def _anchors():
    a = []
    for grid, n in ((16, 2), (8, 6)):
        for y in range(grid):
            for x in range(grid):
                a += [((x + .5) / grid, (y + .5) / grid)] * n
    return np.array(a, np.float32)


class FoundFace(dict):
    """bbox, kps (eyes, nose, mouth corners), det_score, landmark_2d_106: the name
    LivePortrait reads; here it holds the 203 points, which its crop code also takes."""
    __getattr__ = dict.get


class Detector:
    def __init__(self, path=None):
        self.net = cv2.dnn.readNetFromTFLite(path or os.environ['FACE_DETECTOR'])
        self.anchors = _anchors()

    def once(self, rgb, thr):
        """[(score, box, six points)] in pixels of `rgb`; the picture is padded to a square."""
        h, w = rgb.shape[:2]; s = max(h, w); ox, oy = (s - w) // 2, (s - h) // 2
        sq = cv2.copyMakeBorder(rgb, oy, s - h - oy, ox, s - w - ox, cv2.BORDER_CONSTANT)
        x = cv2.resize(sq, (SIZE, SIZE), interpolation=cv2.INTER_AREA if s > SIZE else cv2.INTER_LINEAR)
        self.net.setInput((x.astype(np.float32) / 127.5 - 1).transpose(2, 0, 1)[None])
        out = {o.size: o for o in self.net.forward(self.net.getUnconnectedOutLayersNames())}
        reg, cls = out[896 * 16].reshape(896, 16), out[896].reshape(896)
        score = 1 / (1 + np.exp(-np.clip(cls, -100, 100)))
        keep = np.flatnonzero(score > thr)
        res = []
        while keep.size:
            best = keep[np.argmax(score[keep])]
            r = reg / SIZE
            c = r[:, :2] + self.anchors; half = r[:, 2:4] / 2
            box = np.concatenate([c - half, c + half], 1)
            pts = r[:, 4:].reshape(-1, 6, 2) + self.anchors[:, None]
            b = box[best]
            i = np.clip(np.minimum(box[keep, 2:], b[2:]) - np.maximum(box[keep, :2], b[:2]), 0, None).prod(1)
            iou = i / ((box[keep, 2:] - box[keep, :2]).prod(1) + (b[2:] - b[:2]).prod() - i)
            same = keep[iou > .3]; wt = score[same] / score[same].sum()   # BlazeFace blends its overlapping answers
            o = np.array([ox, oy], np.float32)
            res.append((float(score[best]), (wt @ box[same]) * s - np.tile(o, 2),
                        np.tensordot(wt, pts[same], 1) * s - o))
            keep = keep[iou <= .3]
        return res

    def __call__(self, rgb, thr=.5):
        """Look at the whole picture, then again close up, where the points are finer."""
        found = self.once(rgb, thr)
        out = []
        for score, box, pts in found:
            c = (box[:2] + box[2:]) / 2; r = (box[2:] - box[:2]).max()
            x0, y0 = np.maximum((c - r).astype(int), 0); x1, y1 = np.minimum((c + r).astype(int), rgb.shape[1::-1])
            near = self.once(rgb[y0:y1, x0:x1], thr)
            if near:
                score, box, pts = near[0]; o = np.array([x0, y0], np.float32)
                box = box + np.tile(o, 2); pts = pts + o
            out.append((score, box, pts))
        return out


class FaceAnalysisDIY:
    """Same calls as LivePortrait's class of this name, without InsightFace."""

    def __init__(self, name=None, root=None, providers=None, **_):
        self.det = Detector()
        from src.utils.human_landmark_runner import LandmarkRunner
        self.points = LandmarkRunner(ckpt_path=os.path.join(os.environ['LP_SRC'], 'pretrained_weights/liveportrait/landmark.onnx'),
                                     onnx_provider='cpu')

    def prepare(self, **_):
        pass

    def warmup(self):
        pass

    def get(self, img_bgr, direction='large-small', max_face_num=0, **_):
        rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        faces = []
        for score, box, p6 in self.det(rgb):
            left, right = sorted((p6[0], p6[1]), key=lambda p: p[0])
            # first look: the detector's box with its eyes and mouth, in the 203-point
            # layout the crop code reads; then twice more from the points found
            lm = np.resize(np.array([box[:2], box[[2, 1]], box[2:], box[[0, 3]]], np.float32), (203, 2))
            lm[L_EYE], lm[R_EYE], lm[MOUTH] = left, right, p6[3]
            for _i in range(3):
                lm = np.asarray(self.points.run(rgb, lm), np.float32)
            kps = np.stack([lm[L_EYE].mean(0), lm[R_EYE].mean(0), lm[NOSE], lm[MOUTH[0]], lm[MOUTH[1]]])
            faces.append(FoundFace(bbox=np.asarray(box, np.float32), kps=kps, det_score=score, landmark_2d_106=lm))
        faces.sort(key=lambda f: -float((f['bbox'][2:] - f['bbox'][:2]).prod()))
        return faces[:max_face_num] if max_face_num else faces
