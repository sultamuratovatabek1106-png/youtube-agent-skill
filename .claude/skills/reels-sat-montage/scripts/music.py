"""Original background bed in the reference's character (dark, sub-heavy, ~80 BPM, F minor)
plus the sound-effects track keyed to the on-screen list. Writes music.wav and sfx.wav."""
import numpy as np, wave, sys

SR = 48000
import importlib, os
STY = importlib.import_module(os.environ.get('STORY', 'story'))
DUR = STY.DUR
BPM = 80.0
BEAT = 60 / BPM            # 0.75 s
BAR = 4 * BEAT             # 3 s
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

def write(path, st):
    st = np.clip(st, -1, 1)
    data = (st * 32767).astype('<i2')
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data.tobytes()); w.close()

try:
    from scipy.signal import lfilter, butter
    def lp(x, fc, order=2):
        b, a = butter(order, fc / (SR / 2), 'low'); return lfilter(b, a, x)
    def hp(x, fc, order=2):
        b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
    def bp(x, lo, hi, order=2):
        b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
except ImportError:
    sys.exit('scipy needed')

# F minor: Fm | Db | Ab | Eb   (one chord per bar, 12 s loop)
PROG = [  # (bass midi, chord tones midi)
    (29, [53, 56, 60]),   # F1  : F3 Ab3 C4
    (25, [49, 53, 56]),   # Db1 : Db3 F3 Ab3
    (32, [51, 56, 60]),   # Ab1 : Eb3 Ab3 C4
    (27, [51, 55, 58]),   # Eb1 : Eb3 G3 Bb3
]
nbars = int(np.ceil(DUR / BAR)) + 1
DRUMS_IN = 2 * BAR - BEAT * 0.0   # beat enters at 6.0 s, right after the hook
BREAK = min(getattr(STY, 'BREAK', DUR - 5.0), DUR)   # closing: drums drop out (default 5 s before the end)

def chord_at(bar):
    return PROG[bar % 4]

# ---------- sub bass: drone + 808-ish pulses on 1 and the "and" of 2 ----------
sub = np.zeros(N)
for b in range(nbars):
    root, _ = chord_at(b)
    f = hz(root + 12)          # F2-ish so it survives phone speakers after saturation
    t0 = b * BAR
    for off, amp in [(0, 1.0), (1.5 * BEAT, 0.7), (2 * BEAT, 0.85)]:
        s = t0 + off
        if s >= DUR: continue
        i0 = int(s * SR); L = min(int(1.6 * SR), N - i0)
        tt = np.arange(L) / SR
        drum_on = 1.0 if (s >= DRUMS_IN and s < BREAK) else 0.0
        if drum_on == 0 and off != 0: continue
        env = (1 - np.exp(-tt / 0.006)) * np.exp(-tt / (0.55 if drum_on else 1.4))
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-tt / 0.03))) / SR
        sub[i0:i0 + L] += amp * env * np.sin(ph)
# quiet continuous drone underneath, crossfaded per bar
drone = np.zeros(N)
for b in range(nbars):
    root, _ = chord_at(b)
    s = b * BAR; i0 = int(max(0, s - 0.3) * SR); i1 = min(N, int((s + BAR + 0.3) * SR))
    if i0 >= N: break
    tt = t[i0:i1]
    w = np.clip((tt - (s - 0.3)) / 0.6, 0, 1) * np.clip((s + BAR + 0.3 - tt) / 0.6, 0, 1)
    drone[i0:i1] += w * np.sin(2 * np.pi * hz(root + 12) * tt)
sub = np.tanh(1.8 * (sub + 0.35 * drone)) * 0.55

# ---------- kick (soft, felt) ----------
kick = np.zeros(N)
for b in range(nbars):
    for beat in (0, 2):
        s = b * BAR + beat * BEAT
        if s < DRUMS_IN or s >= BREAK: continue
        i0 = int(s * SR); L = min(int(0.35 * SR), N - i0); tt = np.arange(L) / SR
        ph = 2 * np.pi * np.cumsum(50 + 120 * np.exp(-tt / 0.025)) / SR
        kick[i0:i0 + L] += np.sin(ph) * np.exp(-tt / 0.12) * 0.8

# ---------- hats: soft 8ths with a little swing and random velocity ----------
noise = rng.standard_normal(N)
hatsrc = hp(noise, 7000, 4)
hats = np.zeros(N)
for b in range(nbars):
    for k in range(8):
        s = b * BAR + k * BEAT / 2 + (0.045 if k % 2 else 0)
        if s < DRUMS_IN + BAR or s >= BREAK: continue      # hats join one bar after the kick
        i0 = int(s * SR); L = min(int(0.08 * SR), N - i0); tt = np.arange(L) / SR
        v = (0.55 if k % 2 else 0.35) * rng.uniform(0.7, 1.0)
        hats[i0:i0 + L] += hatsrc[i0:i0 + L] * np.exp(-tt / 0.018) * v
