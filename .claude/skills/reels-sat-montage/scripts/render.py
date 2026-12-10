"""SAT-matematika style renderer.
  frames:  ffmpeg(raw rgb24 graded source) | python3 render3.py | ffmpeg(encode)
  still:   python3 render3.py --still T out.png
"""
import sys, math, functools, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib, os
S = importlib.import_module(os.environ.get('STORY', 'story'))

W, H, FPS = 1080, 1920, 30
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(SKILL, 'assets', 'fonts') + '/'
MODELS = os.path.expanduser(os.environ.get('REELS_MODELS', '~/.cache/reels-sat-montage'))
CREAM = (243, 239, 230); GREEN = (57, 232, 124); RED = (239, 59, 92); YEL = (246, 207, 63)
DARK = (16, 18, 16)
COL = {None: CREAM, 'g': GREEN, 'r': RED, 'y': YEL}
COL.update(getattr(S, 'COLS', {}))
STRIKE = getattr(S, 'STRIKE_COL', CREAM)

# ---------------------------------------------------------------- fonts
@functools.lru_cache(None)
def anton(sz): return ImageFont.truetype(A + 'Anton.ttf', sz)
@functools.lru_cache(None)
def mont(sz, wt=800):
    f = ImageFont.truetype(A + 'Montserrat.ttf', sz); f.set_variation_by_axes([wt]); return f
@functools.lru_cache(None)
def playfair(sz, wt=600):
    f = ImageFont.truetype(A + 'PlayfairItalic.ttf', sz); f.set_variation_by_axes([wt]); return f

def ease_out(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def shadow(img, blur=10, alpha=150, off=(0, 6)):
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    pad = blur * 2
    out = Image.new('RGBA', (img.size[0] + 2 * pad, img.size[1] + 2 * pad), (0, 0, 0, 0))
    out.alpha_composite(sh, (pad + off[0], pad + off[1])); out.alpha_composite(img, (pad, pad))
    return out, pad

def put(canvas, img, x, y, scale=1.0, alpha=1.0, anchor='lt', rot=0.0, blur=0.0):
    """paste img with its anchor point at (x, y)."""
    if alpha <= 0.01 or scale <= 0.01: return
    if blur > 0.5: img = img.filter(ImageFilter.GaussianBlur(blur))
    if abs(scale - 1) > 1e-3:
        img = img.resize((max(1, round(img.size[0] * scale)), max(1, round(img.size[1] * scale))), Image.BICUBIC)
    if abs(rot) > 0.01: img = img.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    w, h = img.size
    ox = {'l': 0, 'm': w / 2, 'r': w}[anchor[0]]; oy = {'t': 0, 'm': h / 2, 'b': h}[anchor[1]]
    px, py = int(round(x - ox)), int(round(y - oy))
    l, t_ = max(0, -px), max(0, -py)
    r, b = min(w, canvas.size[0] - px), min(h, canvas.size[1] - py)
    if r <= l or b <= t_: return
    if (l, t_, r, b) != (0, 0, w, h): img = img.crop((l, t_, r, b))
    canvas.alpha_composite(img, (px + l, py + t_))

# ---------------------------------------------------------------- headline
HEAD_TOP = 205
@functools.lru_cache(None)
def head_img(lines, color):
    """giant condensed headline, lines centred; returns RGBA (W x h) and glyph bottom y (in canvas coords)."""
    lines = list(lines)
    sizes = []
    for ln in lines:
        sz = 250 if len(lines) > 1 else 300
        while anton(sz).getlength(ln) > 990: sz -= 4
        sizes.append(sz)
    sz = min(sizes) if len(lines) > 1 else sizes[0]
    f = anton(sz)
    cap = f.getbbox('H')[3] - f.getbbox('H')[1]
    gap = int(cap * 0.10)
    h = HEAD_TOP + len(lines) * (cap + gap) + 60
    img = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y = HEAD_TOP; boxes = []
    for ln in lines:
        top_off = f.getbbox('H')[1]
        d.text((W / 2, y - top_off), ln, font=f, fill=color, anchor='mt')
        bb = d.textbbox((W / 2, y - top_off), ln, font=f, anchor='mt')
        boxes.append((bb[0], y, bb[2], y + cap)); y += cap + gap
    return img, y - gap, tuple(boxes)

def draw_head(canvas, t):
    for t_in, t_out, lines, cols, strike in S.HEADS:
        if not (t_in <= t < t_out + 0.001): continue
        cur = None; tc = None
        for tt, c in cols:
            if t >= tt: cur, tc = c, tt
        img, bottom, boxes = head_img(tuple(lines), COL[cur])
        a_in = ease_out((t - t_in) / 0.35); a_out = 1 - ease_io((t - (t_out - 0.15)) / 0.15)
        alpha = a_in * a_out
        scale = 1.08 - 0.08 * ease_out((t - t_in) / 0.45)
        blur = 16 * (1 - ease_out((t - t_in) / 0.35))
        if tc is not None and tc > t_in:
            k = (t - tc) / 0.32
            if k < 1: scale *= 1 + 0.05 * math.sin(math.pi * min(max(k, 0), 1))
            if k < 0.45:      # crossfade from previous colour
                prev = None
                for tt, c in cols:
                    if tt < tc: prev = c
                pimg, _, _ = head_img(tuple(lines), COL[prev])
                put(canvas, pimg, W / 2, HEAD_TOP + (bottom - HEAD_TOP) / 2, scale, alpha * (1 - k / 0.45), 'mm')
                alpha *= k / 0.45
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); lay.alpha_composite(img)
        if strike is not None and t >= strike:
            p = ease_out((t - strike) / 0.28)
            d = ImageDraw.Draw(lay)
            for (x0, y0, x1, y1) in boxes:
                cy = (y0 + y1) / 2; xa, xb = x0 - 30, x1 + 30
                xe = xa + (xb - xa) * p
                d.line([(xa, cy + 18), (xe, cy + 18 - 36 * (xe - xa) / (xb - xa))], fill=STRIKE, width=20)
        put(canvas, lay, W / 2, HEAD_TOP + (bottom - HEAD_TOP) / 2, scale, alpha, 'mm', blur=blur)
    return

