# bash fin.sh <slug> : mix_raw.wav -> -14 LUFS, video.mp4 + mix.wav -> <slug>.mp4
set -e
I(){ ffmpeg -hide_banner -nostats -i $1 -af ebur128=peak=true -f null - 2>&1 | awk '/^ +I:/{i=$2}/^ +Peak:/{p=$2}END{print i,p}'; }
G=$(I mix_raw.wav | awk '{print -14-$1}'); for k in 1 2; do ffmpeg -v error -y -i mix_raw.wav -af "volume=${G}dB,alimiter=limit=0.74:attack=2:release=80:level=disabled" -ar 48000 mix.wav; G=$(I mix.wav | awk -v g=$G '{print g-14-$1}'); done; ffmpeg -v error -y -i mix_raw.wav -af "volume=${G}dB,alimiter=limit=0.74:attack=2:release=80:level=disabled" -ar 48000 mix.wav
ffmpeg -v error -y -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart $1.mp4; echo LUFS/peak $(I $1.mp4)
