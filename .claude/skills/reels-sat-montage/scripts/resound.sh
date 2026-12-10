#!/usr/bin/env bash
# Rebuild only the sound of an already built Reel (e.g. "без музыки"); the picture is copied as is.
#   resound.sh STORY.py SOURCE.mov BUILT.mp4 OUT.mp4
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
STORY_FILE="$(readlink -f "$1")"; SRC="$(readlink -f "$2")"; OLD="$(readlink -f "$3")"; OUT="$(readlink -m "$4")"
WORK="$(dirname "$OUT")/.$(basename "$OUT" .mp4)_work"; mkdir -p "$WORK"
export PYTHONPATH="$(dirname "$STORY_FILE")${PYTHONPATH:+:$PYTHONPATH}"
export STORY="$(basename "$STORY_FILE" .py)"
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
ffmpeg -v error -y -i "$OLD" -i "$SRC" "${AUD[@]}" -filter_complex "$FC" -map 0:v -map "[a]" -c:v copy \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
echo "done: $OUT"