def head_bottom(t):
    for t_in, t_out, lines, cols, strike in S.HEADS:
        if t_in <= t < t_out:
            return head_img(tuple(lines), CREAM)[1]
    return 520

# ---------------------------------------------------------------- top progress bar
def draw_bar(c, t):
    if t >= S.CTA[0] + 0.25: return
    a = ease_out(t / 0.4) * (1 - ease_io((t - S.CTA[0]) / 0.25))
    lay = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = mont(30, 800)
    done = [s for s in S.STEPS if t >= s[0]]
    d.text((60, 86), S.LABEL, font=f, fill=CREAM, anchor='ls')
    d.text((W - 60, 86), f'{len(done)}/{S.NSTEPS}', font=f, fill=CREAM, anchor='rs')
    gap = 14; x0 = 60; seg = (W - 120 - gap * (S.NSTEPS - 1)) / S.NSTEPS
    for i in range(S.NSTEPS):
        xa = x0 + i * (seg + gap); xb = xa + seg
        d.rounded_rectangle([xa, 106, xb, 116], 5, fill=(255, 255, 255, 60))
        if i < len(done):
            ts, cc = done[i]; p = ease_out((t - ts) / 0.35)
            if p > 0: d.rounded_rectangle([xa, 106, xa + max(10, seg * p), 116], 5, fill=GREEN if cc == 'g' else RED)
    put(c, shadow(lay, 6, 120, (0, 2))[0], -12, -12, alpha=a)

