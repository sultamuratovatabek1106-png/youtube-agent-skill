"""voice + SFX only (no music) -> mix.wav"""
import json, subprocess
E = json.load(open("events.json")); D = E["duration"]
inp = ["-i", "voice.wav"]
fc = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D},atrim=0:{D}[v]"]
tags = ["[v]"]
for i, ev in enumerate(E["events"]):
    inp += ["-i", f"sfx/{ev['sfx']}.wav"]
    ms = int(max(0, ev["t"]) * 1000)
    fc.append(f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={ev['vol']},adelay={ms}:all=1[s{i}]")
    tags.append(f"[s{i}]")
fc.append("".join(tags) + f"amix=inputs={len(tags)}:normalize=0:duration=first,atrim=0:{D},"
          "loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ac", "2", "mix.wav"], check=True)
print("mix ok", D)
