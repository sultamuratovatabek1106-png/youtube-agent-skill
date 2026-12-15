import sys, json, glob, os, wave
import numpy as np
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
model_name, lang, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
os.makedirs(outdir, exist_ok=True)
for wav in sorted(glob.glob(os.path.join(sys.argv[4] if len(sys.argv) > 4 else "audio", "*.wav"))):
    n = os.path.basename(wav)[:-4]
    segs, info = m.transcribe(load(wav), language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
    out = []
    for s in segs:
        out.append({"start": s.start, "end": s.end, "text": s.text,
                    "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    json.dump(out, open(f"{outdir}/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, " | ".join(f"[{s['start']:.1f}] {s['text']}" for s in out), flush=True)
