#!/usr/bin/env python3
"""Probe a talking-head video: format, loudness, speech regions, pauses, contact sheet.

usage: analyze.py INPUT.mov WORKDIR
writes WORKDIR/analysis.json, WORKDIR/sheet.jpg, WORKDIR/a16.wav
"""
import json, subprocess, sys, os, re
import numpy as np

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

inp, wd = sys.argv[1], sys.argv[2]
os.makedirs(wd, exist_ok=True)
pr = json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",inp]).stdout)
v = next(s for s in pr["streams"] if s["codec_type"]=="video")
rot = 0
for sd in v.get("side_data_list", []):
    if "rotation" in sd: rot = int(sd["rotation"])
w, h = v["width"], v["height"]
if abs(rot) in (90, 270): w, h = h, w
dur = float(pr["format"]["duration"])
vol = run(["ffmpeg","-i",inp,"-af","volumedetect","-f","null","-"]).stderr
mean = float(re.search(r"mean_volume: ([-\d.]+)", vol).group(1))
# speech-band envelope on a boosted mono copy (phone audio is often very quiet)
wav = os.path.join(wd, "a16.wav")
run(["ffmpeg","-v","error","-y","-i",inp,"-vn","-ac","1","-ar","16000","-af","highpass=f=80",wav])  # no loudnorm: it pumps up room noise in silent parts
x = np.frombuffer(open(wav,"rb").read()[44:], "<i2").astype(float)/32768
sr, hop, win = 16000, 160, 400
fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]*np.hanning(win)
sp = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(win, 1/sr)
db = 20*np.log10(sp[:, (f>250)&(f<2500)].sum(1)+1e-9); db -= db.max()
db = np.convolve(db, np.ones(5)/5, "same")
np.save(os.path.join(wd, "env_src.npy"), db)
# sustained speech: >=60% of a 0.6 s window clearly voiced (single clicks/bumps do not count)
loud = np.convolve((db > -20).astype(float), np.ones(60)/60, "same") > 0.6
voiced = db > -38
idx = np.where(loud)[0]
speech_start = max(0, idx[0]*0.01-0.15) if len(idx) else 0
speech_end = min(dur, idx[-1]*0.01+0.15) if len(idx) else dur
gaps = []; i = 0; n = len(voiced)
while i < n:
    if not voiced[i]:
        j = i
        while j < n and not voiced[j]: j += 1
        if (j-i)*0.01 >= 0.45: gaps.append([round(i*0.01,2), round(j*0.01,2)])
        i = j
    else: i += 1
# coarse loudness timeline (1 s bins) so a human/LLM can spot quiet tails, background voices
tl = [int(db[k*100:(k+1)*100].max()+60) if len(db[k*100:(k+1)*100]) else 0 for k in range(int(dur)+1)]
run(["ffmpeg","-v","error","-y","-i",inp,"-vf",f"fps=1/{max(1,dur/24):.2f},scale=180:-1,tile=8x3","-frames:v","1",os.path.join(wd,"sheet.jpg")])
out = dict(width=w, height=h, duration=round(dur,2), fps=v.get("r_frame_rate"), codec=v.get("codec_name"),
           color_transfer=v.get("color_transfer"), mean_volume_db=mean,
           speech_start_guess=round(speech_start,2), speech_end_guess=round(speech_end,2),
           pauses=gaps, loudness_per_second=tl)
json.dump(out, open(os.path.join(wd,"analysis.json"),"w"), indent=1)
print(json.dumps({k:out[k] for k in out if k not in ("loudness_per_second","pauses")}))
print("pauses:", " ".join(f"{a}-{b}" for a, b in gaps))
print("loudness/sec (0-60, speech ~45+):", " ".join(map(str, tl)))
