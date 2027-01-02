#!/usr/bin/env bash
# Fetch the two engines at pinned commits plus their weights, CPU only.
# Usage: source setup.sh <dir>   (exports LP_SRC, MUSE_SRC, FACE_DETECTOR and SHARPEN_WEIGHTS)
set -euo pipefail
root=$(realpath -m "${1:-$PWD/.talking_head}"); mkdir -p "$root"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LP_REF=9b294b3d0536135442ea73cb01e6cb3ca7029dd3     # KwaiVGI/LivePortrait
MUSE_REF=2536eaf06b85f775d8e04b7fd81bf6699155a58d   # TMElyralab/MuseTalk
clone() { [ -d "$2/.git" ] || git clone --quiet "$1" "$2"; git -C "$2" checkout --quiet "$3"; }
clone https://github.com/KwaiVGI/LivePortrait.git "$root/LivePortrait" "$LP_REF"
clone https://github.com/TMElyralab/MuseTalk.git "$root/MuseTalk" "$MUSE_REF"
export LP_SRC="$root/LivePortrait" MUSE_SRC="$root/MuseTalk"
# One face finder for every step, free for business use (face_finder.py): Google's
# detector (Apache-2.0, code and weights) and LivePortrait's own points (MIT).
# It takes the place of InsightFace's models, which are for research only, and of
# MuseTalk's mmpose, which only builds against old Python/torch.
export FACE_DETECTOR="$root/face_detector.tflite"
if [ ! -s "$FACE_DETECTOR" ]; then
  curl -fsSL -o "$root/face_landmarker.task" https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
  echo "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff  $root/face_landmarker.task" | sha256sum -c --quiet
  unzip -qo "$root/face_landmarker.task" face_detector.tflite -d "$root"
fi
cp "$here/face_finder.py" "$LP_SRC/src/utils/face_analysis_diy.py"
rm -rf "$LP_SRC/src/utils/dependencies/insightface" "$LP_SRC/pretrained_weights/insightface"
cp "$here/musetalk_preprocessing.py" "$MUSE_SRC/musetalk/utils/preprocessing.py"
cp "$here/face_parsing.py" "$MUSE_SRC/musetalk/utils/face_parsing/__init__.py"
python - <<'PY'
import os
from huggingface_hub import snapshot_download as d
lp, mu = os.environ['LP_SRC'], os.environ['MUSE_SRC']
d('KwaiVGI/LivePortrait', local_dir=f'{lp}/pretrained_weights', allow_patterns=['liveportrait/*'], ignore_patterns=['*animals*'])
d('TMElyralab/MuseTalk', local_dir=f'{mu}/models', allow_patterns=['musetalkV15/*'])
d('stabilityai/sd-vae-ft-mse', local_dir=f'{mu}/models/sd-vae', allow_patterns=['config.json', 'diffusion_pytorch_model.bin'])
d('openai/whisper-tiny', local_dir=f'{mu}/models/whisper', allow_patterns=['config.json', 'pytorch_model.bin', 'preprocessor_config.json'])
PY
# Real-ESRGAN's small general model (BSD-3-Clause), in its two forms, sharpens the mouth (sharpen.py).
export SHARPEN_WEIGHTS="$root/realesr-general-x4v3.pth"
for f in realesr-general-x4v3.pth realesr-general-wdn-x4v3.pth; do
  [ -s "$root/$f" ] || curl -fsSL -o "$root/$f" "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/$f"
done
echo "LP_SRC=$LP_SRC"; echo "MUSE_SRC=$MUSE_SRC"; echo "FACE_DETECTOR=$FACE_DETECTOR"; echo "SHARPEN_WEIGHTS=$SHARPEN_WEIGHTS"
