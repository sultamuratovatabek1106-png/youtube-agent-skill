#!/usr/bin/env python3
"""Speech recognition with word times (faster-whisper large-v3, CPU), then optional mapping of the
user's own text onto those times. Whisper does not know Karakalpak, but with language=uz (or kk) it
hears the sounds well enough: timings are near-exact, spelling is wrong. The user's text gives the
spelling; this script matches the two word by word.

usage: transcribe.py MEDIA WORKDIR [--lang uz] [--text text.txt] [--model large-v3]
writes WORKDIR/whisper.json  [[word,start,end],...]   (always)
       WORKDIR/words.json    [[word,start,end],...]   (with --text: the user's words on Whisper's times)
prints the transcript by phrase and, with --text, every place where the text and the speech differ:
read those lines - they are the words the user did not say, or said differently (another language,
a retake, a director's voice). Show them to the user instead of guessing.

Setup (once per container): pip install faster-whisper. The environment must allow huggingface.co
and us.aws.cdn.hf.co; the first run downloads ~3 GB. Set HF_HUB_DISABLE_XET=1 (the Xet transfer
path uses hosts the proxy may block). Audio is passed as a numpy array because faster-whisper's own
decoder breaks with some PyAV versions.
"""
import argparse, json, os, re, subprocess, unicodedata
import numpy as np

p = argparse.ArgumentParser()
p.add_argument("media"); p.add_argument("wd")
p.add_argument("--lang", default="uz"); p.add_argument("--text"); p.add_argument("--model", default="large-v3")
a = p.parse_args()
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
wav = os.path.join(a.wd, "w16.wav")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.media, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
x = np.frombuffer(open(wav, "rb").read()[44:], "<i2").astype(np.float32)/32768

from faster_whisper import WhisperModel
cache = os.environ.get("WHISPER_CACHE", os.path.join(a.wd, "..", "hf"))
m = WhisperModel(a.model, device="cpu", compute_type="int8", download_root=cache)
segs, _ = m.transcribe(x, language=a.lang, word_timestamps=True)
hw = []
for s in segs:
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}")
    hw += [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for w in s.words if w.word.strip()]
json.dump(hw, open(os.path.join(a.wd, "whisper.json"), "w"), ensure_ascii=False)
if not a.text: raise SystemExit

# ---- map the user's words onto Whisper's words -------------------------------------------------
def key(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c)).replace("ı", "i")
    w = re.sub(r"[^a-zа-яё0-9]", "", w)
    for s_, d in (("sh", "s"), ("ch", "c"), ("ng", "n"), ("w", "v"), ("q", "k"), ("x", "h"), ("ts", "c"),
                  ("ǵ", "g"), ("y", "i"), ("o", "a"), ("e", "i"), ("u", "i")):
        w = w.replace(s_, d)
    return w
def sim(u, v):
    u, v = key(u), key(v)
    if not u or not v: return 0.0
    import difflib
    return difflib.SequenceMatcher(None, u, v).ratio()
U = open(a.text, encoding="utf-8").read().split()
n, k = len(U), len(hw)
# Needleman-Wunsch: match (score sim-0.45), or skip a word on either side (-0.25). One user word may
# also cover two Whisper words (Whisper often splits/merges: "Shartemiz" = "shart emes").
S = np.full((n+1, k+1), -1e9); B = np.zeros((n+1, k+1), int); S[0, 0] = 0
for i in range(n+1):
    for j in range(k+1):
        if i and S[i-1, j]-0.25 > S[i, j]: S[i, j] = S[i-1, j]-0.25; B[i, j] = 1          # user word unheard
        if j and S[i, j-1]-0.25 > S[i, j]: S[i, j] = S[i, j-1]-0.25; B[i, j] = 2          # heard word not in text
        if i and j:
            v = S[i-1, j-1]+sim(U[i-1], hw[j-1][0])-0.45
            if v > S[i, j]: S[i, j] = v; B[i, j] = 3
        if i >= 2 and j:
            v = S[i-2, j-1]+sim(U[i-2]+U[i-1], hw[j-1][0])-0.45
            if v > S[i, j]: S[i, j] = v; B[i, j] = 4                                       # two text words, one heard
pairs, i, j = [], n, k
while i or j:
    b = B[i, j]
    if b == 3: pairs.append(([i-1], j-1)); i -= 1; j -= 1
    elif b == 4: pairs.append(([i-2, i-1], j-1)); i -= 2; j -= 1
    elif b == 1: pairs.append(([i-1], None)); i -= 1
    else: pairs.append(([], j-1)); j -= 1
pairs.reverse()
T = [None]*n; miss = []
for ii, jj in pairs:
    if jj is None: miss.append(f"  not heard:  {U[ii[0]]}"); continue
    if not ii: miss.append(f"  only in speech @{hw[jj][1]:.2f}: {hw[jj][0]}"); continue
    s0, e0 = hw[jj][1], hw[jj][2]
    if len(ii) == 2:
        mid = s0+(e0-s0)*len(U[ii[0]])/(len(U[ii[0]])+len(U[ii[1]])); T[ii[0]] = [s0, mid]; T[ii[1]] = [mid, e0]
    else: T[ii[0]] = [s0, e0]
    if len(ii) == 1 and sim(U[ii[0]], hw[jj][0]) < 0.5:
        miss.append(f"  differs @{s0:.2f}: text «{U[ii[0]]}»  speech «{hw[jj][0]}»")
# words without a time: spread between their neighbours
for i in range(n):
    if T[i] is None:
        l = next((T[q][1] for q in range(i-1, -1, -1) if T[q]), 0.0)
        r_i = next((q for q in range(i+1, n) if T[q]), None); r = T[r_i][0] if r_i is not None else l+0.4
        gap = [q for q in range(i, r_i if r_i is not None else n) if T[q] is None]
        for z, q in enumerate(gap): T[q] = [l+(r-l)*z/len(gap), l+(r-l)*(z+1)/len(gap)]
out = [[U[i], round(T[i][0], 3), round(T[i][1], 3)] for i in range(n)]
json.dump(out, open(os.path.join(a.wd, "words.json"), "w"), ensure_ascii=False)
print(f"\n{n} words placed. Differences between text and speech:" if miss else f"\n{n} words placed, text matches speech.")
print("\n".join(miss))
