#!/bin/bash
# Composite: base(graded+zoom) -> back graphics -> person cutout -> front graphics, + voice & sfx
set -e
S=/tmp/claude-0/-home-user-youtube-agent-skill/1638cd40-a4f5-5472-9f2f-dce8ce12ee5e/scratchpad
SRC="/root/.claude/uploads/1638cd40-a4f5-5472-9f2f-dce8ce12ee5e/f5c237db-preview_cut5.mp4"
OUT=${1:-/home/user/youtube-agent-skill/output/sat_matematika_v1.mp4}
mkdir -p "$(dirname "$OUT")"
# zoom per segment (hard punch-ins on every new topic)
Z="if(between(it,3.10,6.98),1.12,if(between(it,9.34,12.28),1.12,if(between(it,14.74,17.58),1.12,if(between(it,19.44,21.94),1.12,if(between(it,28.84,30.22),1.16,1)))))"
ZP="zoompan=z='$Z':x='736*(1-1/zoom)':y='690*(1-1/zoom)':d=1:s=1080x1920:fps=30"
ffmpeg -v error -y -i "$SRC" -framerate 30 -i $S/v2/matte/%05d.png \
 -i $S/render/back.mov -i $S/render/front.mov \
 -i $S/sfx/whoosh.wav -i $S/sfx/ding.wav -i $S/sfx/thud.wav -i $S/sfx/pop.wav \
 -filter_complex "
 [0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.07:saturation=1.1:gamma=1.02,vignette=PI/5,$ZP,setsar=1,split[bg][fgsrc];
 [1:v]scale=1080:1920:flags=lanczos,format=gray,gblur=sigma=1.4,$ZP,format=gray[m];
 [fgsrc][m]alphamerge[fg];
 [bg][2:v]overlay=format=auto[b1];
 [b1][fg]overlay=format=auto[b2];
 [b2][3:v]overlay=format=auto,format=yuv420p[v];
 [4:a]asplit=10[w0][w1][w2][w3][w4][w5][w6][w7][w8][w9];
 [w0]adelay=0:all=1[x0];[w1]adelay=3000:all=1[x1];[w2]adelay=6880:all=1[x2];[w3]adelay=9240:all=1[x3];[w4]adelay=12180:all=1[x4];
 [w5]adelay=14640:all=1[x5];[w6]adelay=17480:all=1[x6];[w7]adelay=19340:all=1[x7];[w8]adelay=21840:all=1[x8];[w9]adelay=30120:all=1[x9];
 [5:a]volume=6,asplit=4[d0][d1][d2][d3];
 [d0]adelay=4760:all=1[y0];[d1]adelay=8560:all=1[y1];[d2]adelay=13760:all=1[y2];[d3]adelay=29260:all=1[y3];
 [6:a]volume=1.4,asplit=4[t0][t1][t2][t3];
 [t0]adelay=10340:all=1[z0];[t1]adelay=16000:all=1[z1];[t2]adelay=18460:all=1[z2];[t3]adelay=20860:all=1[z3];
 [7:a]volume=3,asplit=7[p0][p1][p2][p3][p4][p5][p6];
 [p0]adelay=5750:all=1[q0];[p1]adelay=24160:all=1[q1];[p2]adelay=25700:all=1[q2];[p3]adelay=26720:all=1[q3];[p4]adelay=27840:all=1[q4];[p5]adelay=30250:all=1[q5];[p6]adelay=34450:all=1[q6];
 [x0][x1][x2][x3][x4][x5][x6][x7][x8][x9][y0][y1][y2][y3][z0][z1][z2][z3][q0][q1][q2][q3][q4][q5][q6]amix=inputs=25:normalize=0:duration=longest[sfx];
 [0:a]aresample=44100,pan=stereo|c0=c0|c1=c0,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=4dB,apad=whole_dur=36.1[voice];
 [sfx]apad=whole_dur=36.1[sfxp];
 [voice][sfxp]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89,atrim=0:36.066[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart -t 36.06 "$OUT"
echo BUILT "$OUT"
