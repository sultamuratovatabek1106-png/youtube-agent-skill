#!/usr/bin/env python3
"""Who is talking: the person on camera or someone off camera (director, interviewer)?
Measures mouth movement in every voiced stretch of the cut video. On camera the mouth moves while
the voice sounds; when the voice is off camera the mouth is still. On the first real job this split
was unmistakable (activity <=0.7 off camera vs 2-9 on camera) while loudness alone could not tell
the two voices apart (the lapel mic picks both up).

usage: speakers.py WORKDIR --mouth X,Y,W,H [--zoom 1.15 --focus 0.3,0.2] [--thr auto]
  X,Y,W,H - the mouth box in a NON-zoomed 1080x1920 frame of joined.mkv. Find it once: grab a
  frame from an even segment (ffmpeg -ss 1 -i joined.mkv -frames:v 1 f.png), draw a 50 px grid
  (drawgrid) and read the mouth position off it. The box is moved for punch-in segments using the
  same --zoom/--focus that cut.py used.
reads WORKDIR/joined.mkv and WORKDIR/segs.json, writes WORKDIR/speakers.json
  [[start,end,activity,"cam"|"off"],...] and prints the table.
Use it to (1) style questions from off camera differently or drop them, (2) catch director
remarks and retakes left in the cut, (3) check the text: off-camera runs must hold the questions.
"""
import argparse, json, os, subprocess
import numpy as np
p = argparse.ArgumentParser(); p.add_argument("wd")
p.add_argument("--mouth", required=True); p.add_argument("--zoom", type=float, default=1.15)
p.add_argument("--focus", default="0.3,0.2"); p.add_argument("--thr", default="auto")
p.add_argument("--gap", type=float, default=0.12)
a = p.parse_args()
src = os.path.join(a.wd, "joined.mkv"); fps = 30000/1001
MX, MY, MW, MH = map(float, a.mouth.split(",")); fx, fy = map(float, a.focus.split(","))
W, H = 1080, 1920; cw = int(W/a.zoom)//2*2; ch = int(H/a.zoom)//2*2
cx = int((W-cw)*fx)//2*2; cy = int((H-ch)*fy)//2*2
segs = json.load(open(os.path.join(a.wd, "segs.json"))); bounds = np.cumsum([0]+[e-s for s, e in segs])
# video at half size, gray
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", "scale=540:960,format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, 960, 540).astype(np.float32)
def roi(t):
    i = int(np.searchsorted(bounds, t, side="right")-1)
    x, y, w, h = MX, MY, MW, MH
    if i % 2 == 1: x, y, w, h = (x-cx)*a.zoom, (y-cy)*a.zoom, w*a.zoom, h*a.zoom
    x, y, w, h = x/2, y/2, w/2, h/2
    return i, int(y), int(y+h), int(x), int(x+w)
act = np.zeros(len(f))
for k in range(1, len(f)):
    r0, r1 = roi((k-1)/fps), roi(k/fps)
    if r0[0] != r1[0]: continue                      # cut between frames
    _, y0, y1, x0, x1 = r1
    act[k] = np.abs(f[k, y0:y1, x0:x1]-f[k-1, y0:y1, x0:x1]).mean()
# voiced runs from the audio
wav = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000",
                      "-af", "highpass=f=80", "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(wav, "<i2").astype(float)/32768
r = np.sqrt(np.convolve(x**2, np.ones(400)/400, "same")[::160]); db = 20*np.log10(r+1e-9); db -= db.max()
v = db > -38; runs = []; i = 0; n = len(v); g = int(a.gap*100)
while i < n:
    if v[i]:
        j = i
        while j < n and (v[j] or v[j:j+g].any()): j += 1
        if j-i >= 5: runs.append([i/100, j/100])
        i = j
    else: i += 1
vals = [float(np.median(act[int(s*fps):max(int(s*fps)+1, int(e*fps))])) for s, e in runs]
thr = float(a.thr) if a.thr != "auto" else 0.35*float(np.median(sorted(vals)[len(vals)//2:]))
out = [[s, e, round(m, 2), "cam" if m > thr else "off"] for (s, e), m in zip(runs, vals)]
json.dump(out, open(os.path.join(a.wd, "speakers.json"), "w"))
for s, e, m, who in out: print(f"{s:6.2f}-{e:6.2f}  mouth {m:5.2f}  {'ON CAMERA' if who == 'cam' else 'off camera'}")
print(f"threshold {thr:.2f}")
