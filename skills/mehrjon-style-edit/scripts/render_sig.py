#!/usr/bin/env python3
"""Signal55-style renderer v2 (word-by-word mixed-size glow phrases, xerox/tv inserts, cool grade).
Based on render_doc.py; plan keys added: "rich", segment fx "xerox"/"tv", grade "tint".


plan.json -> video (no audio), 1080x1920 @30.
Layers per frame: source (zoom/pan/punch) -> grade -> fx (bw, halftone) ->
giant text behind the person (u2net mask) -> transitions (flash, glitch, kick) ->
glow phrases (typewriter, blue glow) / phrase subtitles -> grain.
End card: brand-blue field, Mehrjon logo, name.
"""
import json, os, sys, subprocess, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONTS = os.environ.get("FONTS", "fonts")
MODEL = os.environ.get("SEG_MODEL", "models/u2net_human_seg.onnx")
BLUE = (40, 110, 255)          # glow colour (RGB), Mehrjon blue, brighter for glow


def clamp01(x): return min(max(x, 0.0), 1.0)
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp01(x); return x * x * (3 - 2 * x)
def ease_back(x, s=1.6): x = clamp01(x) - 1; return x * x * ((s + 1) * x + s) + 1


_fc = {}
def font(name, size, wght=None):
    k = (name, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, name), size)
        if wght is not None:
            f.set_variation_by_axes([wght])
        _fc[k] = f
    return _fc[k]


# ---------------- sprites ----------------
def rgba_from_alpha(A, rgb):
    out = np.zeros(A.shape + (4,), np.float32)
    out[..., :3] = rgb
    out[..., 3] = A
    return out


def text_alpha(runs, pad=40, gap=0.28):
    """runs: list of (text, PIL font). One baseline. Returns float alpha [0,1] (H,W)."""
    asc = max(f.getmetrics()[0] for _, f in runs)
    desc = max(f.getmetrics()[1] for _, f in runs)
    widths = [f.getlength(t) for t, f in runs]
    spaces = [f.getlength(" ") * 0.9 for _, f in runs]
    total = sum(widths) + sum(spaces[:-1])
    w, h = int(total + 2 * pad), int(asc + desc + 2 * pad)
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    x = pad
    for (t, f), wd, sp in zip(runs, widths, spaces):
        a = f.getmetrics()[0]
        d.text((x, pad + asc - a), t, font=f, fill=255)
        x += wd + sp
    return np.asarray(img, np.float32) / 255.0


def stack_lines(alphas, align="center", lead=0.0):
    wmax = max(a.shape[1] for a in alphas)
    hs = [a.shape[0] for a in alphas]
    out = np.zeros((sum(hs) - int(lead) * (len(alphas) - 1), wmax), np.float32)
    y = 0
    for a in alphas:
        x = (wmax - a.shape[1]) // 2
        sub = out[y:y + a.shape[0], x:x + a.shape[1]]
        np.maximum(sub, a[:sub.shape[0]], out=sub)
        y += a.shape[0] - int(lead)
    return out


def sub_sprite(A):
    """white text + soft dark shadow -> RGBA float (0..255 rgb, 0..1 a)."""
    sh = cv2.GaussianBlur(A, (0, 0), 6)
    sh = np.roll(sh, 4, axis=0) * 0.85
    a = np.clip(A + sh * (1 - A), 0, 1)
    rgb = np.zeros(A.shape + (3,), np.float32)
    rgb[:] = 255.0
    rgb *= (A / np.maximum(a, 1e-6))[..., None]
    out = np.concatenate([rgb, a[..., None]], axis=2)
    return out


_ifc = {}
def ifont(size, wght=600):
    """Inter (SF-like) at display optical size"""
    k = (size, wght)
    if k not in _ifc:
        f = ImageFont.truetype(os.path.join(FONTS, "Inter-VF.ttf"), size)
        f.set_variation_by_axes([32, wght])
        _ifc[k] = f
    return _ifc[k]


APPLE_GRAD = [(255, 255, 255), (250, 246, 238), (226, 209, 176), (201, 178, 136)]   # white -> champagne


def apple_sprite(A, grad=True, sh=0.45):
    """clean letters: optional champagne gradient, soft drop shadow, no glow"""
    S = np.roll(cv2.GaussianBlur(A, (0, 0), 10), 6, axis=0) * sh
    a = np.clip(A + S * (1 - A), 0, 1)
    fill = grad_fill(A, APPLE_GRAD) if grad else np.full(A.shape + (3,), 255.0, np.float32)
    rgb = fill * (A / np.maximum(a, 1e-6))[..., None]
    return np.concatenate([rgb, a[..., None]], axis=2)


