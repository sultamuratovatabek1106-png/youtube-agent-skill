#!/usr/bin/env python3
"""Make one vertical 1080x1920 B-roll insert, graded like trend reels (muted colour, grain, vignette,
slow push-in). Single clip, or split-screen of two clips (top/bottom) with a thin accent line -
use split when stock has no single shot of the exact scene (e.g. parent on phone + child at homework).

usage: broll.py OUT.mp4 DURATION CLIP[@start[@xfrac]] [CLIP2[@start[@xfrac]]] [--bright 0] [--color 39FF88]
  xfrac = where the crop window sits horizontally (0 left .. 1 right) - aim it at the subject's face.
"""
import argparse, subprocess
p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("dur", type=float)
p.add_argument("clips", nargs="+"); p.add_argument("--bright", type=float, default=0.0)
p.add_argument("--color", default="39FF88"); a = p.parse_args()
def parse(c):
    q = c.split("@"); return q[0], float(q[1]) if len(q) > 1 else 0.0, float(q[2]) if len(q) > 2 else 0.5
G = f"eq=saturation=0.62:contrast=1.12:brightness={a.bright},colorbalance=rs=-0.05:gs=0.04:bs=0.02"
nfr = int(a.dur*30000/1001)+2; args = []; parts = []
H = 1920 if len(a.clips) == 1 else 960; ar = f"1080/{H}"
for i, c in enumerate(a.clips[:2]):
    path, ss, xf = parse(c); args += ["-ss", str(ss), "-i", path]
    z = "1+0.0016*on" if i == 0 else "1.04-0.0012*on"
    parts.append(f"[{i}:v]crop='min(iw,ih*{ar})':'min(ih,iw/({ar}))':'(iw-min(iw,ih*{ar}))*{xf}':'(ih-min(ih,iw/({ar})))/2',"
                 f"scale=1080:{H}:flags=lanczos,fps=30000/1001,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x{H}:fps=30000/1001,{G}[c{i}]")
if len(a.clips) == 1: fc = parts[0]+";[c0]null"
else: fc = ";".join(parts)+f";[c0][c1]vstack,drawbox=x=0:y=957:w=1080:h=6:color=0x{a.color}@0.9:t=fill"
fc += ",noise=alls=10:allf=t,vignette=PI/5,format=yuv420p[v]"
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*args,"-filter_complex",fc,"-map","[v]","-frames:v",str(nfr),
                "-an","-c:v","libx264","-crf","14","-preset","veryfast",a.out], check=True)
print("ok", a.out)
