"""Word-level transcript.  python3 -I asr.py audio_16k_mono.wav [medium] [kk] > words.txt
Karakalpak: use language 'kk' (Kazakh) with the medium model - best word timings. If a stretch comes back
empty (whisper sometimes skips 5-10 s), cut that stretch to its own wav and run again (also try 'uz')."""
import sys, numpy as np
from faster_whisper import WhisperModel
model = sys.argv[2] if len(sys.argv) > 2 else 'medium'; lang = sys.argv[3] if len(sys.argv) > 3 else 'kk'
m = WhisperModel(model, device="cpu", compute_type="int8")
a = np.frombuffer(open(sys.argv[1], "rb").read()[44:], dtype="<i2").astype("float32") / 32768
segs, info = m.transcribe(a, language=lang, word_timestamps=True, beam_size=5)
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
    print("   ", " ".join(f"{w.word.strip()}@{w.start:.2f}-{w.end:.2f}" for w in s.words))
