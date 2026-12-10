#!/usr/bin/env bash
# Re-render only the end of an already built Reel (an ending change), then rebuild the sound.
#   retail.sh STORY.py SOURCE.mov BUILT.mp4 T0 OUT.mp4 [dark|light]
# Frames before T0 are taken from BUILT.mp4; frames from T0 are rendered again; music + SFX are remade.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SKILL="$(dirname "$HERE")"
STORY_FILE="$(readlink -f "$1")"; SRC="$(readlink -f "$2")"; OLD="$(readlink -f "$3")"; T0="$4"; OUT="$(readlink -m "$5")"; LOOK="${6:-dark}"
WORK="$(dirname "$OUT")/.$(basename "$OUT" .mp4)_work"; mkdir -p "$WORK"
export PYTHONPATH="$(dirname "$STORY_FILE")${PYTHONPATH:+:$PYTHONPATH}"
export STORY="$(basename "$STORY_FILE" .py)" GRADE="$SKILL/grades/$LOOK.txt"
read DUR MUSIC < <(python3 -c "import $STORY as S; print(S.DUR, int(getattr(S,'MUSIC',True)))")
FADE=$(python3 -c "print(round($DUR-0.6,2))"); NF=$(python3 -c "print(round($T0*30))")
set +o pipefail
ffmpeg -v error -ss "$T0" -i "$SRC" -vf "fps=30,scale=1080:1920,$(cat "$GRADE")" -f rawvideo -pix_fmt rgb24 - 2>/dev/null \
 | T0="$T0" python3 "$HERE/render.py" 2> "$WORK/render_tail.log" \
 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p "$WORK/tail.mp4"
set -o pipefail
ffmpeg -v error -y -i "$OLD" -i "$WORK/tail.mp4" -filter_complex \
  "[0:v]trim=end_frame=$NF,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p "$WORK/video.mp4"
python3 "$HERE/music.py" "$WORK/music.wav" "$WORK/sfx.wav" > /dev/null
VOICE="[1:a]highpass=f=80,afftdn=nf=-35,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000"
if [ "$MUSIC" = "1" ]; then
  AUD=(-i "$WORK/music.wav" -i "$WORK/sfx.wav")
  FC="$VOICE,asplit=2[vo][vsc];[2:a]loudnorm=I=-24:TP=-3,aresample=48000[mus];[mus][vsc]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=350[md];[3:a]volume=0.5[fx];[vo][md][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st=$FADE:d=0.6[a]"
else
  AUD=(-i "$WORK/sfx.wav")
  FC="$VOICE[vo];[2:a]volume=0.5[fx];[vo][fx]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st=$FADE:d=0.6[a]"
fi
ffmpeg -v error -y -i "$WORK/video.mp4" -i "$SRC" "${AUD[@]}" -filter_complex "$FC" -map 0:v -map "[a]" -c:v copy \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
echo "done: $OUT"
