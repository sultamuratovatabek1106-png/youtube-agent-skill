"""voice + ducked jazz bed + SFX -> mix.wav ; then mux with video."""
import json, subprocess, sys
E = json.load(open("events.json")); D = E["duration"]; VE = E["voice_end"]
music, mvol, offs = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
inp = ["-i", "voice.wav", "-ss", str(offs), "-i", music]
fc = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D},atrim=0:{D},asplit=2[v][key]",
      f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D},asetpts=PTS-STARTPTS,"
      f"highpass=f=60,equalizer=f=2800:t=q:w=1.4:g=-3,"
      f"volume='{mvol}*if(lt(t,{VE - 0.2}),1,min(1.6,1+0.6*(t-{VE - 0.2})/0.8))':eval=frame,"
      f"afade=t=in:d=0.25,afade=t=out:st={D - 1.1:.3f}:d=1.1[m0]",
      "[m0][key]sidechaincompress=threshold=0.06:ratio=3:attack=25:release=450:makeup=1[m]"]
tags = ["[v]", "[m]"]
for i, ev in enumerate(E["events"]):
    inp += ["-i", f"sfx/{ev['sfx']}.wav"]
    ms = int(max(0, ev["t"]) * 1000)
    fc.append(f"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={ev['vol']},adelay={ms}:all=1[s{i}]")
    tags.append(f"[s{i}]")
fc.append("".join(tags) + f"amix=inputs={len(tags)}:normalize=0:duration=first,atrim=0:{D},"
          "loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ac", "2", "mix.wav"], check=True)
print("mix ok", D)