# a soft rim/clap on beat 4 of every second bar for movement
rim = np.zeros(N)
clapsrc = bp(noise, 900, 3000, 2)
for b in range(nbars):
    if b % 2 == 0: continue
    s = b * BAR + 3 * BEAT
    if s < DRUMS_IN + BAR or s >= BREAK: continue
    i0 = int(s * SR); L = min(int(0.2 * SR), N - i0); tt = np.arange(L) / SR
    rim[i0:i0 + L] += clapsrc[i0:i0 + L] * np.exp(-tt / 0.05) * 0.5

# ---------- pad: detuned saws, low-passed, slow swell per chord ----------
def saw(f, tt, det):
    ph = (f * (1 + det) * tt) % 1.0
    return 2 * ph - 1
padL = np.zeros(N); padR = np.zeros(N)
for b in range(nbars):
    _, tones = chord_at(b)
    s = b * BAR; i0 = int(max(0, s - 0.4) * SR); i1 = min(N, int((s + BAR + 0.6) * SR))
    if i0 >= N: break
    tt = t[i0:i1]
    w = np.clip((tt - (s - 0.4)) / 1.0, 0, 1) * np.clip((s + BAR + 0.6 - tt) / 1.0, 0, 1)
    for m in tones:
        f = hz(m)
        padL[i0:i1] += w * (saw(f, tt, -0.004) + 0.6 * saw(f / 2, tt, 0.003))
        padR[i0:i1] += w * (saw(f, tt, 0.004) + 0.6 * saw(f / 2, tt, -0.003))
padL = lp(padL, 900, 2) * 0.07; padR = lp(padR, 900, 2) * 0.07

# ---------- bell/pluck motif: sparse arpeggio, ping-pong echo ----------
bell = np.zeros(N)
pattern = [0, None, 2, None, 1, None, 2, 3]   # 8ths, index into chord tones (+12)
for b in range(nbars):
    _, tones = chord_at(b)
    tones = [m + 12 for m in tones] + [tones[0] + 24]
    for k, idx in enumerate(pattern):
        if idx is None: continue
        s = b * BAR + k * BEAT / 2
        if s < BAR or s >= DUR - 0.5: continue          # enters on bar 2
        i0 = int(s * SR); L = min(int(1.2 * SR), N - i0); tt = np.arange(L) / SR
        f = hz(tones[idx])
        tone = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt / 0.08)
        bell[i0:i0 + L] += tone * np.exp(-tt / 0.35) * (1 - np.exp(-tt / 0.003)) * 0.12
d1 = int(BEAT * 0.75 * SR)
bellL = bell.copy(); bellR = np.zeros(N)
bellR[d1:] += 0.45 * bell[:-d1]
bellL[2 * d1:] += 0.25 * bell[:-2 * d1]
bellR[3 * d1:] += 0.12 * bell[:-3 * d1]

# ---------- riser into the break + final swell ----------
riser = np.zeros(N)
s0, s1 = BREAK - 2.0, BREAK
i0, i1 = max(0, int(s0 * SR)), min(N, int(s1 * SR))
if i1 - i0 > SR // 4:
    tt = np.arange(i1 - i0) / SR
    sweep = bp(noise[i0:i1], 1500, 8000, 2)
    riser[i0:i1] = sweep * (tt / (s1 - s0)) ** 2 * 0.25

# ---------- mix ----------
mono = sub + kick + hats * 0.5 + rim * 0.35 + riser
L = mono + padL + bellL
R = mono + padR + bellR
st = np.stack([L, R], 1)
# fades
fi = np.clip(t / 1.2, 0, 1); fo = np.clip((DUR - t) / 1.5, 0, 1)
st *= (fi * fo)[:, None]
st /= np.max(np.abs(st)) / 0.89
write(sys.argv[1] if len(sys.argv) > 1 else 'music.wav', st)

# ===================== SFX =====================
sfx = np.zeros((N, 2))
def add(s, sig, gain=1.0, pan=0.0):
    i0 = int(s * SR); L = min(len(sig), N - i0)
    if L <= 0: return
    sfx[i0:i0 + L, 0] += sig[:L] * gain * (1 - max(0, pan))
    sfx[i0:i0 + L, 1] += sig[:L] * gain * (1 + min(0, pan))