def kup(t):
    """Karakalpak upper case: ı -> Í, i -> I"""
    return t.replace("ı", "Í").upper()


def tracked_alpha(text, f, track=0.18, pad=30):
    """caps text with letter spacing (em fraction) -> alpha, advance width"""
    asc, desc = f.getmetrics(); sp = f.size * track
    w = int(sum(f.getlength(c) + sp for c in text) - sp + 2 * pad) + 2
    img = Image.new("L", (max(w, 2), asc + desc + 2 * pad), 0); d = ImageDraw.Draw(img); x = pad
    for c in text:
        d.text((x, pad), c, font=f, fill=255); x += f.getlength(c) + sp
    return np.asarray(img, np.float32) / 255.0


def soft_sprite(A, m=None, sh=0.55):
    """white text, soft dark shadow; m = per-pixel brightness multiplier (karaoke dim)"""
    S = cv2.GaussianBlur(A, (0, 0), 7) * sh
    S = np.roll(S, 3, axis=0)
    a_t = A * (m if m is not None else 1.0)
    a = np.clip(a_t + S * (1 - A), 0, 1)
    rgb = np.zeros(A.shape + (3,), np.float32)
    rgb[:] = 255.0
    rgb *= (a_t / np.maximum(a, 1e-6))[..., None]
    return np.concatenate([rgb, a[..., None]], axis=2)


STYLES = {
    # name: (gradient stops top->bottom for letters, glow colour, glow strength, dark edge)
    "blue":   (None, BLUE, 1.0, 0.0),
    "gold":   ([(255, 246, 205), (247, 214, 120), (214, 158, 46), (255, 226, 140), (166, 110, 24)], (255, 168, 40), 0.75, 0.55),
    "chrome": ([(255, 255, 255), (214, 232, 255), (120, 170, 255), (235, 245, 255), (70, 120, 230)], (40, 110, 255), 0.9, 0.45),
    "whitegold": (None, (255, 180, 60), 0.9, 0.0),
}
GLOW_STYLE = "blue"


def grad_fill(A, stops):
    """per-row gradient over the letters' vertical extent"""
    rows = np.where(A.max(axis=1) > 0.1)[0]
    if len(rows) == 0:
        return np.ones(A.shape + (3,), np.float32) * 255
    y0, y1 = rows[0], rows[-1] + 1
    t = np.clip((np.arange(A.shape[0]) - y0) / max(y1 - y0, 1), 0, 1)
    st = np.array(stops, np.float32); pos = np.linspace(0, 1, len(stops))
    col = np.stack([np.interp(t, pos, st[:, c]) for c in range(3)], axis=1)
    return np.repeat(col[:, None, :], A.shape[1], axis=1)


def rich_sprite(A, style, k=1.0):
    stops, gcol, gk, edge = STYLES[style]
    if stops is None:
        core = (255, 255, 255)
        return glow_sprite_base(A, core=core, glow=gcol, k=k * gk)
    G = np.clip(cv2.GaussianBlur(A, (0, 0), 6) * 0.9 * k * gk + cv2.GaussianBlur(A, (0, 0), 22) * 0.9 * k * gk
                + cv2.GaussianBlur(A, (0, 0), 50) * 0.4 * k * gk, 0, 1)
    E = np.clip(cv2.dilate(A, np.ones((5, 5), np.uint8)) - A, 0, 1) * edge     # thin dark rim for depth
    fill = grad_fill(A, stops)
    # subtle top highlight line (metal bevel)
    hl = np.clip(A - np.roll(A, 3, axis=0), 0, 1)[..., None] * 60
    a = np.clip(A + E * (1 - A) + G * (1 - A) * (1 - E), 0, 1)
    rgb = fill * A[..., None] + hl + np.array([25, 18, 8], np.float32) * (E * (1 - A))[..., None] \
        + np.array(gcol, np.float32) * (G * (1 - A) * (1 - E))[..., None]
    rgb = np.clip(rgb / np.maximum(a, 1e-6)[..., None], 0, 255)
    return np.concatenate([rgb, a[..., None]], axis=2)


def glow_sprite(A, core=(255, 255, 255), glow=BLUE, k=1.0):
    if GLOW_STYLE != "blue" and core == (255, 255, 255) and glow == BLUE:
        return rich_sprite(A, GLOW_STYLE, k)
    return glow_sprite_base(A, core, glow, k)


