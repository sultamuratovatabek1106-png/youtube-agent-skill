# bash build.sh <slug> : full render + sound -> <slug>.mp4 (425 frames, about a minute)
set -e; mkdir -p out; python3 snd.py; bash mix.sh
N=425; K=4; P=(); rm -f segs.txt; for k in $(seq 0 $((K-1))); do node render.js $((N*k/K)) $((N*(k+1)/K)) seg$k.mp4 & P+=($!); echo "file 'seg$k.mp4'" >> segs.txt; done; for p in ${P[@]}; do wait $p; done
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy video.mp4
ffmpeg -v error -y -i video.mp4 -i edit/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest $1.mp4; ls -la $1.mp4
