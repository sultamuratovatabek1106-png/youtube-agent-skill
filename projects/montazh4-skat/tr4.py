import json, numpy as np, wave
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
wf = wave.open("v16.wav"); A = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)/32768
out=[]
for t0,t1 in [(0,25.6),(24.8,49.6)]:
    seg=A[int(t0*16000):int(t1*16000)]
    s,_=m.transcribe(seg,language="kk",word_timestamps=True,condition_on_previous_text=False,beam_size=5)
    for x in s:
        print(f"{x.start+t0:6.2f}-{x.end+t0:6.2f} {x.text}")
        out.append({"s":x.start+t0,"e":x.end+t0,"text":x.text,"words":[[w.word.strip(),round(w.start+t0,3),round(w.end+t0,3)] for w in x.words]})
json.dump(out,open("words_kk.json","w"),ensure_ascii=False,indent=0)