def whoosh(d=0.3):
    L = int(d * SR); tt = np.arange(L) / SR
    nz = rng.standard_normal(L)
    out = np.zeros(L)
    # moving band-pass: crossfade three bands for a sweep
    bands = [bp(nz, 400, 1200), bp(nz, 1200, 3500), bp(nz, 3500, 9000)]
    x = tt / d
    w = [np.clip(1 - abs(x * 2 - 0), 0, 1), np.clip(1 - abs(x * 2 - 1), 0, 1), np.clip(1 - abs(x * 2 - 2), 0, 1)]
    for bnd, ww in zip(bands, w): out += bnd * ww
    return out * np.sin(np.pi * x) ** 1.5

def pop():
    L = int(0.12 * SR); tt = np.arange(L) / SR
    f = 380 + 900 * np.exp(-tt / 0.012)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.035)

def ding(f0=1568):
    L = int(0.9 * SR); tt = np.arange(L) / SR
    s = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.01 * tt) * np.exp(-tt / 0.15)
         + 0.25 * np.sin(2 * np.pi * f0 * 1.5 * tt) * np.exp(-tt / 0.25))
    return s * np.exp(-tt / 0.28) * (1 - np.exp(-tt / 0.002))

def coin():
    """two quick high dings = 'cash' accent for the green results"""
    a = ding(1976); b = ding(2637)
    out = np.zeros(len(a) + int(0.07 * SR)); out[:len(a)] += a * 0.8; out[int(0.07 * SR):] += b
    return out

def wrong():
    L = int(0.45 * SR); tt = np.arange(L) / SR
    f = np.where(tt < 0.18, 233, 175)
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return lp(sq, 1800) * np.exp(-tt / 0.25) * (tt < 0.42)

def downer():
    L = int(0.35 * SR); tt = np.arange(L) / SR
    f = 520 * np.exp(-tt / 0.25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12)

def boom():
    L = int(1.4 * SR); tt = np.arange(L) / SR
    ph = 2 * np.pi * np.cumsum(38 + 70 * np.exp(-tt / 0.06)) / SR
    nz = lp(rng.standard_normal(L), 500) * np.exp(-tt / 0.05)
    return np.tanh(1.5 * (np.sin(ph) * np.exp(-tt / 0.45) + 0.4 * nz))

def shimmer():
    L = int(0.8 * SR); tt = np.arange(L) / SR
    out = np.zeros(L)
    for k, m in enumerate([77, 81, 84, 89]):
        i = int(k * 0.05 * SR); f = hz(m)
        seg = np.sin(2 * np.pi * f * tt[:L - i]) * np.exp(-tt[:L - i] / 0.25)
        out[i:] += seg
    return out * 0.5

def tick():
    L = int(0.05 * SR); tt = np.arange(L) / SR
    return hp(rng.standard_normal(L), 3000) * np.exp(-tt / 0.008)

S_ = STY
add(0.05, whoosh(0.5), 0.35)
for t_in, t_out, lines, cols, strike in S_.HEADS:
    if t_in > 0.1: add(t_in - 0.08, whoosh(0.32), 0.38, pan=0.0)
    if strike is not None: add(strike + 0.02, whoosh(0.18), 0.3, pan=0.3)
for t_in, t_out, kind, text in S_.BADGES:
    add(t_in, pop(), 0.45)
    if kind == 'ok': add(t_in + 0.03, coin(), 0.22)
    elif kind == 'no': add(t_in, wrong(), 0.22)
    else: add(t_in + 0.02, downer(), 0.35)
for t_in, t_out, text in S_.TAGS: add(t_in, tick(), 0.35, pan=-0.3); add(t_in, pop(), 0.2)
for t_in, t_out, slot, text in S_.BULLETS: add(t_in, tick(), 0.3, pan=-0.3)
add(S_.CARD_IN - 0.05, whoosh(0.4), 0.3, pan=-0.2); add(S_.CARD_IN + 0.3, pop(), 0.3)
if hasattr(S_, 'PHONE'):
    add(S_.PHONE[0] - 0.05, whoosh(0.4), 0.32, pan=-0.2); add(S_.PHONE[0] + 0.35, pop(), 0.4); add(S_.PHONE[0] + 0.4, coin(), 0.2)
if hasattr(S_, 'LIKE'):
    add(S_.LIKE[0] - 0.05, whoosh(0.3), 0.3); add(S_.LIKE[0] + 0.12, pop(), 0.35)
    add(S_.LIKE[1], pop(), 0.6); add(S_.LIKE[1] + 0.02, coin(), 0.3); add(S_.LIKE[1] + 0.05, shimmer(), 0.25)
for s0, d, amp in S_.SHAKES:
    if amp >= 8: add(s0, boom(), 0.55)
for s0, z0, z1, px, py in S_.CAM:
    if z0 >= 1.4: add(max(0, s0 - 0.02), boom(), 0.25)
sfx /= max(1e-9, np.max(np.abs(sfx))) / 0.8
write(sys.argv[2] if len(sys.argv) > 2 else 'sfx.wav', sfx)
print('ok')
