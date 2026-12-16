"""Synthesize the style's SFX kit (48 kHz mono WAV): whooshes, impact, ding, pops, sparkle.

Usage: python3 sfx.py OUT_DIR
"""
import numpy as np, wave, sys, os
from scipy.signal import butter, sosfilt

SR = 48000
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def save(name, x):
    x = np.nan_to_num(x)
    fo = int(0.015 * SR); x[-fo:] *= np.linspace(1, 0, fo)   # no clicks at the end
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def tv_bandpass(noise, f_curve, q=2.5, block=256):
    """Time-varying band-pass by processing blocks with moving centre freq."""
    out = np.zeros_like(noise)
    zi = None
    for i in range(0, len(noise), block):
        fc = float(np.clip(f_curve[i], 80, SR / 2 - 2000))
        bw = fc / q
        sos = butter(2, [max(30, fc - bw / 2), fc + bw / 2], "band", fs=SR, output="sos")
        seg = noise[i:i + block]
        if zi is None or zi.shape[0] != sos.shape[0]:
            zi = np.zeros((sos.shape[0], 2))
        y, zi = sosfilt(sos, seg, zi=zi)
        out[i:i + block] = y
    return out


def whoosh(dur=0.42, peak=0.30, f0=350, f1=4200, f2=700):
    n = int(dur * SR); t = np.arange(n) / SR
    pk = peak
    f = np.where(t < pk, f0 + (f1 - f0) * (t / pk) ** 1.6,
                 f1 + (f2 - f1) * (np.clip(t - pk, 0, None) / (dur - pk)) ** 0.7)
    x = tv_bandpass(rng.standard_normal(n), f, q=1.8)
    env = np.where(t < pk, (t / pk) ** 2.2, np.exp(-(t - pk) / ((dur - pk) / 3.5)))
    return x * env


def impact(dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28)
    click = sosfilt(butter(2, 2500, "low", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.012)
    tail = sosfilt(butter(2, [200, 1800], "band", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.18) * 0.25
    return body + 0.6 * click + tail


def ding(dur=1.3, f=1568.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.45)
         + 0.5 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t / 0.22)
         + 0.25 * np.sin(2 * np.pi * f * 3.02 * t) * np.exp(-t / 0.12)
         + 0.6 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t / 0.35) * (t > 0.09))
    att = np.minimum(1, t / 0.003)
    return x * att


def pop(dur=0.12, f0=1100, f1=380):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.018)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035)
    return x * np.minimum(1, t / 0.002)


def sparkle(dur=0.7):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for k, st in enumerate(np.linspace(0, 0.32, 7)):
        f = 2600 + 450 * k + rng.uniform(-80, 80)
        m = t >= st
        tt = t[m] - st
        x[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.09) * np.minimum(1, tt / 0.004) * 0.6
    air = sosfilt(butter(2, 7000, "high", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.08) * 0.02
    return x + air


def boom_soft(dur=1.8):
    """Deep, clickless low hit with a soft swell - for premium reveals."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = 44 + 30 * np.exp(-t / 0.12)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55) * np.minimum(1, t / 0.018)
    air = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), rng.standard_normal(n))
    air *= np.exp(-t / 0.45) * np.minimum(1, t / 0.05) * 0.18
    return body + air


def chime(dur=2.4, f=1046.5):
    """Soft bell: slow attack, long glassy decay."""
    n = int(dur * SR); t = np.arange(n) / SR
    att = np.minimum(1, t / 0.008)
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9)
         + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.5)
         + 0.18 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.3)
         + 0.5 * np.sin(2 * np.pi * f * 1.5 * t + 0.4) * np.exp(-t / 0.7) * (t > 0.12))
    return x * att


save("boom_soft.wav", boom_soft())
save("chime.wav", chime())
save("whoosh.wav", whoosh())
save("whoosh_soft.wav", whoosh(dur=0.32, peak=0.22, f0=500, f1=2600, f2=900))
save("whoosh_big.wav", whoosh(dur=0.6, peak=0.42, f0=250, f1=5000, f2=500))
save("impact.wav", impact())
save("ding.wav", ding())
save("pop.wav", pop())
save("pop_hi.wav", pop(f0=1500, f1=600))
save("sparkle.wav", sparkle())
print("ok")
