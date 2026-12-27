#!/usr/bin/env bash
# Tools for the shorts: ~/yt/venv (skia, onnxruntime, whisper) and ~/yt/k (Kokoro voices, 330 MB). Safe to run again.
set -e; Y=${YT_HOME:-$HOME/yt}; mkdir -p $Y/k; cd $Y
venv(){ [ -x venv/bin/python ] || python3 -m venv venv; venv/bin/pip install -q skia-python numpy scipy opencv-python-headless onnxruntime phonemizer-fork espeakng-loader fonttools faster-whisper
  venv/bin/python -c "from faster_whisper import WhisperModel as W; W('base.en',compute_type='int8')"; }
get(){ [ -s k/$2 ] || { curl -sSfL --retry 3 "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/$1" -o k/$2.part && mv k/$2.part k/$2; }; }
venv & A=$!; get onnx/model.onnx model.onnx & B=$!; get tokenizer.json tokenizer.json & C=$!
for v in am_michael am_puck am_fenrir af_heart; do get voices/$v.bin $v.bin; done; wait $A; wait $B; wait $C
echo "ready: $Y"; ls k
