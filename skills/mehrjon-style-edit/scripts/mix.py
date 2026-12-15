import json, subprocess, sys
voice, total, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
import os
S=os.environ.get("SFX", "sfx")+"/"
peaks={"1490":0.713,"1492":1.079,"2357":0.128,"2364":0.006,"2870":0.025,"2903":0.876}
ev=json.load(open(sys.argv[4]))   # [[id, time_of_peak, vol], ...]
inp=["-i",voice]; f=[f"[0:a]apad=whole_dur={total}[v]"]; tags=["[v]"]
for i,(sid,t,vol) in enumerate(ev):
    st=max(0,t-peaks[sid]); inp+=["-i",S+sid+".mp3"]
    f.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=mono,volume={vol},adelay={int(st*1000)}[s{i}]"); tags.append(f"[s{i}]")
f.append("".join(tags)+f"amix=inputs={len(tags)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84,atrim=0:{total}[o]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(f),"-map","[o]","-ar","48000","-ac","2",out],check=True)
