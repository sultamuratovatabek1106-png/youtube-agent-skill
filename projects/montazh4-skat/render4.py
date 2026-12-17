"""Монтаж4 (SKAT, -25%): zooms, transitions, grade, minimal-lux captions, cards, end card.
Reads up.mp4 (1080x1920 upscaled, cut timeline), writes video_noaudio.mp4 + events.json.
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont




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



# ================= "Muzaffar" documentary text style =================
OSWALD = os.path.join(FONTS, "Oswald.ttf")
ANTON = os.path.join(FONTS, "Anton-Regular.ttf.ttf")
MONT = SANS
BLUE = (40, 110, 255)
MODEL = os.path.join(FONTS, "..", "models", "u2net_human_seg.onnx")
_fc = {}


def F(path, size, wght=None):
    k = (path, int(size), wght)
    if k not in _fc:
        _fc[k] = font(path, size, wght)
    return _fc[k]


def kk_upper(s):
    return s.replace("ı", "Í").replace("i", "I").upper()


def text_alpha(runs, pad=40):
    """runs: [(text, font)] on one baseline -> alpha float [0,1]."""
    asc = max(f.getmetrics()[0] for _, f in runs); desc = max(f.getmetrics()[1] for _, f in runs)
    widths = [f.getlength(t, features=["lnum"]) for t, f in runs]
    spaces = [f.getlength(" ") * 0.9 for _, f in runs]
    total = sum(widths) + sum(spaces[:-1])
    img = Image.new("L", (int(total + 2 * pad), int(asc + desc + 2 * pad)), 0)
    d = ImageDraw.Draw(img); x = pad
    for (t, f), wd, sp in zip(runs, widths, spaces):
        d.text((x, pad + asc), t, font=f, fill=255, anchor="ls", features=["lnum"]); x += wd + sp
    return np.asarray(img, np.float32) / 255.0


def stack_lines(alphas, lead=0.0):
    wmax = max(a.shape[1] for a in alphas); hs = [a.shape[0] for a in alphas]
    out = np.zeros((sum(hs) - int(lead) * (len(alphas) - 1), wmax), np.float32); y = 0
    for a in alphas:
        x = (wmax - a.shape[1]) // 2
        sub = out[y:y + a.shape[0], x:x + a.shape[1]]
        np.maximum(sub, a[:sub.shape[0]], out=sub); y += a.shape[0] - int(lead)
    return out


def to_spr(rgb, a):
    """rgb (RGB 0..255), a (0..1) -> my BGR sprite with alpha 0..255"""
    return np.concatenate([rgb[..., ::-1], (a * 255)[..., None]], axis=2).astype(np.float32)


def sub_sprite(A):
    sh = np.roll(cv2.GaussianBlur(A, (0, 0), 6), 4, axis=0) * 0.85
    a = np.clip(A + sh * (1 - A), 0, 1)
    rgb = np.ones(A.shape + (3,), np.float32) * 255 * (A / np.maximum(a, 1e-6))[..., None]
    return to_spr(rgb, a)


def glow_sprite(A, core=(255, 255, 255), glow=BLUE, k=1.0):
    g1 = cv2.GaussianBlur(A, (0, 0), 5) * 1.0 * k
    g2 = cv2.GaussianBlur(A, (0, 0), 20) * 1.1 * k
    g3 = cv2.GaussianBlur(A, (0, 0), 55) * 0.55 * k
    G = np.clip(g1 + g2 + g3, 0, 1)
    a = np.clip(A + G * (1 - A), 0, 1)
    rgb = (np.array(core, np.float32) * A[..., None] + np.array(glow, np.float32) * (G * (1 - A))[..., None])
    rgb = rgb / np.maximum(a, 1e-6)[..., None]
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
    dots = (((xx % 7) - 3) ** 2 + ((yy % 7) - 3) ** 2 < 5).astype(np.float32)
    a = np.clip(a - G * (1 - A) * 0.35 * (1 - dots), 0, 1)
    return to_spr(rgb, a)


def pastec(img, spr, cx, cy, scale=1.0, alpha=1.0):
    s = spr
    if abs(scale - 1) > 0.003:
        s = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    paste(img, s, cx - s.shape[1] / 2, cy - s.shape[0] / 2, alpha)


def ease_back(x, s=1.6): x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1


# ---------------- phrase subtitles: Oswald 600 + one big word in Anton ----------------
ST = CFG["subs_style"]
PH = json.load(open("phrases.json"))
PH[0][0]["s"] = max(PH[0][0]["s"], 0.18)
SUBS = []
for k, ph in enumerate(PH):
    words = [w["w"] for w in ph]
    big = [w["key"] for w in ph]
    if not any(big) and len(words) > 1:                     # no key word: the longest one is big
        big[max(range(len(words)), key=lambda i: len(words[i]))] = True
    for sc in (1.0, 0.9, 0.8, 0.72, 0.65):
        fs, fb = F(OSWALD, ST["small"] * sc, 600), F(ANTON, ST["big"] * sc)
        A = text_alpha([(w, fb if b else fs) for w, b in zip(words, big)], pad=30)
        if A.shape[1] <= W * 0.90: break
    t0 = ph[0]["s"] - 0.05
    t1 = PH[k + 1][0]["s"] - 0.05 if k + 1 < len(PH) else ph[-1]["e"] + 0.6
    t1 = min(t1, ph[-1]["e"] + 0.5)
    SUBS.append(dict(t0=t0, t1=t1, spr=sub_sprite(A)))

# ---------------- glow phrases (typewriter, blue glow) ----------------
GL = CFG["glow"]


def glow_alpha(gl, nchars):
    alphas = []; left = nchars
    for L in gl["lines"]:
        txt = L["text"][:max(0, left)]; left -= len(L["text"])
        if L.get("font") == "anton":
            size = L["size"]
            while F(ANTON, size).getlength(L["text"]) > W * 0.86 and size > 60: size -= 6
            f = F(ANTON, size)
        else:
            f = F(MONT, L["size"], L.get("wght", 700))
        alphas.append(text_alpha([(txt if txt else " ", f)], pad=30))
    return stack_lines(alphas, lead=gl.get("lead", 40))


_gc = {}


def glow_spr(i, n):
    if (i, n) not in _gc:
        _gc[(i, n)] = glow_sprite(np.pad(glow_alpha(GL[i], n), 70))
    return _gc[(i, n)]


def draw_text(img, t, k):
    for i, gl in enumerate(GL):
        if gl["t0"] <= t < gl["t1"] + 0.25:
            total = sum(len(L["text"]) for L in gl["lines"])
            dur = min(0.45, 0.035 * total)
            n = total if t - gl["t0"] >= dur else int(total * (t - gl["t0"]) / dur) + 1
            fade = 1 - ease_io(cl((t - gl["t1"]) / 0.25)) if t > gl["t1"] else 1
            flick = 1.0 if t - gl["t0"] > 0.12 else (0.55 + 0.45 * (k % 2))
            pastec(img, glow_spr(i, n), W / 2, gl.get("y", 0.66) * H, 1.0 + 0.015 * (t - gl["t0"]), fade * flick)
            return
    for s in SUBS:
        if s["t0"] <= t < s["t1"]:
            a = ease_out(cl((t - s["t0"]) / 0.07))
            sc = 1.0 + 0.06 * (1 - ease_back((t - s["t0"]) / 0.16, 1.3))
            pastec(img, s["spr"], W / 2, ST["y"], sc, a)
            return


# ---------------- giant word behind the person ----------------
BH = CFG.get("behind", [])
for b in BH:
    size = b.get("size", 360)
    while F(ANTON, size).getlength(b["text"]) > W * b.get("maxw", 0.92) and size > 80: size -= 6
    b["_spr"] = glow_sprite(np.pad(text_alpha([(b["text"], F(ANTON, size))], pad=20), 60), k=0.55)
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
    m = np.clip((cv2.resize(o, (W, H)) - 0.35) / 0.3, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]


def draw_behind(x, img, t):
    for b in BH:
        if b["t0"] <= t < b["t1"] + 0.25:
            m = person_mask(img)
            a_in = ease_out(cl((t - b["t0"]) / 0.12))
            sc = 1.12 - 0.12 * ease_back((t - b["t0"]) / 0.35, 1.2) + 0.02 * (t - b["t0"])
            fade = 1 - ease_io(cl((t - b["t1"]) / 0.25)) if t > b["t1"] else 1
            bg = x.copy()
            pastec(bg, b["_spr"], W / 2, b.get("y", 0.30) * H, sc, a_in * fade)
            return bg * (1 - m) + x * m
    return x


# ---------------- phone numbers under "tómendegi nomerlerge" ----------------
PHN = CFG.get("phones")


def phones_alpha(nums, n, size):
    left = n; al = []
    for s in nums:
        al.append(text_alpha([((s[:max(0, left)] or " "), F(ANTON, size))], pad=24)); left -= len(s)
    return stack_lines(al, lead=34)


_pc = {}


def draw_phones(img, t):
    if not PHN or t < PHN["t0"]: return
    total = sum(len(s) for s in PHN["nums"]); lt = t - PHN["t0"]
    n = total if lt >= 0.6 else int(total * lt / 0.6) + 1
    if n not in _pc:
        _pc[n] = glow_sprite(np.pad(phones_alpha(PHN["nums"], n, PHN.get("px", 74)), 60), k=0.6)
    flick = 1.0 if lt > 0.12 else 0.6
    pastec(img, _pc[n], W / 2, PHN["y"], 1.0, flick)


# ---------------- end card ----------------
EC = CFG.get("endcard")


def build_end(last):
    bg = cv2.GaussianBlur(last, (0, 0), 38).astype(np.float32)
    l = bg.mean(axis=2, keepdims=True)
    bg = (0.4 * bg + 0.6 * l) * 0.32
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - 0.8 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.55)) ** 2), 0.25, 1)
    return bg * v[..., None]


def end_frame(bg, j, last_out):
    t = j / FPS
    z = 1.04 + 0.04 * t / EC["dur"]
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    img = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    items = EC["items"]
    for it in items:
        lt = t - it["t"]
        if lt < 0: continue
        key = ("end", it["text"])
        if it.get("font") == "anton":
            total = len(it["text"]); n = total if lt >= 0.4 else int(total * lt / 0.4) + 1
            kk = (key, n)
            if kk not in _gc:
                size = it["size"]
                while F(ANTON, size).getlength(it["text"]) > W * 0.84 and size > 60: size -= 6
                _gc[kk] = glow_sprite(np.pad(text_alpha([(it["text"][:n], F(ANTON, size))], pad=24), 60), k=it.get("k", 0.6))
            spr = _gc[kk]
            sp = np.zeros((spr.shape[0], _gc[(key, total)].shape[1] if (key, total) in _gc else spr.shape[1], 4), np.float32) if False else spr
            flick = 1.0 if lt > 0.12 else 0.6
            # left-anchored typing: place by full width
            full = it.setdefault("_fw", None)
            pastec(img, spr, W / 2, it["y"] * H, 1.0, flick)
        else:
            if key not in _gc:
                _gc[key] = sub_sprite(text_alpha([(it["text"], F(MONT, it["size"], it.get("wght", 700)))], pad=24))
            a = ease_out(cl(lt / 0.35))
            pastec(img, _gc[key], W / 2, it["y"] * H + 12 * (1 - a), 1.0, a * it.get("alpha", 0.9))
    img += RNG.normal(0, 2.6, (H, W, 1)).astype(np.float32)
    u = cl(t / 0.45)
    if u < 1:
        p = cv2.GaussianBlur(last_out, (0, 0), 1 + 14 * u).astype(np.float32)
        img = p * (1 - ease_io(u)) + img * ease_io(u)
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------- main loop ----------------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "up.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
TEST = os.environ.get("TEST")
TT = [float(v) for v in TEST.split(",")] if TEST else []
last_clean = last_out = None
for k in range(SRC_N):
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = k / FPS
    if TEST and not any(abs(t - v) < 0.5 / FPS for v in TT) and not (TT and t > SRC_N / FPS - 0.05 and "end" in os.environ.get("TEST_END", "")):
        if t > max(TT) and not os.environ.get("TEST_END"): break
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
    x = draw_behind(x, img, t)
    draw_text(x, t, k)
    draw_phones(x, t)
    x = grain(x)
    out = np.clip(x, 0, 255).astype(np.uint8)
    last_out = out
    if TEST: cv2.imwrite(f"test_{t:05.2f}.png", out[::2, ::2]); continue
    enc.stdin.write(out.tobytes())
    if k % 150 == 0: print(f"{t:6.2f}s", flush=True)
dec.stdout.close(); dec.wait()
events = [dict(sfx=e[0], t=e[1], vol=e[2]) for e in CFG["sfx"]]
if EC:
    bg = build_end(last_clean)
    T0 = SRC_N / FPS
    for j in range(N_END):
        fr = end_frame(bg, j, last_out)
        if j >= N_END - 12:
            fr = (fr.astype(np.float32) * ((N_END - j) / 12)).astype(np.uint8)
        if TEST:
            if j in (int(EC["dur"] * FPS * 0.6),): cv2.imwrite(f"test_end.png", fr[::2, ::2])
            continue
        enc.stdin.write(fr.tobytes())
    for e in EC.get("sfx", []):
        events.append(dict(sfx=e[0], t=T0 + e[1], vol=e[2]))
enc.stdin.close(); enc.wait()
dur = SRC_N / FPS + N_END / FPS
if not TEST:
    json.dump(dict(duration=dur, voice_end=SRC_N / FPS, events=events), open("events.json", "w"), indent=1)
print("done", dur)
