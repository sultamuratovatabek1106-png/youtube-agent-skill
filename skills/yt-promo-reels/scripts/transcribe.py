"""Word-level transcript of every .wav in a folder (faster-whisper, CPU).

Usage: python3 transcribe.py <wav_dir> [model] [lang ...]
Karakalpak is not a Whisper language: run with `uz kk` and merge by ear —
the kk (Cyrillic) pass usually has the best word boundaries.
Audio is read with the wave module because some PyAV builds break faster-whisper's decoder.
"""
import sys, glob, wave, numpy as np
from faster_whisper import WhisperModel

d = sys.argv[1]; model = sys.argv[2] if len(sys.argv) > 2 else "large-v3"; langs = sys.argv[3:] or [None]
m = WhisperModel(model, device="cpu", compute_type="int8")
for f in sorted(glob.glob(d + "/*.wav")):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    for lang in langs:
        segs, info = m.transcribe(a, language=lang, word_timestamps=True, beam_size=5)
        print("==", f, info.language)
        for s in segs:
            print(f"  [{s.start:.2f}-{s.end:.2f}] {s.text}")
            print("    ", " ".join(f"{x.word.strip()}@{x.start:.2f}" for x in s.words))
