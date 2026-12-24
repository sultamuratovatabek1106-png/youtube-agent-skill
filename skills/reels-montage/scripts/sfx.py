#!/usr/bin/env python3
"""Synthesized SFX track: whoosh before section headers, at the very start and at each B-roll cut;
quiet tick when a key word appears. Nothing downloaded, nothing licensed.
usage: sfx.py WORKDIR SECONDS [--inserts inserts.txt]   writes WORKDIR/sfx.wav"""
import argparse, json, os, wave, numpy as np
p = argparse.ArgumentParser(); p.add_argument("wd"); p.add_argument("dur", type=float)
p.add_argument("--inserts", default=None); a = p.parse_args()
sr = 44100; N = int(sr*a.dur); out = np.zeros((N,2)); rng = np.random.default_rng(7)
def whoosh(d=0.55):
    n = int(sr*d); t = np.linspace(0,1,n); no = rng.standard_normal(n); al = 0.02+0.25*t**1.5
    y = np.zeros(n); s = s2 = 0.0
    for i in range(n): s += al[i]*(no[i]-s); s2 += al[i]*(s-s2); y[i] = s-0.6*s2
    y *= np.sin(np.pi*t**0.7)**2; y /= np.abs(y).max(); pan = np.linspace(-0.6,0.6,n)
    return np.stack([y*(1-pan)/1.3, y*(1+pan)/1.3], 1)
def tick(d=0.09, f=1400):
    n = int(sr*d); t = np.arange(n)/sr
    y = np.sin(2*np.pi*f*t*(1-0.4*t/d))*np.exp(-t*55)+0.3*rng.standard_normal(n)*np.exp(-t*300)
    y /= np.abs(y).max(); return np.stack([y,y],1)
def place(snd, at, g):
    i = int(at*sr)
    if i < 0: snd = snd[-i:]; i = 0
    j = min(N, i+len(snd))
    if j > i: out[i:j] += snd[:j-i]*g
W = whoosh(); gp = os.path.join(a.wd, "groups.json")
if os.path.exists(gp):
    for g in json.load(open(gp)):
        for w, s0, e0, k in g:
            if k == "H": place(W, s0-0.4, 0.55)
            elif k == "K": place(tick(), s0-0.03, 0.12)
place(W, -0.15, 0.4)
if a.inserts:
    for line in open(a.inserts):
        q = line.split()
        if len(q) >= 3 and not line.startswith("#"): place(whoosh(0.4), float(q[1])-0.25, 0.28)
out = np.clip(out, -1, 1)
w = wave.open(os.path.join(a.wd,"sfx.wav"),"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out*32767).astype("<i2").tobytes()); w.close(); print("ok sfx.wav")
