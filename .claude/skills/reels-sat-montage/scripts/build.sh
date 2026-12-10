#!/usr/bin/env bash
# Render a finished Reel from a storyboard.
#   build.sh STORY.py SOURCE.mov OUT.mp4 [dark|light]
# dark  = moody grade for dim rooms (default); light = gentle grade for bright rooms.
# The storyboard decides: MUSIC = False -> voice + SFX only (no background bed).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SKILL="$(dirname "$HERE")"
STORY_FILE="$(readlink -f "$1")"; SRC="$(readlink -f "$2")"; OUT="$(readlink -m "$3")"; LOOK="${4:-dark}"
WORK="$(dirname "$OUT")/.$(basename "$OUT" .mp4)_work"; mkdir -p "$WORK"
export PYTHONPATH="$(dirname "$STORY_FILE")${PYTHONPATH:+:$PYTHONPATH}"
export STORY="$(basename "$STORY_FILE" .py)" GRADE="$SKILL/grades/$LOOK.txt"
read DUR MUSIC < <(python3 -c "import $STORY as S; print(S.DUR, int(getattr(S,'MUSIC',True)))")
FADE=$(python3 -c "print(round($DUR-0.6,2))")
python3 "$HERE/music.py" "$WORK/music.wav" "$WORK/sfx.wav" > /dev/null
VOICE="[1:a]highpass=f=80,afftdn=nf=-35,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000"
if [ "$MUSIC" = "1" ]; then
  AUD=(-i "$WORK/music.wav" -i "$WORK/sfx.wav")
  FC="$VOICE,asplit=2[vo][vsc];[2:a]loudnorm=I=-24:TP=-3,aresample=48000[mus];[mus][vsc]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[md];[3:a]volume=0.5[fx];[vo][md][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st=$FADE:d=0.6[a]"
else
  AUD=(-i "$WORK/sfx.wav")
  FC="$VOICE[vo];[2:a]volume=0.5[fx];[vo][fx]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st=$FADE:d=0.6[a]"
fi
set +o pipefail   # the decoder gets a harmless broken pipe when the renderer stops at DUR
ffmpeg -v error -i "$SRC" -vf "fps=30,scale=1080:1920,$(cat "$GRADE")" -f rawvideo -pix_fmt rgb24 - 2>/dev/null \
 | python3 "$HERE/render.py" 2> "$WORK/render.log" \
 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$SRC" "${AUD[@]}" -filter_complex "$FC" \
   -map 0:v -map "[a]" -c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p \
   -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
st=("${PIPESTATUS[@]}"); [ "${st[1]}" = 0 ] && [ "${st[2]}" = 0 ] || { echo "render failed (see $WORK/render.log)"; exit 1; }
echo "done: $OUT"
