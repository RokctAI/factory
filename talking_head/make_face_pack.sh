#!/usr/bin/env bash
# One line's moving face: portrait + voice line + its text -> a moving picture
# without sound and a small timing file, which the app plays with the line's audio.
# Steps: align the text to the voice; whole_face.py turns the voice into movement
# and draws the portrait with it; face_set.py makes the moving picture.
# The voice file is only read, never changed.
# Needs LP_SRC, FACE_DETECTOR, DITTO_SRC and DITTO_WEIGHTS (setup.sh).
# Usage: make_face_pack.sh <portrait> <voice audio> <text file> <set dir> <category>/<line> [normal|clear]
# 'clear' = the Grade R-3 mouth, which opens wider.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
portrait=$(realpath "$1"); voice=$(realpath "$2"); text=$(realpath "$3"); out=$(realpath -m "$4"); line=$5; style=${6:-normal}
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
lips=.95; [ "$style" != clear ] || lips=1.2
ffmpeg -v error -y -i "$voice" -ac 1 -ar 16000 "$work/voice16k.wav"
python "$here/align.py" "$work/voice16k.wav" "$text" "$work/letters.json"
python "$here/whole_face.py" --portrait "$portrait" --wav "$work/voice16k.wav" --letters "$work/letters.json" --out "$work/frames" --lips "$lips"
if [ -n "${KEEP_CLIPS:-}" ]; then
  mkdir -p "$KEEP_CLIPS"
  ffmpeg -v error -y -framerate 25 -i "$work/frames/f_%05d.png" -i "$voice" -c:v libx264 -pix_fmt yuv420p -crf 14 -c:a aac -b:a 128k "$KEEP_CLIPS/clip.mp4"
  cp "$work/letters.json" "$KEEP_CLIPS/"
fi
python "$here/face_set.py" line "$work/frames" "$out" "$line"
