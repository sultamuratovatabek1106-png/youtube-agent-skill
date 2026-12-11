"""Stage 3: speech + street ambience + SFX, no music. Mehrjon reel timings as shipped.
Each item: (file, timeline start in s, volume, extra ffmpeg filter). SFX start =
event time minus the file's peak offset (whoosh 0.734, whoosh2 1.104, impact 0.876).
Then: volume=+1.2dB, alimiter=limit=0.84 -> about -14 LUFS, peak -1.4 dBFS.
"""
import subprocess
CUT_BROLL, ENDC, TOTAL = 12.367, 16.80, 609/30
items = [  # (file, start, volume, extra filter)
 ("build/sA.wav", 0.00, 1.0, "afade=t=in:d=0.02,afade=t=out:st=4.08:d=0.02"),
 ("build/sB.wav", 4.10, 1.0, "afade=t=in:d=0.02,afade=t=out:st=7.38:d=0.02"),
 ("build/sC2.wav", 11.50, 1.0, "afade=t=in:d=0.02,afade=t=out:st=3.28:d=0.12"),
 ("build/amb1.wav", CUT_BROLL, 0.45, "afade=t=in:d=0.08"),
 ("build/amb2b.wav", 14.40, 0.55, "afade=t=out:st=2.1:d=0.3"),
 ("sfx/pop.mp3", 0.17, 0.55, ""),
 ("sfx/hardpop.mp3", 2.80, 0.45, ""),
 ("sfx/whoosh.mp3", 4.10-0.734, 0.40, ""),
 ("sfx/ding.mp3", 4.75, 0.35, "afade=t=out:st=0.8:d=0.6"),
 ("sfx/coin.mp3", 7.11, 0.45, "afade=t=out:st=1.0:d=0.8"),
 ("sfx/pop.mp3", 9.85, 0.55, ""),
 ("sfx/whoosh.mp3", 11.50-0.734, 0.40, ""),
 ("sfx/hardpop.mp3", 11.57, 0.40, ""),
 ("sfx/whoosh2.mp3", CUT_BROLL-1.104, 0.30, ""),
 ("sfx/click.mp3", 12.45, 0.45, ""),
 ("sfx/pop.mp3", 13.03, 0.50, ""),
 ("sfx/hardpop.mp3", 16.13, 0.45, ""),
 ("sfx/impact.mp3", ENDC-0.876, 0.45, "afade=t=out:st=1.6:d=1.2"),
 ("sfx/pop.mp3", ENDC+0.08, 0.45, ""),
 ("sfx/ding.mp3", ENDC+0.73, 0.40, "afade=t=out:st=1.0:d=0.8"),
 ("sfx/click.mp3", ENDC+1.03, 0.35, ""),
]
cmd=["ffmpeg","-v","error","-y"]; fl=[]
for i,(f,st,vol,ex) in enumerate(items):
    cmd+=["-i",f]
    ch=f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,"+(ex+"," if ex else "")+f"volume={vol},adelay={int(round(st*1000))}:all=1[a{i}]"
    fl.append(ch)
fl.append("".join(f"[a{i}]" for i in range(len(items)))+f"amix=inputs={len(items)}:normalize=0:dropout_transition=0,atrim=0:{TOTAL:.3f}[m]")
cmd+=["-filter_complex",";".join(fl),"-map","[m]","-c:a","pcm_s16le","build/mix2_raw.wav"]
subprocess.run(cmd,check=True)