# ---------------------------------------------------------------- badges, tags, bullets
@functools.lru_cache(None)
def badge_img(kind, text):
    f = mont(46, 900)
    fill = GREEN if kind == 'ok' else RED
    tcol = (14, 22, 16) if kind == 'ok' else (255, 255, 255)
    ic = 58; padx = 22; tw = int(f.getlength(text)); h = 92
    w = padx + ic + 18 + tw + padx + 8
    S2 = 3
    img = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * S2 - 1, h * S2 - 1], 22 * S2, fill=fill)
    cx, cy, r = (padx + ic / 2) * S2, h / 2 * S2, ic / 2 * S2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    lw = int(7 * S2)
    if kind == 'ok':
        d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .36), (cx + r * .5, cy - r * .32)], fill=fill, width=lw, joint='curve')
    elif kind == 'no':
        k = r * .36
        d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=fill, width=lw); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=fill, width=lw)
    else:  # down arrow
        d.line([(cx, cy - r * .45), (cx, cy + r * .35)], fill=fill, width=lw)
        d.line([(cx - r * .38, cy + r * .02), (cx, cy + r * .42), (cx + r * .38, cy + r * .02)], fill=fill, width=lw, joint='curve')
    img = img.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(img)
    d.text((padx + ic + 18, h / 2 + 2), text, font=f, fill=tcol, anchor='lm')
    return shadow(img, 12, 140, (0, 8))[0]

@functools.lru_cache(None)
def tag_img(text):
    f = mont(36, 800); tw = int(f.getlength(text)); h = 62; w = tw + 44
    img = Image.new('RGBA', (w * 3, h * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], 14 * 3, fill=YEL)
    img = img.resize((w, h), Image.LANCZOS); ImageDraw.Draw(img).text((22, h / 2 + 1), text, font=f, fill=(20, 20, 20), anchor='lm')
    return shadow(img, 10, 120, (0, 6))[0]

