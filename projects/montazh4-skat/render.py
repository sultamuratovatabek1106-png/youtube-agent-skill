"""Монтаж4 (SKAT, -25%): zooms, transitions, grade, minimal-lux captions, cards, end card.
Reads up.mp4 (1080x1920 upscaled, cut timeline), writes video_noaudio.mp4 + events.json.
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endcard_lux import LuxCard, EVENTS as LUX_EVENTS

W, H, FPS = 1080, 1920, 30
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
SANS = os.path.join(FONTS, "Montserrat.ttf")
SERIF = os.path.join(FONTS, "CormorantGaramond.ttf")
SERIF_IT = os.path.join(FONTS, "CormorantGaramond-Italic.ttf")
SCRIPT = os.path.join(FONTS, "GreatVibes.ttf")
CFG = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
SRC_N = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_packets", "-of", "csv=p=0", "up.mp4"], capture_output=True, text=True).stdout)
END_DUR = CFG["endcard"]["dur"] if CFG.get("endcard") else 0
N_END = int(round(END_DUR * FPS))
ONLY_FROM = float(os.environ.get("FROM", "0"))      # render only a tail (for quick end-card updates)


def ease_out(u): return 1 - (1 - u) ** 3
def ease_io(u): return u * u * (3 - 2 * u)
def cl(u): return max(0.0, min(1.0, u))


# ---------------- camera ----------------
SH = CFG["shots"]          # [t0, t1, ax, ay, z0, z1, kind]  kind: start|cut|jump|push


def camera(t):
    for i, (t0, t1, ax, ay, z0, z1, kind) in enumerate(SH):
        if t0 <= t < t1 or i == len(SH) - 1:
            u = cl((t - t0) / (t1 - t0))
            z = z0 + (z1 - z0) * ease_io(u)
            extra, blur, lift = 1.0, 0.0, 0.0
            if kind == "push" and i > 0:                 # smooth push from previous shot's end zoom
                pz = SH[i - 1][5]; pax, pay = SH[i - 1][2], SH[i - 1][3]
                v = cl((t - t0) / 0.45)
                e = ease_io(v)
                z = pz + (z - pz) * e
                ax = pax + (ax - pax) * e; ay = pay + (ay - pay) * e
            if kind == "cut":                             # incoming side of a zoom-blur transition
                v = cl((t - t0) / (7 / FPS))
                extra *= 1 + 0.09 * (1 - ease_out(v)); blur = 9 * (1 - v) ** 1.5; lift = 0.10 * (1 - v)
            if kind == "start":
                v = cl(t / 0.55)
                extra *= 1 + 0.12 * (1 - ease_out(v))
            # outgoing side of a zoom-blur into the next shot
            if i + 1 < len(SH) and SH[i + 1][6] == "cut":
                v = cl((t1 - t) / (5 / FPS))
                if v < 1:
                    w = 1 - v
                    extra *= 1 + 0.09 * w * w; blur = max(blur, 9 * w ** 1.5); lift = max(lift, 0.10 * w)
            return z * extra, ax, ay, blur, lift
    raise RuntimeError


def warp(fr, z, ax, ay):
    cw, ch = W / z, H / z
    x0 = min(max(ax * W - cw / 2, 0), W - cw); y0 = min(max(ay * H - ch / 2, 0), H - ch)
    M = np.array([[z, 0, -x0 * z], [0, z, -y0 * z]], np.float32)
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------------- grade ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.70)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
VIGN = np.clip(1.06 - 0.30 * r ** 2, 0.70, 1.0)
yn = yy / H
GRAD = 1 - 0.24 * np.clip((yn - 0.56) / 0.44, 0, 1) ** 1.4          # soft dark floor for captions
SHADE = (VIGN * GRAD)[..., None]
RNG = np.random.default_rng(5)


def grade(img):
    x = img.astype(np.float32)
    l = x.mean(axis=2, keepdims=True)
    x = l + (x - l) * 1.06                                           # saturation
    x = (x - 128) * 1.07 + 128 + 1.5                                 # contrast
    x[..., 2] *= 1.012; x[..., 0] *= 0.985                           # a touch warm
    small = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hl = np.clip(small - 175, 0, None)
    hl = cv2.GaussianBlur(hl, (0, 0), 7)
    x += 0.55 * cv2.resize(hl, (W, H), interpolation=cv2.INTER_LINEAR)  # bloom on the fairy lights
    x *= SHADE
    return x


def grain(x):
    n = RNG.normal(0, 2.4, (H // 2, W // 2)).astype(np.float32)
    x += cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return x


# ---------------- type ----------------
def font(path, sz, wght=None):
    f = ImageFont.truetype(path, int(sz))
    if wght is not None:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


def text_sprite(txt, f, track_em=0.0, color=(255, 255, 255)):
    """RGBA float32 (BGR order) sprite with letter-spacing; returns spr, baseline_y_in_sprite."""
    asc, desc = f.getmetrics(); pad = 40
    tr = track_em * f.size
    adv = [f.getlength(c, features=["lnum"]) for c in txt]
    wid = sum(adv) + tr * max(0, len(txt) - 1)
    im = Image.new("RGBA", (int(wid + 2 * pad), asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); x = pad
    if track_em == 0:                         # whole string: keeps script joins and kerning
        wid = f.getlength(txt, features=["lnum"])
        im = Image.new("RGBA", (int(wid + 2 * pad), asc + desc + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad, pad + asc), txt, font=f, fill=color + (255,), anchor="ls", features=["lnum"])
    else:
        for c, a in zip(txt, adv):
            d.text((x, pad + asc), c, font=f, fill=color + (255,), anchor="ls", features=["lnum"]); x += a + tr
    arr = np.asarray(im).astype(np.float32)[..., [2, 1, 0, 3]]
    return arr, pad + asc, pad, wid


def with_shadow(spr, blur=9, alpha=0.55, dy=3):
    a = spr[..., 3]
    sh = cv2.GaussianBlur(a, (0, 0), blur) * alpha
    sh = np.roll(sh, dy, axis=0)
    return sh


def paste(dst, spr, x0, y0, alpha=1.0, shadow=None, mask=None):
    h, w = spr.shape[:2]; x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb or alpha <= 0.002: return
    sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    if shadow is not None:
        sa = (shadow[sl] / 255.0 * alpha)[..., None]
        dst[ya:yb, xa:xb] *= (1 - sa)
    s = spr[sl]; a = s[..., 3:4] / 255.0 * alpha
    if mask is not None: a = a * mask[sl][..., None]
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + s[..., :3] * a


# ---------------- captions ----------------
CAP = CFG["captions"]
F_SANS = font(SANS, CAP["sans_px"], 450)
F_KEY = font(SCRIPT, CAP["key_px"])
F_BRAND = font(SANS, CAP["sans_px"] * 1.25, 500)
PH = json.load(open("phrases.json"))
PH[0][0]["s"] = max(PH[0][0]["s"], 0.18)


def kk_upper(s):
    return s.replace("ı", "Í").replace("i", "I").upper()


def with_glow(spr, blur=13, alpha=0.42):
    g = np.zeros_like(spr); g[..., :3] = 255
    g[..., 3] = cv2.GaussianBlur(spr[..., 3], (0, 0), blur) * alpha
    return g


def build_phrase(ph, scale=1.0):
    items = []
    for w in ph:
        if w["w"] == "SKAT":
            f, txt, tr, kind = F_BRAND, "SKAT", 0.34, "brand"
        elif w["key"]:
            f, txt, tr, kind = F_KEY, w["w"], 0.0, "key"
        else:
            f, txt, tr, kind = F_SANS, kk_upper(w["w"]), CAP["track"], "base"
        if scale != 1.0:
            f = font(f.path, f.size * scale, 450 if kind == "base" else (500 if kind == "brand" else None))
        spr, base, pad, wid = text_sprite(txt, f, tr)
        items.append(dict(w=w, kind=kind, spr=spr, base=base, pad=pad, wid=wid, sh=with_shadow(spr, 10, 0.6),
                          glow=with_glow(spr) if kind == "key" else None))
    gap = F_SANS.size * scale * 0.55
    total = sum(i["wid"] for i in items) + gap * (len(items) - 1)
    if total > W * 0.88 and scale == 1.0:
        return build_phrase(ph, W * 0.88 / total)
    x = W / 2 - total / 2
    for i in items:
        i["x"] = x - i["pad"]; x += i["wid"] + gap
    return items


PHR = []
for k, ph in enumerate(PH):
    t_in = ph[0]["s"] - 0.07
    nxt = PH[k + 1][0]["s"] - 0.07 if k + 1 < len(PH) else 1e9
    t_out = min(nxt, ph[-1]["e"] + 0.45)
    PHR.append(dict(items=build_phrase(ph), t_in=t_in, t_out=t_out))


def draw_captions(img, t):
    for c in CFG["cards"]:
        if c["t0"] - 0.05 <= t <= c["t1"] + 0.05: return
    y_base = CAP["y"]
    for P in PHR:
        if not (P["t_in"] <= t < P["t_out"]): continue
        u = cl((t - P["t_in"]) / 0.14); e = ease_out(u)
        fo = cl((P["t_out"] - t) / 0.08)
        A = e * fo
        dy = 10 * (1 - e)
        for it in P["items"]:
            w = it["w"]
            v = cl((t - w["s"]) / 0.09)
            a = A * (CAP["dim"] + (1 - CAP["dim"]) * v)
            lift = -3 * ease_out(v) if it["kind"] == "key" else 0
            yy = y_base - it["base"] + dy + lift
            if it["glow"] is not None:
                paste(img, it["glow"], it["x"], yy, a * ease_out(v))
            paste(img, it["spr"], it["x"], yy, a, it["sh"])


# ---------------- cards ----------------
def fit_font(path, txt, wght, max_w, start, track):
    sz = start
    while sz > 40:
        f = font(path, sz, wght)
        if sum(f.getlength(c, features=["lnum"]) for c in txt) + track * sz * (len(txt) - 1) <= max_w: return f
        sz -= 4
    return f


CARDS = []
for c in CFG["cards"]:
    fb = fit_font(SCRIPT, c["big"], None, W * c.get("maxw", 0.80), c.get("px", 300), 0.0)
    big = text_sprite(c["big"], fb, 0.0)
    fs = font(SANS, 30, 500)
    sub = text_sprite(c["sub"], fs, 0.42)
    CARDS.append(dict(c=c, big=big, big_sh=with_shadow(big[0], 16, 0.55, 4), big_glow=with_glow(big[0], 18, 0.45), sub=sub,
                      sub_sh=with_shadow(sub[0], 8, 0.5)))


def draw_cards(img, t):
    for C in CARDS:
        c = C["c"]
        if not (c["t0"] <= t <= c["t1"]): continue
        lt = t - c["t0"]; fo = cl((c["t1"] - t) / 0.25)
        yb = c.get("y", CAP["y"] + 10)
        spr, base, pad, wid = C["big"]
        u = cl(lt / 0.55); e = ease_out(u)
        # big figure: fade + settle from 1.06 scale + rise
        s = 1.06 - 0.06 * e
        h, w = spr.shape[:2]
        sp = cv2.resize(spr, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR) if abs(s - 1) > 1e-3 else spr
        shd = cv2.resize(C["big_sh"], (sp.shape[1], sp.shape[0])) if sp is not spr else C["big_sh"]
        x0 = W / 2 - sp.shape[1] / 2; y0 = yb - base * s + 18 * (1 - e)
        gl = cv2.resize(C["big_glow"], (sp.shape[1], sp.shape[0])) if sp is not spr else C["big_glow"]
        paste(img, gl, x0, y0, e * fo)
        paste(img, sp, x0, y0, e * fo, shd)
        # sheen across the figure
        v = cl((lt - 0.65) / 0.75)
        if 0 < v < 1:
            hh, ww = sp.shape[:2]
            xs = np.arange(ww)[None, :]; ys = np.arange(hh)[:, None]
            cx = -ww * 0.2 + ww * 1.4 * ease_io(v)
            band = np.exp(-(((xs - cx) + (ys - hh / 2) * 0.45) / (ww * 0.06)) ** 2).astype(np.float32)
            glow = sp.copy(); glow[..., :3] = 255
            paste(img, glow, x0, y0, 0.55 * fo, None, band)
        # hairline
        v = cl((lt - 0.30) / 0.55)
        if v > 0:
            half = 130 * ease_io(v); y = int(yb + 34)
            xa, xb = int(W / 2 - half), int(W / 2 + half)
            if xb - xa > 4:
                ramp = np.ones(xb - xa, np.float32); fd = max(1, int((xb - xa) * 0.2))
                ramp[:fd] = np.linspace(0, 1, fd); ramp[-fd:] = np.linspace(1, 0, fd)
                a = (ramp * 0.85 * fo)[None, :, None]
                img[y:y + 2, xa:xb] = img[y:y + 2, xa:xb] * (1 - a) + 225 * a
        # small tracked line
        v = cl((lt - 0.45) / 0.45); ev = ease_out(v)
        sspr, sbase, spad, swid = C["sub"]
        paste(img, sspr, W / 2 - sspr.shape[1] / 2, yb + 84 - sbase + 10 * (1 - ev), ev * fo * 0.85, C["sub_sh"])


# ---------------- phone numbers (on "tómendegi nomerlerge ...") ----------------
PHN = CFG.get("phones")
PHS = []
if PHN:
    fph = font(SANS, PHN.get("px", 60), 350)
    for n in PHN["nums"]:
        spr = text_sprite(n, fph, 0.08)
        PHS.append((spr, with_shadow(spr[0], 10, 0.65)))


def draw_phones(img, t):
    if not PHN or t < PHN["t0"]: return
    lt = t - PHN["t0"]
    # hairline above
    v = cl((lt - 0.0) / 0.5)
    if v > 0:
        half = 70 * ease_io(v); y = int(PHN["y"] - 70)
        xa, xb = int(W / 2 - half), int(W / 2 + half)
        if xb - xa > 2:
            img[y:y + 2, xa:xb] = img[y:y + 2, xa:xb] * 0.15 + 225 * 0.85
    for n, ((spr, base, pad, wid), sh) in enumerate(PHS):
        u = cl((lt - 0.15 - 0.18 * n) / 0.65)
        if u <= 0: continue
        h, w = spr.shape[:2]; edge = 90
        pos = -edge + (w + 2 * edge) * ease_io(u)
        mask = np.clip((pos - np.arange(w, dtype=np.float32)) / edge, 0, 1)[None, :].repeat(h, 0)
        y = PHN["y"] + n * PHN.get("gap", 86) - base
        paste(img, spr, W / 2 - w / 2, y, 1.0, sh * mask, mask)


# ---------------- end card ----------------
EC = CFG.get("endcard")

# ---------------- main loop ----------------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "up.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
last_clean = last_out = None
k0 = int(round(ONLY_FROM * FPS))
for k in range(SRC_N):
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = k / FPS
    if k < k0 - 1: continue
    TEST = os.environ.get("TEST")
    if TEST and not any(abs(t - float(x)) < 0.5 / FPS for x in TEST.split(",")):
        if t > max(float(x) for x in TEST.split(",")): break
        continue
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    z, ax, ay, blur, lift = camera(t)
    img = warp(fr, z, ax, ay)
    if blur > 0.3:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    x = grade(img)
    if lift > 0: x = x * (1 + lift) + 255 * lift * 0.15
    if t < 0.30: x *= ease_out(cl(t / 0.30))
    last_clean = np.clip(x, 0, 255).astype(np.uint8)
    draw_cards(x, t)
    draw_captions(x, t)
    draw_phones(x, t)
    x = grain(x)
    out = np.clip(x, 0, 255).astype(np.uint8)
    last_out = out
    if TEST: cv2.imwrite(f"test_{t:05.2f}.png", out[::2, ::2]); continue
    if k >= k0: enc.stdin.write(out.tobytes())
    if k % 150 == 0: print(f"{t:6.2f}s", flush=True)
dec.stdout.close(); dec.wait()
events = []
for ev in CFG["sfx"]: events.append(dict(sfx=ev[0], t=ev[1], vol=ev[2]))
if EC:
    card = LuxCard(W, H, FPS, EC["dur"], EC, SERIF, SANS, caption_top=1.0)
    card.build(last_clean)
    T0 = SRC_N / FPS
    for j in range(N_END):
        fr = card.frame(j, last_out)
        if j >= N_END - 12:
            fr = (fr.astype(np.float32) * ((N_END - j) / 12)).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    for name, dt, vol in LUX_EVENTS:
        if name == "chime" and not EC.get("phone"): continue
        if name == "chime": vol = vol * 0.6
        events.append(dict(sfx=name, t=T0 + dt, vol=vol * EC.get("sfx_gain", 1.0)))
enc.stdin.close(); enc.wait()
dur = SRC_N / FPS + N_END / FPS
json.dump(dict(duration=dur, voice_end=SRC_N / FPS, events=events), open("events.json", "w"), indent=1)
print("done", dur)
