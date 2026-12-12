"""Mix voice + ducked music + SFX onto the rendered video (reklama-dinamik style).

Voice: the source's own audio, cut at the end of the content (the original end card's
sound is dropped). Music: plan.music.file from plan.music.offset (its drop), ducked under
the voice by sidechain, rising on the end card, faded out. SFX: from events.json.
Loudness: -14 LUFS, true peak -1.5 dBTP.

Usage: python3 mix.py plan.json OUT_DIR [--sfx SFX_DIR] [--name result.mp4]
"""
import argparse, json, os, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("plan"); ap.add_argument("out")
ap.add_argument("--sfx", default=None, help="folder from sfx.py (default OUT_DIR/sfx)")
ap.add_argument("--name", default="reklama_DINAMIK.mp4")
a = ap.parse_args()
P = json.load(open(a.plan))
E = json.load(open(os.path.join(a.out, "events.json")))
sfx = a.sfx or os.path.join(a.out, "sfx")
D, CE = E["duration"], E["cut_end"]
M = P.get("music") or {}

inputs = ["-i", os.path.join(a.out, "video_noaudio.mp4"), "-i", P["source"]]
fc = [f"[1:a]aresample=48000,atrim=0:{CE + 0.03:.3f},afade=t=out:st={CE - 0.03:.3f}:d=0.06,"
      f"apad=whole_dur={D},asplit=2[voice][key]"]
labels = ["[voice]"]
nxt = 2
if M.get("file"):
    inputs += ["-ss", str(M.get("offset", 0)), "-i", M["file"]]
    fc.append(f"[{nxt}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.02,afade=t=out:st={D - 0.85:.2f}:d=0.85,volume={M.get('volume', 0.30)}[mraw]")
    fc.append("[mraw][key]sidechaincompress=threshold=0.015:ratio=7:attack=12:release=380[music]")
    labels.append("[music]"); nxt += 1
else:
    fc.append("[key]anullsink")
for ev in E["events"]:
    inputs += ["-i", os.path.join(sfx, ev["sfx"] + ".wav")]
    ms = int(max(0, ev["t"]) * 1000)
    fc.append(f"[{nxt}:a]aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={ev['vol']}[s{nxt}]")
    labels.append(f"[s{nxt}]"); nxt += 1
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{D},"
          "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
dst = os.path.join(a.out, a.name)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True)
print("final:", dst)
