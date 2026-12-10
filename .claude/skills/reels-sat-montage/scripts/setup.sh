#!/usr/bin/env bash
# One-time setup in a fresh container (about 2-3 minutes).
set -euo pipefail
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -qq && apt-get install -y -qq libegl1 libgles2 >/dev/null; }   # mediapipe needs EGL
pip install -q faster-whisper mediapipe opencv-contrib-python-headless scipy pillow numpy 2>&1 | tail -2 || true
M="${REELS_MODELS:-$HOME/.cache/reels-sat-montage}"; mkdir -p "$M"
[ -s "$M/selfie_multiclass.tflite" ] || curl -sSfL -o "$M/selfie_multiclass.tflite" \
  https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
python3 -c "import cv2, mediapipe, faster_whisper; assert hasattr(cv2,'ximgproc'), 'need opencv-contrib'; print('setup ok')"
