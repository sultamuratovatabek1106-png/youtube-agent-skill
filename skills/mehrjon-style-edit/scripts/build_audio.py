import json, subprocess, sys, os
FPS=30
segs=json.load(open(sys.argv[1])); out=sys.argv[2]
inputs=[]; flt=[]; T=0; tl=[]
for i,s in enumerate(segs):
    n=round((s["out"]-s["in"])*FPS); d=n/FPS
    inputs += ["-ss", f"{s['in']:.3f}", "-t", f"{d+0.05:.3f}", "-i", os.path.join(os.environ.get("SRC", "src"), s["src"])]
    flt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:{d:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.4f}:d=0.03[a{i}]")
    tl.append({"id":s["id"],"t0":T,"t1":T+d}); T+=d
flt.append("".join(f"[a{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=0:a=1,highpass=f=85,afftdn=nf=-30,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,loudnorm=I=-15:TP=-2:LRA=7[out]")
subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-filter_complex",";".join(flt),"-map","[out]","-ar","48000",out],check=True)
json.dump(tl,open(out.rsplit('.',1)[0]+".timeline.json","w"),indent=1)
print("total",T)
