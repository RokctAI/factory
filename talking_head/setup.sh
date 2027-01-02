#!/usr/bin/env bash
# Fetch the two engines at pinned commits plus their weights, CPU only.
# Usage: source setup.sh <dir>   (exports LP_SRC, FACE_DETECTOR, DITTO_SRC and DITTO_WEIGHTS)
set -euo pipefail
root=$(realpath -m "${1:-$PWD/.talking_head}"); mkdir -p "$root"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LP_REF=9b294b3d0536135442ea73cb01e6cb3ca7029dd3      # KwaiVGI/LivePortrait
DITTO_REF=c3e47eee2e626500017a0556b470d6d4182f85e8   # antgroup/ditto-talkinghead
clone() { [ -d "$2/.git" ] || git clone --quiet "$1" "$2"; git -C "$2" checkout --quiet "$3"; }
clone https://github.com/KwaiVGI/LivePortrait.git "$root/LivePortrait" "$LP_REF"
clone https://github.com/antgroup/ditto-talkinghead.git "$root/ditto" "$DITTO_REF"
export LP_SRC="$root/LivePortrait" DITTO_SRC="$root/ditto" DITTO_WEIGHTS="$root/ditto_weights"
# The face finder, free for business use (face_finder.py): Google's detector
# (Apache-2.0, code and weights) and LivePortrait's own points (MIT). It takes the
# place of InsightFace's models, which are for research only.
export FACE_DETECTOR="$root/face_detector.tflite"
if [ ! -s "$FACE_DETECTOR" ]; then
  curl -fsSL -o "$root/face_landmarker.task" https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
  echo "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff  $root/face_landmarker.task" | sha256sum -c --quiet
  unzip -qo "$root/face_landmarker.task" face_detector.tflite -d "$root"
fi
cp "$here/face_finder.py" "$LP_SRC/src/utils/face_analysis_diy.py"
rm -rf "$LP_SRC/src/utils/dependencies/insightface" "$LP_SRC/pretrained_weights/insightface"
# Of Ditto only three files: its movement model, its ear and their settings. The
# InsightFace detector that lies beside them is never fetched.
python - <<'PY'
import os
from huggingface_hub import snapshot_download as d
d('KwaiVGI/LivePortrait', local_dir=f"{os.environ['LP_SRC']}/pretrained_weights", allow_patterns=['liveportrait/*'], ignore_patterns=['*animals*'])
d('digital-avatar/ditto-talkinghead', local_dir=os.environ['DITTO_WEIGHTS'], allow_patterns=[
    'ditto_cfg/v0.4_hubert_cfg_pytorch.pkl', 'ditto_pytorch/models/lmdm_v0.4_hubert.pth',
    'ditto_pytorch/aux_models/hubert_streaming_fix_kv.onnx'])
PY
echo "LP_SRC=$LP_SRC"; echo "FACE_DETECTOR=$FACE_DETECTOR"; echo "DITTO_SRC=$DITTO_SRC"; echo "DITTO_WEIGHTS=$DITTO_WEIGHTS"