def glow_sprite_base(A, core=(255, 255, 255), glow=BLUE, k=1.0):
    g1 = cv2.GaussianBlur(A, (0, 0), 5) * 1.0 * k
    g2 = cv2.GaussianBlur(A, (0, 0), 20) * 1.1 * k
    g3 = cv2.GaussianBlur(A, (0, 0), 55) * 0.55 * k
    G = np.clip(g1 + g2 + g3, 0, 1)
    a = np.clip(A + G * (1 - A), 0, 1)
    rgb = (np.array(core, np.float32) * A[..., None] + np.array(glow, np.float32) * (G * (1 - A))[..., None])
    rgb = rgb / np.maximum(a, 1e-6)[..., None]
    # dot screen inside the glow halo (halftone feel)
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
    dots = (((xx % 7) - 3) ** 2 + ((yy % 7) - 3) ** 2 < 5).astype(np.float32)
    halo = G * (1 - A)
    a = np.clip(a - halo * 0.35 * (1 - dots), 0, 1)
    return np.concatenate([rgb, a[..., None]], axis=2)


def pad_sprite(S, m=60):
    return np.pad(S, ((m, m), (m, m), (0, 0)))


def paste(frame, spr, cx, cy, scale=1.0, alpha=1.0, add=False):
    if alpha <= 0.003:
        return
    s = spr
    if abs(scale - 1) > 0.003:
        s = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    sh, sw = s.shape[:2]
    x0, y0 = int(round(cx - sw / 2)), int(round(cy - sh / 2))
    fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x0 + sw, W), min(y0 + sh, H)
    if fx0 >= fx1 or fy0 >= fy1:
        return
    sub = s[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = np.clip(sub[..., 3:4], 0, 1) * alpha
    rgb = sub[..., :3][..., ::-1]           # RGB -> BGR
    roi = frame[fy0:fy1, fx0:fx1]
    roi[:] = roi * (1 - a) + rgb * a


# ---------------- decoding / imaging ----------------
def decode(src, t_in, n, sharpen=False):
    vf = f"scale={W}:{H}:flags=lanczos,fps={FPS}"
    if sharpen:
        vf += ",unsharp=5:5:0.7:5:5:0.0"
    cmd = ["ffmpeg", "-v", "quiet", "-ss", f"{t_in:.3f}", "-i", src, "-t", f"{n / FPS + 0.3:.3f}",
           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 4)
    last = None
    for i in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            buf = last
        last = buf
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.kill(); p.wait()


def zoom_frame(img, z, cx=0.5, cy=0.5, shift=(0, 0), rot=0.0):
    M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, z)
    M[0, 2] += shift[0]; M[1, 2] += shift[1]
    if rot == 0:
        M[0, 2] = min(0.0, max(W - W * z, M[0, 2])); M[1, 2] = min(0.0, max(H - H * z, M[1, 2]))
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.42 * (np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414) ** 2.2)[..., None]
CELL = 9
DIST = np.sqrt(((xx % CELL) - CELL / 2 + 0.5) ** 2 + ((yy % CELL) - CELL / 2 + 0.5) ** 2)
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]


def grade(f, g):
    f = (f - 128) * g.get("contrast", 1.06) + 128 + g.get("lift", 0)
    gr = f.mean(axis=2, keepdims=True)
    f = gr + (f - gr) * g.get("saturation", 1.05)
    tn = g.get("tint", 0)
    if tn:
        sh = np.clip(1 - gr / 150.0, 0, 1)
        f = f + sh * np.array([10, 3, -6], np.float32) * tn      # BGR: cool shadows
    return f


def xerox(f):
    g = f @ np.array([0.114, 0.587, 0.299], np.float32)
    g = np.clip((g - 70) * 1.9 + 120, 0, 255)
    f = np.repeat(g[..., None], 3, axis=2)
    return halftone(f, 0.75) * 0.80 - 10


