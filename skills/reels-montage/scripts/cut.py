#!/usr/bin/env python3
"""Cut a talking head: keep [start,end], shrink every pause to ~0.3 s, alternate a punch-in zoom
on every other segment (hides jump cuts on a static shot), join losslessly-ish.

usage: cut.py INPUT WORKDIR --start 12.45 --end 67.75 [--pauses analysis|"a-b,a-b"] [--pad 0.15]
              [--zoom 1.15] [--focus 0.3,0.3] [--drop "a-b,..."]
writes WORKDIR/segs.json, WORKDIR/seg/*.mkv, WORKDIR/joined.mkv
Segments are rendered one by one: a single filtergraph with many trims of 1080p/HEVC runs out of RAM.
"""
import argparse, json, os, subprocess
p = argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("wd")
p.add_argument("--start", type=float, required=True); p.add_argument("--end", type=float, required=True)
p.add_argument("--pauses", default="analysis"); p.add_argument("--pad", type=float, default=0.15)
p.add_argument("--min-pause", type=float, default=0.5)
p.add_argument("--zoom", type=float, default=1.15); p.add_argument("--focus", default="0.3,0.3",
    help="where the punch-in crop sits, as fraction of the free margin (x,y); 0.3,0.3 = upper-left-ish face")
p.add_argument("--drop", default="", help="extra ranges (source seconds) to remove, e.g. a cough")
p.add_argument("--width", type=int, default=1080); p.add_argument("--height", type=int, default=1920)
a = p.parse_args()
if a.pauses == "analysis":
    pauses = json.load(open(os.path.join(a.wd, "analysis.json")))["pauses"]
else:
    pauses = [list(map(float, r.split("-"))) for r in a.pauses.split(",") if r]
pauses += [list(map(float, r.split("-"))) for r in a.drop.split(",") if r]
pauses = sorted([q for q in pauses if q[1]-q[0] >= a.min_pause and q[1] > a.start and q[0] < a.end])
segs = []; cur = a.start
for s, e in pauses:
    s2, e2 = max(s+a.pad, cur), e-a.pad
    if s2 > cur+0.1: segs.append([round(cur,3), round(s2,3)])
    cur = max(cur, e2)
if a.end > cur+0.1: segs.append([round(cur,3), a.end])
W, H = a.width, a.height
cw = int(W/a.zoom)//2*2; ch = int(H/a.zoom)//2*2
fx, fy = map(float, a.focus.split(","))
cx = int((W-cw)*fx)//2*2; cy = int((H-ch)*fy)//2*2
os.makedirs(os.path.join(a.wd, "seg"), exist_ok=True)
lst = []
for i, (s, e) in enumerate(segs):
    d = e-s
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    if i % 2: vf += f",crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}:flags=lanczos"
    o = os.path.join(a.wd, "seg", f"s{i:02d}.mkv"); lst.append(f"file '{o}'")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",str(s),"-i",a.inp,"-t",f"{d:.3f}",
        "-vf",vf+",fps=30000/1001","-af",f"afade=t=in:d=0.02,afade=t=out:st={max(0,d-0.03):.3f}:d=0.03",
        "-c:v","libx264","-crf","10","-preset","veryfast","-pix_fmt","yuv420p","-c:a","pcm_s16le","-ar","48000",o], check=True)
open(os.path.join(a.wd,"list.txt"),"w").write("\n".join(lst)+"\n")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i",os.path.join(a.wd,"list.txt"),
                "-c","copy",os.path.join(a.wd,"joined.mkv")], check=True)
json.dump(segs, open(os.path.join(a.wd,"segs.json"),"w"))
t = 0
for i, (s, e) in enumerate(segs):
    print(f"#{i:02d} src {s:7.2f}-{e:7.2f}  ->  out {t:6.2f}-{t+e-s:6.2f}"); t += e-s
print(f"total {t:.2f}s")