@functools.lru_cache(None)
def bullet_img(text):
    f = mont(36, 800); tw = int(f.getlength(text)); h = 50
    img = Image.new('RGBA', (tw + 50, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.polygon([(4, 34), (13, 18), (22, 34)], fill=YEL)
    d.text((36, h / 2), text, font=f, fill=CREAM, anchor='lm')
    return shadow(img, 6, 200, (0, 3))[0]

def life(t, t_in, t_out, din=0.3, dout=0.18):
    return ease_out((t - t_in) / din) * (1 - ease_io((t - (t_out - dout)) / dout)), (t - t_in)

STACK_X = 46
def draw_stack(c, t):
    y = head_bottom(t) + 34
    bl = [b for b in S.BULLETS if b[0] <= t < b[1]]
    for t_in, t_out, slot, text in bl:
        a, dt = life(t, t_in, t_out)
        put(c, bullet_img(text), STACK_X + (1 - ease_out(dt / 0.3)) * -30, y + slot * 56, alpha=a)
    if bl: y += (max(b[2] for b in bl) + 1) * 56 + 10
    for t_in, t_out, text in S.TAGS:
        if t_in <= t < t_out:
            a, dt = life(t, t_in, t_out)
            put(c, tag_img(text), STACK_X, y + (1 - ease_out(dt / 0.3)) * 25, alpha=a)
            y += 80
    for t_in, t_out, kind, text in S.BADGES:
        if t_in <= t < t_out:
            a, dt = life(t, t_in, t_out, 0.12)
            img = badge_img(kind, text)
            s = 0.55 + 0.45 * back(dt / 0.38)
            put(c, img, STACK_X + img.size[0] / 2 - 10, y + img.size[1] / 2, s, a, 'mm', rot=4.0)

def draw_intro(c, t):
    t_in, t_out, text = S.INTRO_SUB
    if not (t_in <= t < t_out): return
    a, dt = life(t, t_in, t_out, 0.4, 0.25)
    f = playfair(84, 600)
    img = Image.new('RGBA', (int(f.getlength(text)) + 40, 130), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((20, 65), text, font=f, fill=YEL, anchor='lm')
    put(c, shadow(img, 10, 170, (0, 4))[0], W / 2, head_bottom(t) + 70 + (1 - ease_out(dt / 0.4)) * 20, alpha=a, anchor='mm')

# ---------------------------------------------------------------- subtitles
SUB_Y = 1395
def parse(text):
    words = []; hl = False
    for tok in text.split(' '):
        st = tok.startswith('*'); en = tok.endswith('*')
        if st: hl = True
        words.append((tok.strip('*'), hl))
        if en: hl = False
    return words

@functools.lru_cache(None)
def sub_layout(text):
    f = mont(58, 800); words = parse(text); sp = f.getlength(' ') * 1.6
    lines, cur, cw = [], [], 0
    for w, hl in words:
        ww = f.getlength(w)
        if cur and cw + sp + ww > 900: lines.append(cur); cur, cw = [], 0
        cur.append((w, hl, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return f, sp, lines

def draw_subs(c, t):
    for st, en, text in S.SUBS:
        if not (st <= t < en + 0.12): continue
        f, sp, lines = sub_layout(text)
        aout = 1 - ease_io((t - en) / 0.12)
        nwords = sum(len(l) for l in lines); reveal = max(0.25, (en - st) * 0.55)
        lay = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        k = 0; lh = 70
        y0 = 100 - (len(lines) * lh) / 2 + lh / 2
        for li, ln in enumerate(lines):
            tw = sum(w[2] for w in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
            for w, hl, ww in ln:
                tw_ = st + reveal * k / max(1, nwords)
                a = ease_out((t - tw_) / 0.16)
                if a > 0:
                    col = YEL if hl else (255, 255, 255)
                    d.text((x, y0 + li * lh + (1 - a) * 10), w, font=f, fill=(*col, int(255 * a)), anchor='lm')
                x += ww + sp; k += 1
        img, pad = shadow(lay, 8, 210, (0, 3))
        put(c, img, -pad, SUB_Y - 100 - pad, alpha=aout)
        break

# ---------------------------------------------------------------- summary panel + CTA
@functools.lru_cache(None)
def icon(kind, d=44):
    S2 = 4; img = Image.new('RGBA', (d * S2, d * S2), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    fill = GREEN if kind == 'ok' else RED
    dr.ellipse([0, 0, d * S2 - 1, d * S2 - 1], fill=fill); r = d * S2 / 2; cx = cy = r; lw = int(d * S2 * .13)
    if kind == 'ok': dr.line([(cx - r * .42, cy + r * .02), (cx - r * .1, cy + r * .34), (cx + r * .45, cy - r * .3)], fill='white', width=lw, joint='curve')
    elif kind == 'no':
        k = r * .33; dr.line([(cx - k, cy - k), (cx + k, cy + k)], fill='white', width=lw); dr.line([(cx - k, cy + k), (cx + k, cy - k)], fill='white', width=lw)
    else:
        dr.line([(cx, cy - r * .45), (cx, cy + r * .3)], fill='white', width=lw)
        dr.line([(cx - r * .35, cy), (cx, cy + r * .4), (cx + r * .35, cy)], fill='white', width=lw, joint='curve')
    return img.resize((d, d), Image.LANCZOS)

def draw_panel(c, t):
    t_in, t_out, title, rows = S.PANEL
    if not (t_in <= t < t_out): return
    a, dt = life(t, t_in, t_out, 0.3, 0.2)
    pw, rh = 600, 60; ph = 135 + rh * len(rows) + 20
    lay = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 34, fill=(14, 14, 14, 205), outline=(255, 255, 255, 30), width=2)
    d.text((32, 38), title, font=anton(64), fill=CREAM, anchor='lt')
    f = mont(35, 800)
    for i, (kind, text, struck) in enumerate(rows):
        ra = ease_out((dt - 0.25 - i * 0.14) / 0.25)
        if ra <= 0: continue
        y = 140 + i * rh + rh / 2
        ic = icon(kind).copy(); ic.putalpha(ic.split()[3].point(lambda v: int(v * ra)))
        lay.alpha_composite(ic, (36, int(y - 22)))
        col = (230, 120, 135) if struck else (255, 255, 255)
        d.text((100 + (1 - ra) * 20, y), text, font=f, fill=(*col, int(255 * ra)), anchor='lm')
        if struck:
            tw = f.getlength(text); p = ease_out((dt - 0.45 - i * 0.14) / 0.25)
            if p > 0: d.line([(100, y + 2), (100 + tw * p, y + 2)], fill=(*RED, int(255 * ra)), width=5)
    img, pad = shadow(lay, 18, 150, (0, 10))
    put(c, img, 36 - pad, 560 - pad + (1 - ease_out(dt / 0.35)) * 30, alpha=a)

_CARD = None
def card():
    global _CARD
    if _CARD is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from card import build_card
        _CARD = build_card(S.CARD_NAME, S.CARD_HANDLE, getattr(S, 'CARD_AVATAR', None))
    return _CARD

def draw_card(c, t):
    t_in = S.CARD_IN
    if t < t_in: return
    dt = t - t_in; a = ease_out(dt / 0.4)
    put(c, card(), W / 2, S.CARD_Y + (1 - ease_out(dt / 0.45)) * 70, 1.0, a, 'mm')

def draw_cta(c, t):
    t_in, text = S.CTA
    if t < t_in: return
    dt = t - t_in; a = ease_out(dt / 0.3)
    w, h = 960, 150
    S2 = 3; lay = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w * S2 - 1, h * S2 - 1], 30 * S2, fill=(255, 255, 255))
    d.rounded_rectangle([28 * S2, 37 * S2, 104 * S2, 113 * S2], 18 * S2, fill=YEL)
    d.rounded_rectangle([46 * S2, 56 * S2, 86 * S2, 86 * S2], 4 * S2, fill=(20, 20, 20))
    d.polygon([(52 * S2, 85 * S2), (52 * S2, 96 * S2), (62 * S2, 85 * S2)], fill=(20, 20, 20))
    lay = lay.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(lay)
    f = mont(46, 800)
    words = text.split(' '); l1 = ' '.join(words[:3]); l2 = ' '.join(words[3:])
    d.text((128, 52), l1, font=f, fill=(18, 18, 18), anchor='lm'); d.text((128, 104), l2, font=f, fill=(18, 18, 18), anchor='lm')
    img, pad = shadow(lay, 20, 160, (0, 10))
    s = 0.85 + 0.15 * back(dt / 0.4)
    put(c, img, W / 2, S.CTA_Y, s, a, 'mm')

# ---------------------------------------------------------------- phone number pill
_PH = {}
def phone_parts():
    if not _PH:
        _, num, label, col = S.PHONE
        fn = mont(64, 900); fl = mont(30, 800)
        tw = max(fn.getlength(num), fl.getlength(label)); h = 156; ic = 112
        w = int(24 + ic + 26 + tw + 44)
        S2 = 3; lay = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([0, 0, w * S2 - 1, h * S2 - 1], 40 * S2, fill=(255, 255, 255))
        lay = lay.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(lay)
        x = 24 + ic + 26
        d.text((x, 50), label, font=fl, fill=col, anchor='lm')
        d.text((x, 102), num, font=fn, fill=(22, 20, 18), anchor='lm')
        _PH['pill'] = shadow(lay, 22, 150, (0, 10))
        icn = Image.new('RGBA', (ic * S2, ic * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(icn)
        d.ellipse([0, 0, ic * S2 - 1, ic * S2 - 1], fill=col)
        d.text((ic * S2 / 2, ic * S2 / 2 + 4 * S2), '\u260e', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 66 * S2), fill=(255, 255, 255), anchor='mm')
        _PH['icon'] = icn.resize((ic, ic), Image.LANCZOS); _PH['ic'] = ic
    return _PH

def draw_phone(c, t):
    t_in = S.PHONE[0]
    if t < t_in: return
    P = phone_parts(); (img, pad) = P['pill']; dt = t - t_in
    a = ease_out(dt / 0.35); y = S.PHONE_Y + (1 - ease_out(dt / 0.5)) * 90
    s = 0.9 + 0.1 * back(dt / 0.45)
    lay = img.copy()
    k = (dt - 0.5) % 2.4
    rot = 14 * math.sin(k * 40) * (1 - k / 0.6) if 0 <= k < 0.6 and dt > 0.5 else 0.0
    ico = P['icon'].rotate(rot, resample=Image.BICUBIC)
    lay.alpha_composite(ico, (pad + 24, pad + (img.size[1] - 2 * pad - P['ic']) // 2))
    put(c, lay, W / 2, y, s, a, 'mm')


# ---------------------------------------------------------------- like button (heart tap)
LIKE_RED = (255, 48, 84)
def heart_pts(cx, cy, s, n=160):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    return pts

@functools.lru_cache(None)
def heart_img(filled, size=350):
    S2 = 3; D = size * S2
    img = Image.new('RGBA', (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = D / 38; pts = heart_pts(D / 2, D / 2 - 2.5 * s, s)
    if filled:
        d.polygon(pts, fill=LIKE_RED)
    else:
        d.polygon(pts, fill=(0, 0, 0, 70))
        d.line(pts + [pts[0], pts[1]], fill=(255, 255, 255), width=int(D * 0.055), joint='curve')
    img = img.resize((size, size), Image.LANCZOS)
    return shadow(img, 16, 170, (0, 8))[0]

@functools.lru_cache(None)
def dot_img(r, col):
    S2 = 4; img = Image.new('RGBA', (2 * r * S2, 2 * r * S2), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([0, 0, 2 * r * S2 - 1, 2 * r * S2 - 1], fill=col)
    return img.resize((2 * r, 2 * r), Image.LANCZOS)

def ring(c, cx, cy, r, w, col, a):
    if a <= 0.01 or r < 2: return
    R = int(r + w + 2); lay = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([R - r, R - r, R + r, R + r], outline=(*col, int(255 * a)), width=max(1, int(w)))
    put(c, lay, cx, cy, anchor='mm')

def draw_like(c, t):
    """LIKE = (t_in, t_tap, cx, cy): outline heart pops in, a finger dot taps it at t_tap,
    the heart fills red with a burst and keeps a soft pulse to the end."""
    t_in, t_tap, cx, cy = S.LIKE
    if t < t_in: return
    dt = t - t_in; a = ease_out(dt / 0.25)
    sc = 0.4 + 0.6 * back(dt / 0.45)
    if t < t_tap:
        k = (t - (t_tap - 0.14)) / 0.14
        if k > 0: sc *= 1 - 0.14 * ease_io(k)                        # pressed in
        put(c, heart_img(False), cx, cy, sc, a, 'mm')
    else:
        k = (t - t_tap) / 0.38
        sc *= (0.86 + 0.14 * ease_out(k)) * (1 + 0.22 * math.sin(math.pi * min(k, 1)))
        if k >= 1: sc *= 1 + 0.035 * math.sin(2 * math.pi * (t - t_tap - 0.38) / 0.9)
        if k < 0.25: put(c, heart_img(False), cx, cy, sc, 1 - k / 0.25, 'mm')
        put(c, heart_img(True), cx, cy, sc, min(1.0, k / 0.25 + 0.2), 'mm')
        kb = (t - t_tap) / 0.55                                         # burst
        if kb < 1:
            e = ease_out(kb)
            ring(c, cx, cy, 120 + 150 * e, 14 * (1 - kb) + 1, LIKE_RED, 1 - kb)
            ring(c, cx, cy, 90 + 210 * e, 6 * (1 - kb) + 1, YEL, 0.8 * (1 - kb))
            for j in range(12):
                ang = 2 * math.pi * j / 12 + 0.26
                dist = 150 + (150 if j % 2 else 110) * e
                col = (LIKE_RED, YEL, (255, 255, 255))[j % 3]
                r = int(14 if j % 2 else 10)
                img = dot_img(r, col)
                put(c, img, cx + dist * math.cos(ang), cy + dist * math.sin(ang), max(0.05, 1 - kb), 1 - kb ** 2, 'mm')
    # finger dot: glides in from the lower right, taps, ripples
    f0 = t_tap - 0.5
    if f0 <= t < t_tap + 0.45:
        if t < t_tap:
            p = ease_io((t - f0) / 0.5); fx = cx + 230 * (1 - p); fy = cy + 260 * (1 - p)
            put(c, dot_img(46, (255, 255, 255, 150)), fx, fy, 1.0 - 0.2 * p, ease_out((t - f0) / 0.2), 'mm')
        else:
            k = (t - t_tap) / 0.45
            put(c, dot_img(46, (255, 255, 255, 150)), cx, cy, 0.8, 1 - k, 'mm')
            ring(c, cx, cy, 46 + 90 * ease_out(k), 6, (255, 255, 255), 0.8 * (1 - k))

# ---------------------------------------------------------------- camera
def cam(t):
    for i, (s, z0, z1, px, py) in enumerate(S.CAM):
        e = S.CAM[i + 1][0] if i + 1 < len(S.CAM) else S.DUR
        if s <= t < e:
            x = (t - s) / (e - s); z = z0 + (z1 - z0) * ease_io(x); break
    else:
        s, z0, z, px, py = S.CAM[-1]
    dx = dy = 0.0
    for s0, d, amp in S.SHAKES:
        if s0 <= t < s0 + d:
            k = (t - s0) / d; a = amp * (1 - k) ** 2
            dx += a * math.sin(t * 97); dy += a * math.cos(t * 73)
    fx, fy = S.FACE
    cw, ch = W / z, H / z
    x0 = fx - px * cw + dx / z; y0 = fy - py * ch + dy / z
    x0 = min(max(x0, 0), W - cw); y0 = min(max(y0, 0), H - ch)
    return np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])

# ---------------------------------------------------------------- segmentation
class Matte:
    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        self.mp = mp
        o = vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=os.path.join(MODELS, 'selfie_multiclass.tflite')),
                                         running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True)
        self.seg = vision.ImageSegmenter.create_from_options(o); self.prev = None; self.ts = 0
    def __call__(self, rgb):
        r = self.seg.segment_for_video(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)), self.ts)
        self.ts += 33
        m = 1 - r.confidence_masks[0].numpy_view()
        small = cv2.resize(rgb, (540, 960), interpolation=cv2.INTER_AREA)
        m = cv2.resize(m, (540, 960), interpolation=cv2.INTER_LINEAR)
        m = cv2.ximgproc.guidedFilter(small, m.astype(np.float32), 6, 1e-3)
        m = np.clip((m - 0.35) / 0.3, 0, 1)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        if self.prev is not None: m = 0.6 * m + 0.4 * self.prev
        self.prev = m
        return m.astype(np.float32)

# ---------------------------------------------------------------- frame
_yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
SHADE = (1 - 0.55 * np.clip((0.20 - _yy) / 0.20, 0, 1) ** 1.5) * (1 - 0.75 * np.clip((_yy - 0.62) / 0.38, 0, 1) ** 1.3)
SHADE = SHADE[..., None]
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 4.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]

def compose(src_rgb, mask, t, i=0):
    M = cam(t)
    bg = cv2.warpAffine(src_rgb, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    m = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]
    bg *= SHADE
    behind = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_head(behind, t)
    b = np.asarray(behind, dtype=np.float32); ab = b[..., 3:4] / 255
    out = bg * (1 - ab) + b[..., :3] * ab
    out = out * (1 - m) + bg * m
    front = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_intro(front, t); draw_stack(front, t); draw_card(front, t)
    if getattr(S, 'CTA_ON', False): draw_cta(front, t)
    if hasattr(S, 'PHONE'): draw_phone(front, t)
    if hasattr(S, 'LIKE'): draw_like(front, t)
    draw_subs(front, t)
    f = np.asarray(front, dtype=np.float32); af = f[..., 3:4] / 255
    out = out * (1 - af) + f[..., :3] * af
    g = GRAIN[i % len(GRAIN)]; out += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    matte = Matte()
    if len(sys.argv) > 1 and sys.argv[1] == '--still':
        t = float(sys.argv[2]); src = sys.argv[4]
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', open(os.environ.get('GRADE', os.path.join(SKILL, 'grades', 'dark.txt'))).read().strip(),
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        rgb = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        Image.fromarray(compose(rgb, matte(rgb), t)).save(sys.argv[3])
    else:
        T0 = float(os.environ.get('T0', 0)); n = int(round((S.DUR - T0) * FPS)); fsz = W * H * 3
        inp, out = sys.stdin.buffer, sys.stdout.buffer
        for i in range(n):
            buf = inp.read(fsz)
            if len(buf) < fsz: break
            rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            out.write(compose(rgb, matte(rgb), T0 + i / FPS, i).tobytes())
            if i % 150 == 0: print(f'frame {i}/{n}', file=sys.stderr, flush=True)