SCAN = ((np.arange(H) % 4) < 1).astype(np.float32)[:, None, None]
def tv(f, sc=0.80):
    g = to_bw(f, 1.25)
    small = cv2.resize(g, (int(W * sc), int(H * sc)), interpolation=cv2.INTER_AREA)
    bg = np.full((H, W, 3), 26, np.float32)
    bg = halftone(bg + 30, 0.6) * 0.6
    y0, x0 = (H - small.shape[0]) // 2, (W - small.shape[1]) // 2
    small[..., 2] = np.roll(small[..., 2], 3, axis=1); small[..., 0] = np.roll(small[..., 0], -3, axis=1)
    bg[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
    return bg * (1 - 0.28 * SCAN)


def halftone(f, amt=0.5):
    lum = f @ np.array([0.114, 0.587, 0.299], np.float32) / 255.0
    small = cv2.resize(lum, (W // CELL + 1, H // CELL + 1), interpolation=cv2.INTER_AREA)
    big = cv2.resize(small, (W // CELL + 1, H // CELL + 1))
    cellv = np.repeat(np.repeat(big, CELL, 0), CELL, 1)[:H, :W]
    r = (CELL * 0.62) * np.sqrt(np.clip(1 - cellv, 0, 1))
    dot = np.clip(r - DIST + 0.5, 0, 1)        # 1 inside dark dot
    return f * (1 - amt * dot[..., None] * 0.85) + amt * 18 * (1 - dot[..., None])


def to_bw(f, c=1.2):
    g = f @ np.array([0.114, 0.587, 0.299], np.float32)
    g = (g - 128) * c + 120
    return np.repeat(g[..., None], 3, axis=2)


def glitch(f, k, strength=1.0):
    r = random.Random(k * 7919)
    out = f.copy()
    y = 0
    while y < H:
        h = r.randint(20, 140)
        if r.random() < 0.55:
            dx = int(r.randint(-90, 90) * strength)
            out[y:y + h] = np.roll(f[y:y + h], dx, axis=1)
        y += h
    sh = int(16 * strength)
    out[..., 2] = np.roll(out[..., 2], sh, axis=1)
    out[..., 0] = np.roll(out[..., 0], -sh, axis=1)
    if strength > 0.6:   # blocky pixelation band
        y0 = r.randint(0, H - 300); hh = r.randint(120, 300)
        band = out[y0:y0 + hh]
        out[y0:y0 + hh] = cv2.resize(cv2.resize(band, (W // 24, max(hh // 24, 1)), interpolation=cv2.INTER_AREA),
                                    (W, hh), interpolation=cv2.INTER_NEAREST)
    return out


# ---------------- segmentation ----------------
_sess = None
def person_mask(img):
    global _sess
    if _sess is None:
        import onnxruntime as ort
        _sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    x = cv2.resize(img, (320, 320))[..., ::-1].astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    o = _sess.run(None, {_sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
    o = (o - o.min()) / (o.max() - o.min() + 1e-6)
    m = cv2.resize(o, (W, H))
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]


# ---------------- main ----------------
def main(plan_path, out_path):
    P = json.load(open(plan_path))
    global GLOW_STYLE
    GLOW_STYLE = P.get("glow_style", "blue")
    g = P.get("grade", {})
    SUBY = P.get("sub_y", 1190)

    # --- subtitle sprites
    f_small = font("Oswald-VF.ttf", 66, 600)
    f_big = font("Anton-Regular.ttf", 92)
    subs = P["subs"]
    LUX = P.get("theme") == "lux"
    APPLE = P.get("theme") == "apple"
    if APPLE:
        for s in subs:
            runs = [(w["w"], ifont(P.get("sub_size", 54), 760 if w.get("big") else 560)) for w in s["words"]]
            A = text_alpha(runs, pad=30)
            if A.shape[1] > W * 0.9:
                half = max(1, len(runs) // 2)
                A = stack_lines([text_alpha(runs[:half], pad=30), text_alpha(runs[half:], pad=30)], lead=40)
            s["_spr"] = apple_sprite(np.pad(A, 30), grad=False, sh=0.6)
        for gl in P.get("glow", []):
            sp = []
            for L in gl["lines"]:
                if L.get("font") == "anton":
                    f = ifont(int(L["size"] * 0.92), 800)
                    while f.getlength(L["text"]) > W * 0.88 and f.size > 40:
                        f = ifont(f.size - 4, 800)
                    A = np.pad(text_alpha([(L["text"], f)], pad=20), 50); sp.append(apple_sprite(A, True))
                else:
                    f = ifont(int(L["size"] * 0.95), 500)
                    A = np.pad(text_alpha([(L["text"], f)], pad=20), 50); sp.append(apple_sprite(A, False, 0.55))
            # stack positions
            hs = [x.shape[0] - 100 for x in sp]; tot = sum(hs) + 6 * (len(hs) - 1)
            y = gl.get("y", 0.56) * H - tot / 2; ys = []
            for h in hs:
                ys.append(y + h / 2); y += h + 6
            gl["_lines"] = list(zip(sp, ys))
    if LUX:
        f_caps = font("Montserrat-VF.ttf", P.get("sub_size", 46), 600)
        f_ser = font("PlayfairDisplay-Italic-VF.ttf", int(P.get("sub_size", 46) * 1.75), 500)
        for s in subs:
            parts = []; base_asc = max(f_caps.getmetrics()[0], f_ser.getmetrics()[0])
            for w in s["words"]:
                if w.get("big"):
                    A0 = text_alpha([(w["w"], f_ser)], pad=30); fa = f_ser
                else:
                    A0 = tracked_alpha(kup(w["w"]), f_caps); fa = f_caps
                parts.append((A0, fa.getmetrics()[0], w.get("t", s["t0"])))
            gap = int(f_caps.size * 0.55)
            Wd = sum(a.shape[1] - 60 for a, _, _ in parts) + gap * (len(parts) - 1) + 60
            Hd = max(a.shape[0] - a_asc for a, a_asc, _ in parts) + base_asc + 4
            A = np.zeros((Hd, Wd), np.float32); x = 0; spans = []
            for a, a_asc, t in parts:
                y = base_asc - a_asc
                sub = A[y:y + a.shape[0], x:x + a.shape[1]]
                np.maximum(sub, a[:sub.shape[0], :sub.shape[1]], out=sub)
                spans.append((x + 30, x + a.shape[1] - 30, t)); x += a.shape[1] - 60 + gap
            s["_A"] = A; s["_spans"] = spans; s["_cache"] = {}
    for s in ([] if (LUX or APPLE) else subs):
        runs = [(w["w"], f_big if w.get("big") else f_small) for w in s["words"]]
        A = text_alpha(runs, pad=30)
        if A.shape[1] > W * 0.9:                      # wrap into two lines
            half = max(1, len(runs) // 2)
            A = stack_lines([text_alpha(runs[:half], pad=30), text_alpha(runs[half:], pad=30)], lead=40)
        s["_spr"] = sub_sprite(A)

    # --- glow phrase sprites (typewriter prefixes built lazily)
    glows = P.get("glow", [])
    def glow_lines(gl, nchars):
        alphas = []
        left = nchars
        for L in gl["lines"]:
            txt = L["text"][:max(0, left)]
            left -= len(L["text"])
            if L.get("font") == "anton":
                f = font("Anton-Regular.ttf", L["size"])
            else:
                f = font("Montserrat-VF.ttf", L["size"], L.get("wght", 700))
            alphas.append(text_alpha([(txt if txt else " ", f)], pad=30))
        return stack_lines(alphas, lead=gl.get("lead", 40))
    gcache = {}
    def glow_spr(i, nchars):
        k = (i, nchars)
        if k not in gcache:
            gcache[k] = glow_sprite(np.pad(glow_lines(glows[i], nchars), 70))
        return gcache[k]

    # --- rich phrases: words appear as spoken, small white italic + big blue bold
    rich = P.get("rich", [])
    for R in rich:
        fs = R.get("scale", 1.0)
        while True:
            lines = []
            for L in R["lines"]:
                ws = []
                for w in L:
                    if LUX and w["k"] == "b":
                        f = font("PlayfairDisplay-Italic-VF.ttf", int(R.get("bs", 150) * fs * 1.05), 400)
                    elif LUX:
                        f = font("Montserrat-VF.ttf", int(R.get("ss", 56) * fs * 0.82), 600)
                    elif w["k"] == "b":
                        f = font("PlusJakartaSans-VF.ttf", int(R.get("bs", 150) * fs), 800)
                    else:
                        f = font("PlusJakartaSans-Italic-VF.ttf", int(R.get("ss", 56) * fs), 600)
                    asc, desc = f.getmetrics()
                    txt = kup(w["w"]) if (LUX and w["k"] != "b") else w["w"]
                    if LUX and w["k"] != "b":
                        wd = tracked_alpha(txt, f, pad=20).shape[1] - 40
                    else:
                        wd = f.getlength(txt)
                    ws.append(dict(w=w, txt=txt, f=f, asc=asc, desc=desc, wd=wd, sp=f.getlength(" ") * (1.3 if LUX else 0.85)))
                lines.append(ws)
            widest = max(sum(x["wd"] for x in ws) + sum(x["sp"] for x in ws[:-1]) for ws in lines)
            if widest <= W * 0.90 or fs < 0.4:
                break
            fs *= 0.94
        lead = R.get("lead", -0.02)
        base = []; y = 0
        for i, ws in enumerate(lines):
            a = max(x["asc"] for x in ws); d = max(x["desc"] for x in ws)
            y += a if i == 0 else a * (1 - lead) + prev_d
            base.append(y); prev_d = d
        top = -max(x["asc"] for x in lines[0]); bot = base[-1] + max(x["desc"] for x in lines[-1])
        off = R.get("y", 0.56) * H - (top + bot) / 2
        R["_words"] = []
        for ws, b in zip(lines, base):
            tw = sum(x["wd"] for x in ws) + sum(x["sp"] for x in ws[:-1])
            x = W / 2 - tw / 2
            for it in ws:
                if LUX and it["w"]["k"] != "b":
                    A = np.pad(tracked_alpha(it["txt"], it["f"], pad=20), 70)
                else:
                    A = np.pad(text_alpha([(it["txt"], it["f"])], pad=20), 70)
                if LUX:
                    spr = soft_sprite(A, None, 0.6)
                elif it["w"]["k"] == "b":
                    spr = glow_sprite(A, core=(110, 170, 255), glow=BLUE, k=1.0)
                elif not LUX:
                    spr = glow_sprite(A, core=(255, 255, 255), glow=(170, 200, 255), k=0.42)
                sh, sw = spr.shape[:2]
                cx = x - 90 + sw / 2
                cy = off + b - (90 + it["asc"]) + sh / 2
                R["_words"].append(dict(t=it["w"]["t"], spr=spr, cx=cx, cy=cy))
                x += it["wd"] + it["sp"]
        R["t0"] = min(w["t"] for w in R["_words"])

    # --- behind text
    behind = P.get("behind", [])
    for b in behind:
        size = b.get("size", 360)
        if APPLE:
            f = ifont(size, 850)
            while f.getlength(b["text"]) > W * b.get("maxw", 0.94) and f.size > 80:
                f = ifont(f.size - 6, 850)
            b["_spr"] = apple_sprite(np.pad(text_alpha([(b["text"], f)], pad=20), 60), True, 0.35)
            continue
        fn = "PlayfairDisplay-Italic-VF.ttf" if P.get("theme") == "lux" else "Anton-Regular.ttf"
        f = font(fn, size, 500) if "Playfair" in fn else font(fn, size)
        while f.getlength(b["text"]) > W * b.get("maxw", 0.94) and size > 80:
            size -= 6; f = font(fn, size, 500) if "Playfair" in fn else font(fn, size)
        A = np.pad(text_alpha([(b["text"], f)], pad=20), 60)
        b["_spr"] = soft_sprite(A, None, 0.5) if P.get("theme") == "lux" else glow_sprite(A, k=0.55)

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    segs = P["segments"]
    K = 0
    prev_tail = None
    for si, seg in enumerate(segs):
        n = seg["n"]
        z0, z1 = seg.get("zoom", [1.0, 1.06])
        cx, cy = seg.get("cx", 0.5), seg.get("cy", 0.4)
        pan = seg.get("pan", [0, 0])
        fx = seg.get("fx", [])
        tin = seg.get("trans", "kick" if si else "hook")
        nxt = segs[si + 1].get("trans", "kick") if si + 1 < len(segs) else None
        for k, fr in enumerate(decode(seg["src"], seg["in"], n, sharpen=seg.get("sharpen", False))):
            t = (K + k) / FPS
            rel = k / max(n - 1, 1)
            z = z0 + (z1 - z0) * ease_io(rel)
            ccx, ccy = cx, cy
            for p in seg.get("punch", []):
                if k / FPS >= p["t"]:
                    z = p["z"] + (k / FPS - p["t"]) * 0.02; ccy = p.get("cy", cy)
            if tin == "hook" and k < 12 and not APPLE:
                z *= 1 + 0.30 * (1 - ease_out(k / 12))
            elif tin == "hook" and APPLE and k < 24:
                z *= 1 + 0.05 * (1 - ease_out(k / 24))
            elif tin in ("kick", "flash") and k < 6:
                z *= 1 + 0.07 * (1 - ease_out(k / 6))
            dx = pan[0] + (pan[1] - pan[0]) * ease_io(rel)
            img = zoom_frame(fr, z, ccx, ccy, shift=(dx, 0))
            f = grade(img.astype(np.float32), g)
            if "bw" in fx:
                f = to_bw(f)
            if "halftone" in fx:
                f = halftone(f, seg.get("ht", 0.55))
            if "xerox" in fx:
                f = xerox(f)
            f = f * (1 - (1 - VIG) * P.get("vignette", 1.0))
            if "tv" in fx:
                f = tv(f)
            if k == n - 1:
                prev_tail_next = f.copy()
            # giant text behind the person
            for b in behind:
                if b["t0"] <= t < b["t1"] + 0.25:
                    m = person_mask(img)
                    a_in = ease_out((t - b["t0"]) / 0.12)
                    sc = 1.12 - 0.12 * ease_back((t - b["t0"]) / 0.35, 1.2) + 0.02 * (t - b["t0"])
                    fade = 1 - ease_io((t - b["t1"]) / 0.25) if t > b["t1"] else 1
                    bg = f.copy()
                    paste(bg, b["_spr"], W / 2, b.get("y", 0.30) * H, sc, a_in * fade)
                    f = bg * (1 - m) + f * m
            # transitions
            if tin == "dissolve" and k < 9 and prev_tail is not None:
                a = ease_io((k + 1) / 10)
                f = f * a + prev_tail * (1 - a)
            if tin == "flash" and k < 8:
                a = [1, .85, .62, .42, .26, .14, .06, 0][k]
                f = f + (255 - f) * a
            if tin == "glitch" and k < 4:
                f = glitch(f, K + k, 1.0 - k * 0.22)
            if nxt == "glitch" and k >= n - 3:
                f = glitch(f, K + k, 0.5 + (k - (n - 3)) * 0.25)
            if nxt == "flash" and k >= n - 2:
                f = f + (255 - f) * (0.35 if k == n - 2 else 0.7)
            # overlays: rich phrase > glow phrase > subtitles
            active_rich = None
            for R in rich:
                if R["t0"] - 0.02 <= t < R["t1"] + 0.25:
                    active_rich = R
            if active_rich is not None:
                R = active_rich
                fade = 1 - ease_io((t - R["t1"]) / 0.25) if t > R["t1"] else 1
                drift = 1.0 + 0.012 * (t - R["t0"])
                for wd in R["_words"]:
                    dt = t - wd["t"]
                    if dt < 0:
                        continue
                    if LUX:
                        a = ease_out(dt / 0.28) * fade
                        sc = drift
                        rise = 14 * (1 - ease_out(dt / 0.35))
                    else:
                        a = ease_out(dt / 0.10) * fade
                        if dt < 0.10:
                            a *= 0.6 + 0.4 * ((K + k) % 2)
                        sc = (1.0 + 0.16 * (1 - ease_back(dt / 0.22, 1.4))) * drift
                        rise = 0
                    cx = W / 2 + (wd["cx"] - W / 2) * drift
                    cy = R.get("y", 0.56) * H + (wd["cy"] - R.get("y", 0.56) * H) * drift + rise
                    paste(f, wd["spr"], cx, cy, sc, a)
            active_glow = None
            for i, gl in enumerate(glows):
                if gl["t0"] <= t < gl["t1"] + 0.25:
                    active_glow = i
            if active_rich is not None:
                pass
            elif active_glow is not None and APPLE:
                gl = glows[active_glow]
                fade = 1 - ease_io((t - gl["t1"]) / 0.3) if t > gl["t1"] else 1
                dim = ease_out((t - gl["t0"]) / 0.3) * fade
                if dim > 0.01 and not seg.get("talk"):
                    bl = cv2.GaussianBlur(f, (0, 0), 9)
                    f = f * (1 - 0.75 * dim) + bl * (0.75 * dim)
                f = f * (1 - (0.12 if seg.get("talk") else 0.30) * dim)
                for li, (spr, cy) in enumerate(gl["_lines"]):
                    dt = t - gl["t0"] - 0.12 * li
                    if dt <= 0:
                        continue
                    a = ease_out(dt / 0.45) * fade
                    rise = 26 * (1 - ease_out(dt / 0.55))
                    sc = 1.0 + 0.04 * (1 - ease_out(dt / 0.6)) + 0.008 * (t - gl["t0"])
                    sp = spr if dt > 0.25 else cv2.GaussianBlur(spr, (0, 0), max(0.1, 6 * (1 - dt / 0.25)))
                    paste(f, sp, W / 2, cy + rise, sc, a)
            elif active_glow is not None:
                gl = glows[active_glow]
                total = sum(len(L["text"]) for L in gl["lines"])
                dur_type = min(0.45, 0.035 * total)
                nch = total if t - gl["t0"] >= dur_type else int(total * (t - gl["t0"]) / dur_type) + 1
                spr = glow_spr(active_glow, nch)
                fade = 1 - ease_io((t - gl["t1"]) / 0.25) if t > gl["t1"] else 1
                flick = 1.0 if t - gl["t0"] > 0.12 else (0.55 + 0.45 * ((K + k) % 2))
                paste(f, spr, W / 2, gl.get("y", 0.56) * H, 1.0 + 0.015 * (t - gl["t0"]), fade * flick)
            else:
                hide = any(b["t0"] - 0.05 <= t < b["t1"] + 0.2 and b.get("hide_subs") for b in behind)
                for s in ([] if hide or not LUX else subs):
                    if s["t0"] <= t < s["t1"]:
                        nsp = sum(1 for _, _, tt in s["_spans"] if tt <= t + 0.02)
                        if nsp not in s["_cache"]:
                            m = np.full(s["_A"].shape[1], P.get("dim", 0.40), np.float32)
                            for (x0, x1, _), i in zip(s["_spans"], range(nsp)):
                                m[max(x0 - 20, 0):x1 + 20] = 1.0
                            s["_cache"][nsp] = soft_sprite(np.pad(s["_A"], 30), np.pad(m, 30, constant_values=P.get("dim", 0.40))[None, :])
                        a = ease_out((t - s["t0"]) / 0.12)
                        paste(f, s["_cache"][nsp], W / 2, s.get("y", SUBY), 1.0, a)
                        break
                for s in ([] if hide or LUX else subs):
                    if s["t0"] <= t < s["t1"]:
                        if APPLE:
                            a = ease_out((t - s["t0"]) / 0.18)
                            paste(f, s["_spr"], W / 2, s.get("y", SUBY) + 10 * (1 - ease_out((t - s["t0"]) / 0.25)), 1.0, a)
                        else:
                            a = ease_out((t - s["t0"]) / 0.07)
                            sc = 1.0 + 0.06 * (1 - ease_back((t - s["t0"]) / 0.16, 1.3))
                            paste(f, s["_spr"], W / 2, s.get("y", SUBY), sc, a)
                        break
            fo = P.get("fade_out", 0)
            if fo and si == len(segs) - 1 and k >= n - fo:
                f = f * (1 - ease_io((k - (n - fo) + 1) / fo))
            # grain
            gn = cv2.resize(GRAIN[(K + k) % 6], (W, H), interpolation=cv2.INTER_LINEAR)
            f = f + gn[..., None] * P.get("grain", 5.0)
            enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        prev_tail = prev_tail_next if n > 0 else prev_tail
        K += n
        print(f"seg {si} {os.path.basename(seg['src'])} {seg['in']:.2f} n={n} -> {K / FPS:.2f}", flush=True)

    ec = P.get("endcard")
    if ec:
        endcard(enc, ec, P)
        K += int(round(ec["duration"] * FPS))
    enc.stdin.close(); enc.wait()
    print("done", K / FPS)


def endcard(enc, ec, P):
    n = int(round(ec["duration"] * FPS))
    # brand field
    d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    c0 = np.array([214, 92, 22], np.float32)    # BGR bright centre (22,92,214)
    c1 = np.array([70, 18, 6], np.float32)      # BGR edge (6,18,70)
    base = c0 * np.clip(1 - d * 1.9, 0, 1)[..., None] + c1 * np.clip(d * 1.9, 0, 1)[..., None]
    # logo circle
    has_logo = bool(ec.get("logo"))
    logo = Image.open(ec["logo"]).convert("RGB") if has_logo else Image.new("RGB", (8, 8))
    L = np.asarray(logo, np.float32)
    s = L.shape[0]
    ly, lx = np.mgrid[0:s, 0:s]
    circ = np.clip((s * 0.485 - np.sqrt((lx - s / 2) ** 2 + (ly - s / 2) ** 2)) / 2.0, 0, 1)
    size = ec.get("logo_size", 600)
    Lr = cv2.resize(L, (size, size), interpolation=cv2.INTER_AREA)
    Cr = cv2.resize(circ.astype(np.float32), (size, size), interpolation=cv2.INTER_AREA)
    logo_spr = np.concatenate([Lr, Cr[..., None]], axis=2)
    halo = cv2.GaussianBlur(np.pad(Cr, 120), (0, 0), 40)
    halo_spr = rgba_from_alpha(np.clip(halo * 0.9, 0, 1), (120, 170, 255))
    lines = []
    for Ln in ec["lines"]:
        if Ln.get("font") == "anton":
            A = np.pad(text_alpha([(Ln["text"], font("Anton-Regular.ttf", Ln["size"]))], pad=20), 60)
            spr = glow_sprite(A, k=0.5)
        else:
            A = np.pad(text_alpha([(Ln["text"], font("Montserrat-VF.ttf", Ln["size"], Ln.get("wght", 600)))], pad=20), 40)
            spr = sub_sprite(A)
        lines.append((spr, Ln))
    for k in range(n):
        t = k / FPS
        f = base.copy()
        # moving light streak
        sx = -400 + 1900 * ease_io(t / ec["duration"])
        streak = np.exp(-((xx - sx - (yy - H / 2) * 0.35) / 140) ** 2)[..., None]
        f = f + streak * np.array([255, 180, 90], np.float32) * 0.18
        f = halftone(f, 0.25)
        a = ease_back(t / 0.45, 1.5)
        if has_logo:
            paste(f, halo_spr, W / 2, ec.get("logo_y", 760), 0.6 + 0.4 * a, clamp01(t / 0.3))
            paste(f, logo_spr, W / 2, ec.get("logo_y", 760), 0.55 + 0.45 * a + 0.015 * t, clamp01(t / 0.15))
        for spr, Ln in lines:
            dl = Ln.get("delay", 0.4)
            if t >= dl:
                aa = ease_out((t - dl) / 0.2)
                paste(f, spr, W / 2, Ln["y"] + 30 * (1 - aa), 1.0, aa)
        if k < 7:
            f = f + (255 - f) * [1, .8, .55, .35, .2, .1, .04][k]
        gn = cv2.resize(GRAIN[k % 6], (W, H))
        f = f * VIG + gn[..., None] * P.get("grain", 5.0)
        fo = ec.get("fade_out", 0)
        if fo and k >= n - fo:
            f = f * (1 - ease_io((k - (n - fo) + 1) / fo))
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
