#!/usr/bin/env python3
"""Bright Reels cover 1080x1920 (dark-gold "expert" look): warm-graded frame of the speaker, golden glow,
headline block on top - white line, huge gold NUMBER + gold word, white line, black word on a yellow bar.
Everything important stays inside the centre 3:4 window (y 240..1680) that the profile grid shows.

usage: cover.py OUT.jpg FRAME.png --l1 "ATA-ANANIŃ" --num 3 --word "QÁTESI" --l3 "BALANI BILIMNEN" --bar "SUWITADI!"
                [--scale 1.2] [--dx -5] [--dy 375]
Pick the frame first: extract a few, choose calm face, eyes open, mouth nearly closed.
dx/dy move the (scaled) frame so the head sits just under the text block (~y 950-1000).
Also writes OUT_grid.jpg - the profile-grid crop, check it.
"""
import argparse, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("frame")
p.add_argument("--l1", default=""); p.add_argument("--num", default=""); p.add_argument("--word", default="")
p.add_argument("--l3", default=""); p.add_argument("--bar", default="")
p.add_argument("--scale", type=float, default=1.2); p.add_argument("--dx", type=int, default=-5); p.add_argument("--dy", type=int, default=375)
a = p.parse_args(); W, H = 1080, 1920
src = Image.open(a.frame).convert("RGB").resize((W, H))
im = src.resize((int(W*a.scale), int(H*a.scale)), Image.LANCZOS)
canvas = Image.new("RGB", (W, H), (12,10,8)); canvas.paste(im, (a.dx, a.dy))
x = np.asarray(canvas).astype(float)/255; x = np.clip((x-0.5)*1.18+0.5, 0, 1); x[...,0] *= 1.06; x[...,2] *= 0.88; x **= 1.05
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-560)/700)**2+((yy-(a.dy+915))/1000)**2)
x *= np.clip(1.15-0.75*r, 0.18, 1)[...,None]
x *= (1-0.82*np.clip(1-(yy-500)/550, 0, 1))[...,None]; x *= (1-0.75*np.clip((yy-1450)/400, 0, 1))[...,None]
canvas = Image.fromarray((np.clip(x,0,1)*255).astype("uint8"))
glow = Image.new("RGB", (W,H)); ImageDraw.Draw(glow).ellipse((240, a.dy+445, 880, a.dy+1085), fill=(255,170,40))
canvas = ImageChops.screen(canvas, ImageEnhance.Brightness(glow.filter(ImageFilter.GaussianBlur(170))).enhance(0.45)).convert("RGBA")
rng = np.random.default_rng(3); lay = Image.new("RGBA", (W,H), (0,0,0,0)); ld = ImageDraw.Draw(lay)
for _ in range(90):
    px, py = rng.integers(0,W), rng.integers(0,H); rr = rng.uniform(1,3.5)
    ld.ellipse((px-rr, py-rr, px+rr, py+rr), fill=(255,205,90,int(rng.uniform(60,190))))
canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
BI = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
def text_img(t, size, fill, stroke=10, sx=0.86, grad=None):
    f = ImageFont.truetype(BI, size); l, tp, rt, bt = f.getbbox(t, stroke_width=stroke); w, h = rt-l+20, bt-tp+20
    m = Image.new("L", (w,h)); ImageDraw.Draw(m).text((10-l, 10-tp), t, font=f, fill=255)
    ms = Image.new("L", (w,h)); ImageDraw.Draw(ms).text((10-l, 10-tp), t, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    if grad:
        tt = np.linspace(0,1,h)[:,None]; ar = np.zeros((h,w,3))
        for c in range(3): ar[...,c] = grad[0][c]*(1-tt)+grad[1][c]*tt
        col = Image.fromarray(ar.astype("uint8"))
    else: col = Image.new("RGB", (w,h), fill)
    o = Image.new("RGBA", (w,h), (0,0,0,0)); o.paste(Image.new("RGBA",(w,h),(0,0,0,255)), (0,0), ms); o.paste(col, (0,0), m)
    o = o.resize((int(w*sx), h), Image.LANCZOS)
    sh = Image.new("RGBA", (o.width+60, o.height+60), (0,0,0,0))
    sh.paste(Image.new("RGBA", o.size, (0,0,0,255)), (38,42), o.split()[3].point(lambda v: int(v*0.7)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(o, (30,30)); return sh
GOLD = ((255,236,140), (240,160,20)); y = 255
if a.l1: t = text_img(a.l1, 120, (255,255,255)); canvas.alpha_composite(t, ((W-t.width)//2, y)); y += t.height-55
if a.num or a.word:
    n = text_img(a.num or " ", 330, None, stroke=14, grad=GOLD); q = text_img(a.word, 190, None, stroke=12, grad=GOLD)
    x0 = (W-(n.width+q.width-70))//2; canvas.alpha_composite(n, (x0, y-20)); canvas.alpha_composite(q, (x0+n.width-70, y+95))
    y += n.height-40
if a.l3: t = text_img(a.l3, 92, (255,255,255), stroke=8); canvas.alpha_composite(t, ((W-t.width)//2, y)); y += t.height-40
if a.bar:
    sz = 112
    while True:                       # shrink the bar text until the bar fits the frame with a margin
        hl = text_img(a.bar, sz, (20,16,10), stroke=0)
        if hl.width-40+52+40 <= W-60 or sz <= 60: break
        sz -= 4
    bw, bh = hl.width-40+52, hl.height-60+26
    bar = Image.new("RGBA", (bw+40, bh+40), (0,0,0,0)); ImageDraw.Draw(bar).rounded_rectangle((20,20,20+bw,20+bh), radius=18, fill=(255,200,30,255))
    bar = bar.rotate(2.5, resample=Image.BICUBIC, expand=True); canvas.alpha_composite(bar, ((W-bar.width)//2, y+5))
    canvas.alpha_composite(hl, ((W-hl.width)//2+4, y+5+(bar.height-hl.height)//2-8))
c = canvas.convert("RGB"); c.save(a.out, quality=95)
c.crop((0,240,1080,1680)).resize((360,480)).save(a.out.rsplit(".",1)[0]+"_grid.jpg"); print("ok", a.out)
