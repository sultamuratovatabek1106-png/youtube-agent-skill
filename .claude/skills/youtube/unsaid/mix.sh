lufs(){ ffmpeg -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | awk '/^[[:space:]]+I:/{v=$2} END{print v}'; }
mixit(){ ffmpeg -v error -y -i out/stem.wav -af "volume=$1dB,alimiter=limit=0.74:attack=1:release=60:level=disabled" -ar 48000 edit/audio.wav; }
G=$(awk "BEGIN{print -13.7-($(lufs out/stem.wav))}"); for k in 1 2; do mixit $G; G=$(awk "BEGIN{print $G-13.7-($(lufs edit/audio.wav))}"); done; mixit $G; echo LUFS $(lufs edit/audio.wav)
python3 - <<'P'
import wave,numpy as np
w=wave.open('edit/audio.wav');a=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).mean(1)/32768
r=[20*np.log10(np.sqrt((a[i*1600:i*1600+1600]**2).mean())+1e-9) for i in range(425)]
print(' '.join(f'{i}:{max(r[i:i+5]):.0f}' for i in range(0,425,5)))
P
