import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2], device="cpu", compute_type="int8")
import wave, numpy as np
wf=wave.open(sys.argv[1]); a=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(np.float32)/32768
segs, info = m.transcribe(a, language=sys.argv[3], word_timestamps=True, beam_size=5, vad_filter=False)
out=[]
for s in segs:
    for w in s.words:
        out.append([round(w.start,2), round(w.end,2), w.word.strip()])
json.dump(out, open(sys.argv[4],"w"), ensure_ascii=False)
for o in out: print(o)
