import json, subprocess, sys, os, numpy as np
voice, total, out, evf, music = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
vend=float(sys.argv[6]) if len(sys.argv)>6 else total
S=os.environ.get("SFX","sfx")
def peak(f):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","48000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)
    env=np.convolve(np.abs(x),np.ones(480)/480,'same'); return env.argmax()/48000
ev=json.load(open(evf))
inp=["-i",voice,"-i",music]
f=[f"[0:a]aresample=48000,apad=whole_dur={total},asplit=2[v][vk]",
   # music: low bed, fade in, swell on end card, fade out
   f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},volume='if(lt(t,{vend}),0.16,0.42)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={total-0.9}:d=0.9[m0]",
   "[m0][vk]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[m]"]
tags=["[v]","[m]"]
for i,e in enumerate(ev):
    sid,t,vol=e[:3]; md=e[3] if len(e)>3 else None
    p=os.path.join(S,f"{sid}.mp3"); pk=peak(p); st=t-pk; trim=""
    if st<0: trim=f"atrim=start={-st:.3f},asetpts=PTS-STARTPTS,"; st=0
    if md: trim+=f"atrim=0:{md},afade=t=out:st={max(md-0.25,0):.3f}:d=0.25,"
    inp+=["-i",p]
    f.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,{trim}volume={vol},adelay={int(round(st*1000))}:all=1[s{i}]"); tags.append(f"[s{i}]")
f.append("".join(tags)+f"amix=inputs={len(tags)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84,atrim=0:{total}[o]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(f),"-map","[o]","-ar","48000","-ac","2",out],check=True)
