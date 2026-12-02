#!/bin/bash
# Installs everything the reels-montage skill needs. Idempotent; network steps never fail the caller.
K="$(cd "$(dirname "$0")" && pwd)"
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg) || true
pip install -q faster-whisper "rembg[cpu]==2.0.67" 2>/dev/null || true
(cd "$K/template" && npm install --no-audit --no-fund --silent) || true
mkdir -p "$HOME/.u2net"
M="$HOME/.u2net/u2net_human_seg.onnx"
if [ "$(md5sum "$M" 2>/dev/null | cut -d' ' -f1)" != "c09ddc2e0104f800e3e1bb4652583d1f" ]; then
  for i in 1 2 3; do
    curl -sSL -C - -o "$M" https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx && break
    sleep 3
  done || true
fi
echo "reels-montage setup done"
