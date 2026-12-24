#!/usr/bin/env python3
"""Synthesize a soft royalty-free background bed (pad + plucked arpeggio, Am-F-C-G).
usage: music.py OUT.wav SECONDS [--bar 4.0] [--seed 1]"""
import sys, wave, argparse, numpy as np
p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("dur", type=float)
p.add_argument("--bar", type=float, default=4.0); p.add_argument("--seed", type=int, default=1)
a = p.parse_args(); sr = 44100; dur = a.dur+1.0; bar = a.bar
t = np.arange(int(sr*dur))/sr; hz = lambda m: 440*2**((m-69)/12)
chords = [[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]; bass = [45,41,48,43]
pad = np.zeros_like(t); pl = np.zeros_like(t); rng = np.random.default_rng(a.seed)
for i in range(int(np.ceil(dur/bar))):
    c = chords[i%4]; s = i*bar; e = s+bar+1.5; m = (t>=s)&(t<e); tt = t[m]-s
    env = np.minimum(1, tt/1.2)*np.clip((e-t[m])/1.5, 0, 1)
    for n in c:
        for det in (-0.012, 0.012):
            ff = hz(n)*2**(det/12)
            pad[m] += env*(np.sin(2*np.pi*ff*tt)+0.3*np.sin(4*np.pi*ff*tt)+0.1*np.sin(6*np.pi*ff*tt))
    pad[m] += 1.6*env*np.sin(2*np.pi*hz(bass[i%4]-12)*tt)
    arp = [c[0]+12, c[2]+12, c[1]+12, c[3]+12]
    for k in range(8):
        ns = s+k*bar/8; f = hz(arp[k%4]); mm = (t>=ns)&(t<ns+2.0); u = t[mm]-ns
        pl[mm] += np.exp(-u*3)*(np.sin(2*np.pi*f*u)+0.25*np.sin(4*np.pi*f*u))*(0.6+0.2*rng.random())
x = pad/np.abs(pad).max()*0.55+pl/np.abs(pl).max()*0.35
x *= np.minimum(1, np.minimum(t/2.0, (dur-t)/3.0))
L = x.copy(); R = np.roll(x, int(0.013*sr))
for d, g in ((0.31,0.3),(0.62,0.15)):
    k = int(d*sr); L[k:] += g*x[:-k]; R[k+300:] += g*x[:-k-300]
st = np.stack([L,R],1); st /= np.abs(st).max()*1.05
w = wave.open(a.out,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((st*32767).astype("<i2").tobytes()); w.close(); print("ok", a.out)
