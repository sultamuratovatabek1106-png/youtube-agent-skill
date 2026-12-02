#!/bin/bash
# Final composite for a reels-montage video:
#   graded + punch-in footage -> back graphics (giant words) -> person cutout -> front graphics
#   + voice (compressed) + synthesized SFX at given times.
#
# Required env:
#   SRC    source video
#   MATTE  directory of per-frame masks (00001.png ...) from scripts/matte.py
#   BACK   back layer .mov with alpha  (hyperframes render --variables '{"layer":"back"}' --format mov)
#   FRONT  front layer .mov with alpha (hyperframes render --variables '{"layer":"front"}' --format mov)
#   OUT    output .mp4
# Optional env:
#   ZOOM   ffmpeg expression of `it` (seconds) giving the zoom factor, default 1 (no punch-ins)
#          e.g. "if(between(it,3.1,6.98),1.12,if(between(it,9.34,12.28),1.12,1))"
#   CX CY  zoom centre in 1080x1920 coordinates (usually the speaker's face), default 540 700
#   WHOOSH DING THUD POP   space-separated times in seconds for each SFX
#   W H    output size, default 1080 1920
set -e
K="$(cd "$(dirname "$0")/.." && pwd)"
: "${SRC:?}" "${MATTE:?}" "${BACK:?}" "${FRONT:?}" "${OUT:?}"
ZOOM=${ZOOM:-1}; CX=${CX:-540}; CY=${CY:-700}; W=${W:-1080}; H=${H:-1920}
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC")
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$SRC")
mkdir -p "$(dirname "$OUT")"
ZP="zoompan=z='$ZOOM':x='$CX*(1-1/zoom)':y='$CY*(1-1/zoom)':d=1:s=${W}x${H}:fps=$FPS"

# --- SFX graph -------------------------------------------------------------
INPUTS=(); AF=""; LABELS=""; N=0; IDX=4
add_sfx () { # $1 file  $2 gain  $3 times
  local times=($3); local n=${#times[@]}
  [ "$n" -eq 0 ] && return
  INPUTS+=(-i "$1")
  local outs=""; for ((k=0;k<n;k++)); do outs+="[s${IDX}_$k]"; done
  AF+="[$IDX:a]volume=$2,asplit=$n$outs;"
  for ((k=0;k<n;k++)); do
    local ms=$(python3 -c "print(int(round(${times[$k]}*1000)))")
    AF+="[s${IDX}_$k]adelay=$ms:all=1[d${IDX}_$k];"; LABELS+="[d${IDX}_$k]"; N=$((N+1))
  done
  IDX=$((IDX+1))
}
add_sfx "$K/sfx/whoosh.wav" 1 "$WHOOSH"
add_sfx "$K/sfx/ding.wav" 6 "$DING"
add_sfx "$K/sfx/thud.wav" 1.4 "$THUD"
add_sfx "$K/sfx/pop.wav" 3 "$POP"
if [ "$N" -gt 0 ]; then
  AF+="${LABELS}amix=inputs=$N:normalize=0:duration=longest,apad=whole_dur=$DUR[sfx];"
else
  AF+="anullsrc=r=44100:cl=stereo,atrim=0:$DUR[sfx];"
fi

ffmpeg -v error -y -i "$SRC" -framerate "$FPS" -i "$MATTE/%05d.png" -i "$BACK" -i "$FRONT" "${INPUTS[@]}" \
 -filter_complex "
 [0:v]scale=$W:$H:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.07:saturation=1.1:gamma=1.02,vignette=PI/5,$ZP,setsar=1,split[bg][fgsrc];
 [1:v]scale=$W:$H:flags=lanczos,format=gray,gblur=sigma=1.4,$ZP,format=gray[m];
 [fgsrc][m]alphamerge[fg];
 [bg][2:v]overlay=format=auto[b1];
 [b1][fg]overlay=format=auto[b2];
 [b2][3:v]overlay=format=auto,format=yuv420p[v];
 $AF
 [0:a]aresample=44100,pan=stereo|c0=c0|c1=c0,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=4dB,apad=whole_dur=$DUR[voice];
 [voice][sfx]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89,atrim=0:$DUR[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p \
 -c:a aac -b:a 192k -movflags +faststart -t "$DUR" "$OUT"
echo "BUILT $OUT"
