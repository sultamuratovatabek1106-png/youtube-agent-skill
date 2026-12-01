#!/usr/bin/env python3
"""Answer badges over a finished video: a green check (yes / "kerek") or a red cross (no /
"kerek emes") that fades in beside the speaker's head with a soft pop. Built for "is X needed?"
question-and-answer reels, where the answer should read even with the sound off.

usage: badges.py IN.mp4 OUT.mp4 BADGES.txt [--x 300 --y 600] [--size 220] [--pop 0.22]
BADGES.txt lines:  ok|no  START  END      (output-timeline seconds; one line per answer)
Put the badge on empty background next to the head (x,y = its centre), never over the face or the
subtitles. Check a few stills afterwards. Re-encodes video (crf 18) and mixes the pops into audio.
"""
import argparse, os, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out"); p.add_argument("badges")
p.add_argument("--x", type=int, default=300); p.add_argument("--y", type=int, default=600)
p.add_argument("--size", type=int, default=220); p.add_argument("--pop", type=float, default=0.22)
a = p.parse_args()
td = tempfile.mkdtemp()
def badge(col, kind, fn):
    S = 4; R = a.size//2; P = 60; N = (R+P)*2
    im = Image.new("RGBA", (N*S, N*S), (0,0,0,0)); d = ImageDraw.Draw(im); c = N*S//2; r = R*S
    d.ellipse((c-r, c-r, c+r, c+r), fill=col+(255,)); d.ellipse((c-r, c-r, c+r, c+r), outline=(255,255,255,255), width=int(R*0.08)*S)
    w = int(R*0.2)*S; k = int(R*0.36)*S
    if kind == "ok":
        u = R*S/110
        d.line([(c-50*u, c+2*u), (c-14*u, c+40*u), (c+55*u, c-38*u)], fill=(255,255,255,255), width=w, joint="curve")
    else:
        d.line([(c-k, c-k), (c+k, c+k)], fill=(255,255,255,255), width=w); d.line([(c-k, c+k), (c+k, c-k)], fill=(255,255,255,255), width=w)
    im = im.resize((N, N), Image.LANCZOS)
    g = Image.new("RGBA", (N, N), (0,0,0,0)); ImageDraw.Draw(g).ellipse((P-14, P-14, N-P+14, N-P+14), fill=col+(170,))
    g = g.filter(ImageFilter.GaussianBlur(22)); g.alpha_composite(im); g.save(fn)
badge((34,197,94), "ok", os.path.join(td, "ok.png")); badge((239,68,68), "no", os.path.join(td, "no.png"))
B = [(q[0], float(q[1]), float(q[2])) for q in (l.split() for l in open(a.badges)) if len(q) >= 3 and q[0] in ("ok","no")]
D = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",a.inp],
                         capture_output=True, text=True).stdout)
sr = 48000; snd = np.zeros(int(sr*(D+1)))
for k, s, e in B:
    n = int(0.12*sr); t = np.arange(n)/sr; f0 = 520 if k == "ok" else 300
    i = int(s*sr); snd[i:i+n] += np.sin(2*np.pi*(f0+900*np.exp(-t*40))*t)*np.exp(-t*30)*a.pop
pw = os.path.join(td, "pops.wav"); w = wave.open(pw, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(snd, -1, 1)*32767).astype("<i2").tobytes()); w.close()
args = ["ffmpeg","-nostdin","-v","error","-y","-i",a.inp,"-i",pw]; fc = []; prev = "0:v"
for n, (k, s, e) in enumerate(B):
    args += ["-loop","1","-t",f"{D:.3f}","-i",os.path.join(td, f"{k}.png")]
    fc.append(f"[{n+2}:v]format=rgba,fade=t=in:st={s}:d=0.12:alpha=1,fade=t=out:st={e-0.15:.2f}:d=0.15:alpha=1[b{n}]")
    fc.append(f"[{prev}][b{n}]overlay=x={a.x}-w/2:y={a.y}-h/2:enable='between(t,{s},{e})'[v{n}]"); prev = f"v{n}"
fc.append("[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]")
args += ["-filter_complex", ";".join(fc), "-map", f"[{prev}]", "-map", "[a]", "-c:v","libx264","-crf","18","-preset","medium",
         "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",f"{D:.3f}", a.out]
subprocess.run(args, check=True); print("ok", a.out, len(B), "badges")
