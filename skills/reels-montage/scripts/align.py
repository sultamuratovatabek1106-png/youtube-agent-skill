#!/usr/bin/env python3
"""Align a user-supplied script (any Latin/Cyrillic language, incl. ones ASR does not know, like
Karakalpak) to the speech in the cut video - no speech model needed.

How: find voiced chunks between short pauses, count syllables (vowels) per word, then a dynamic
program assigns consecutive words to chunks so the speaking rate is as even as possible and chunk
breaks prefer punctuation. Inside a chunk words share time by syllables; boundaries snap to the
nearest energy dip. Sentence-level accuracy is near-exact; single words can be off by ~0.1 s.

usage: align.py VIDEO_OR_WAV TEXT.txt WORKDIR [--gap 0.15] [--end SECONDS]
writes WORKDIR/words.json [[word,start,end],...], WORKDIR/env.npy
Look at the printed per-chunk rate: ~5-8 syll/s is normal. A chunk far outside that means the
text and audio disagree there (missing/extra words, another voice) - check before rendering.
"""
import argparse, json, os, subprocess, numpy as np
p = argparse.ArgumentParser(); p.add_argument("media"); p.add_argument("text"); p.add_argument("wd")
p.add_argument("--gap", type=float, default=0.15); p.add_argument("--thr", type=float, default=-38)
p.add_argument("--end", type=float, default=None)
a = p.parse_args()
wav = os.path.join(a.wd, "j16.wav")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",a.media,"-vn","-ac","1","-ar","16000",
                "-af","highpass=f=80,loudnorm=I=-16",wav], check=True)
x = np.frombuffer(open(wav,"rb").read()[44:], "<i2").astype(float)/32768
sr, hop, win = 16000, 160, 400
fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]*np.hanning(win)
sp = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(win, 1/sr)
db = 20*np.log10(sp[:,(f>250)&(f<2500)].sum(1)+1e-9); db -= db.max(); db = np.convolve(db, np.ones(5)/5, "same")
np.save(os.path.join(a.wd,"env.npy"), db)
v = db > a.thr; n = len(v); gaps = []; i = 0
while i < n:
    if not v[i]:
        j = i
        while j < n and not v[j]: j += 1
        if (j-i)*0.01 >= a.gap: gaps.append((i*0.01, j*0.01))
        i = j
    else: i += 1
end = a.end or n*0.01
start = gaps[0][1] if gaps and gaps[0][0] < 0.05 else 0.0
inner = [g for g in gaps if g[0] > start+0.05 and g[1] < end-0.05]
b = [start]+[t for g in inner for t in g]+[end if not (gaps and gaps[-1][1] >= n*0.01-0.05) else min(end, gaps[-1][0])]
ch = [(b[k], b[k+1]) for k in range(0, len(b)-1, 2)]
words = open(a.text, encoding="utf-8").read().split()
V = set("aáàâäeéèêëiíìîïıoóòôöuúùûüyаеёиоуыэюяәөүұіAÁEÉIÍIOÓUÚYАЕЁИОУЫЭЮЯӘӨҮҰІ")
s = [max(1, sum(c in V for c in w)) for w in words]
C, Wn = len(ch), len(words)
rate = sum(s)/sum(e-q for q, e in ch)
cs = np.concatenate([[0], np.cumsum(s)])
punct = [w.rstrip('»")')[-1:] in list('.,:;!?—') for w in words]
INF = 1e18; dp = np.full((C+1, Wn+1), INF); bk = np.zeros((C+1, Wn+1), int); dp[0,0] = 0
for c in range(1, C+1):
    d = ch[c-1][1]-ch[c-1][0]
    for j in range(1, Wn+1):
        for i2 in range(0, j):
            if dp[c-1,i2] >= INF: continue
            m = cs[j]-cs[i2]; cost = ((m-rate*d)/(rate*d)**0.5)**2 + (0 if j == Wn or punct[j-1] else 3)
            if dp[c-1,i2]+cost < dp[c,j]: dp[c,j] = dp[c-1,i2]+cost; bk[c,j] = i2
if dp[C, Wn] >= INF: raise SystemExit("more speech chunks than words - raise --gap or check the text")
j = Wn; parts = []
for c in range(C, 0, -1): i2 = bk[c,j]; parts.append((i2, j)); j = i2
parts = parts[::-1]; out = []
for (i2, j), (q, e) in zip(parts, ch):
    m = cs[j]-cs[i2]
    print(f"{q:6.2f}-{e:6.2f} {m/(e-q):4.1f} syll/s  "+" ".join(words[i2:j]))
    t = q
    for k in range(i2, j):
        du = (e-q)*s[k]/m; out.append([words[k], round(t,3), round(t+du,3)]); t += du
for k in range(len(out)-1):   # snap shared boundaries to the nearest energy dip
    bnd = out[k][2]
    if abs(out[k+1][1]-bnd) > 0.01: continue
    i0 = max(0, int((bnd-0.1)*100)); i1 = int((bnd+0.1)*100)
    nb = (i0+int(np.argmin(db[i0:i1])))/100
    if out[k][1]+0.08 < nb < out[k+1][2]-0.08: out[k][2] = nb; out[k+1][1] = nb
json.dump(out, open(os.path.join(a.wd,"words.json"),"w"), ensure_ascii=False)
print(f"{len(out)} words, mean rate {rate:.1f} syll/s")
