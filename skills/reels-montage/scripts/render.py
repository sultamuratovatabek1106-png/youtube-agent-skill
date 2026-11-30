#!/usr/bin/env python3
"""Final render: cut video + voice clean-up/loudness + music ducked under voice + SFX + B-roll
overlays + subtitles + soft ending. Instagram-ready H.264/AAC, -15 LUFS.

usage: render.py WORKDIR OUT.mp4 [--end SECONDS] [--subs subs.ass] [--music music.wav] [--sfx sfx.wav]
                 [--inserts inserts.txt] [--music-db -21]
inserts.txt lines:  path/to/insert.mp4  START  END      (output-timeline seconds)
--end hard-trims right after the last wanted word (check the envelope - background voices hide there).
"""
import argparse, os, subprocess
p = argparse.ArgumentParser(); p.add_argument("wd"); p.add_argument("out")
p.add_argument("--end", type=float); p.add_argument("--subs"); p.add_argument("--music"); p.add_argument("--sfx")
p.add_argument("--inserts"); p.add_argument("--music-db", type=float, default=-21); a = p.parse_args()
src = os.path.join(a.wd, "joined.mkv")
D = a.end or float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],
                                   capture_output=True, text=True).stdout)
ins = []
if a.inserts:
    for line in open(a.inserts):
        q = line.split()
        if len(q) >= 3 and not line.startswith("#"): ins.append((q[0], float(q[1]), float(q[2])))
args = ["-i", src]; k = 1; mi = si = None
if a.music: args += ["-i", a.music]; mi = k; k += 1
if a.sfx: args += ["-i", a.sfx]; si = k; k += 1
f = ["[0:v]eq=contrast=1.06:brightness=0.02:saturation=1.08[b0]"]; cur = "b0"
for n, (path, s, e) in enumerate(ins):
    args += ["-i", path]
    f.append(f"[{k}:v]setpts=PTS-STARTPTS+{s}/TB[i{n}]")
    f.append(f"[{cur}][i{n}]overlay=0:0:eof_action=pass:enable='between(t,{s},{e})'[b{n+1}]"); cur = f"b{n+1}"; k += 1
vf = f"[{cur}]" + (f"ass={a.subs}," if a.subs else "") + f"fade=t=out:st={D-0.4:.2f}:d=0.4,format=yuv420p[vout]"
f.append(vf)
f.append("[0:a]highpass=f=80,afftdn=nf=-28,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=4,"
         "loudnorm=I=-15:TP=-2:LRA=9,aresample=44100,asplit=2[voice][sc]")
mix = ["[voice]"]
if mi is not None:
    f.append(f"[{mi}:a]volume={a.music_db}dB,afade=t=out:st={max(0,D-1.5):.2f}:d=1.5[m0];"
             "[m0][sc]sidechaincompress=threshold=0.05:ratio=4:attack=60:release=600[mus]"); mix.append("[mus]")
else: f.append("[sc]anullsink")
if si is not None: f.append(f"[{si}:a]volume=-9dB[fx]"); mix.append("[fx]")
f.append("".join(mix)+f"amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.89,"
         f"afade=t=out:st={D-0.07:.2f}:d=0.07[aout]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*args,"-filter_complex",";".join(f),"-map","[vout]","-map","[aout]",
                "-t",f"{D:.3f}","-c:v","libx264","-preset","medium","-crf","19","-profile:v","high",
                "-c:a","aac","-b:a","192k","-movflags","+faststart",a.out], check=True)
r = subprocess.run(["ffmpeg","-i",a.out,"-af","loudnorm=print_format=summary","-f","null","-"], capture_output=True, text=True).stderr
print("ok", a.out, [l.strip() for l in r.splitlines() if "Input Integrated" in l or "True Peak" in l][:2])
