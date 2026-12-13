"""Render the "reklama-dinamik" style from a plan.json (see SKILL.md).

Punch-ins on phrase beats, Ken Burns on B-roll, zoom-blur transitions on real cuts,
hook snap + shake, emphasis shake, and a rebuilt animated end card.

Writes OUT_DIR/video_noaudio.mp4 and OUT_DIR/events.json (SFX timings for mix.py).
Usage: python3 render.py plan.json OUT_DIR [--font Montserrat.ttf]
"""
import argparse, json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("plan"); ap.add_argument("out")
ap.add_argument("--font", default=None, help="bold TTF; default: Montserrat in OUT_DIR, else DejaVu Sans Bold")
ap.add_argument("--serif", default=None, help="serif TTF for the lux end card; default: CormorantGaramond in OUT_DIR")
args = ap.parse_args()
P = json.load(open(args.plan))
os.makedirs(args.out, exist_ok=True)

W, H = P["size"]; FPS = P["fps"]
AX, AY = W / 2, H * P.get("anchor_y", 0.60)     # zoom anchor near the burned-in captions
CUT_END = P["cut_end"]
EC = P.get("endcard") or {}
CARD_DUR = EC.get("duration", 2.5) if EC else 0.0
SRC_END = round(CUT_END * FPS)
CARD_FR = round(CARD_DUR * FPS)
STYLE = EC.get("style", "bold") if EC else None      # "bold" (yellow plate) or "lux" (minimal)

# ---------- style constants ----------
DRIFT = {"base": 0.04, "punch": 0.03, "emph": 0.05}   # slow push inside a beat
MOVES = {   # B-roll Ken Burns: z0, z1, dx0, dx1, dy0, dy1, rot0, rot1, ease
    "slide":       (1.15, 1.17, 70, -70, 40, -40, 0, 0, "lin"),
    "pan":         (1.15, 1.15, -78, 78, 0, 0, 0, 0, "io"),
    "pan_left":    (1.15, 1.15, 78, -78, 0, 0, 0, 0, "io"),
    "push":        (1.00, 1.17, 0, 0, 0, 0, 0, 0, "io"),
    "pull_rotate": (1.22, 1.06, 0, 0, 0, 0, -2.0, 0.0, "io"),
}
MOVE_CYCLE = ["slide", "pan", "push", "pull_rotate"]
HOOK_SNAP = (0.42, 0.38)          # seconds, extra zoom at frame 0
OUT_TR = (0.134, 0.12)            # outgoing: last 4 frames, +12 % zoom
IN_TR = (0.27, 0.18)              # incoming: 8 frames settle from +18 %
SHAKE_HOOK, SHAKE_EMPH, SHAKE_CARD = (0.55, 20.0), (0.22, 7.0), (0.30, 10.0)


def lerp(a, b, u): return a + (b - a) * u
def ease_out(u): return 1 - (1 - u) ** 3
def ease_io(u): return u * u * (3 - 2 * u)
def ease_out_back(u, s=1.9):
    u -= 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


# ---------- build timeline from plan ----------
SEG, CUTS, SHAKES, EVENTS = [], [], [], []
shots = P["shots"]
hook = shots[0].get("hook", True)
bi = 0
for n, s in enumerate(shots):
    a, b = s["start"], min(s["end"], CUT_END)
    if n > 0:
        CUTS.append(a)
        prev = shots[n - 1]["type"]
        soft = prev == "talk" and s["type"] == "talk"
        EVENTS.append(("whoosh_soft" if soft else "whoosh", a - (0.22 if soft else 0.30), 0.22 if soft else 0.30))
    if s["type"] == "broll":
        mv = s.get("move") or MOVE_CYCLE[bi % len(MOVE_CYCLE)]; bi += 1
        z0, z1, x0, x1, y0, y1, r0, r1, e = MOVES[mv]
        SEG.append((a, b, z0, z1, x0, x1, y0, y1, r0, r1, e))
        continue
    beats = sorted(s.get("beats") or [{"t": a, "zoom": 1.0}], key=lambda x: x["t"])
    if beats[0]["t"] > a + 1e-3:
        beats.insert(0, {"t": a, "zoom": 1.0})
    for k, bt in enumerate(beats):
        e_ = beats[k + 1]["t"] if k + 1 < len(beats) else b
        z = bt.get("zoom", 1.0)
        kind = "emph" if bt.get("emph") else ("punch" if z >= 1.1 else "base")
        dz = bt.get("drift", DRIFT[kind])
        SEG.append((bt["t"], e_, z, z + dz, 0, 0, 0, 0, 0, 0, "lin"))
        if bt.get("emph"):
            SHAKES.append((bt["t"],) + SHAKE_EMPH)
            EVENTS.append(("ding", bt["t"], 0.30))
if hook:
    SHAKES.append((0.0,) + SHAKE_HOOK)
    EVENTS += [("impact", 0.0, 0.55), ("whoosh_big", 0.0, 0.30)]
if CARD_FR and STYLE == "lux":
    from endcard_lux import EVENTS as LUX_EVENTS
    EVENTS += [(n, CUT_END + dt, v) for n, dt, v in LUX_EVENTS]
elif CARD_FR:
    CUTS.append(CUT_END)
    SHAKES.append((CUT_END,) + SHAKE_CARD)
    EVENTS += [("whoosh_big", CUT_END - 0.42, 0.42), ("pop", CUT_END + 0.05, 0.32),
               ("pop_hi", CUT_END + 0.22, 0.36), ("sparkle", CUT_END + 1.0, 0.22)]
    for k, _ in enumerate(EC.get("lines", [])[:2]):
        EVENTS.append(("pop", CUT_END + 0.48 + 0.14 * k, 0.22 - 0.02 * k))


def base_params(t):
    for (a, b, z0, z1, x0, x1, y0, y1, r0, r1, e) in SEG:
        if a <= t < b:
            u = (t - a) / (b - a)
            u = ease_io(u) if e == "io" else u
            return lerp(z0, z1, u), lerp(x0, x1, u), lerp(y0, y1, u), lerp(r0, r1, u)
    return 1.0, 0, 0, 0


def transition_mult(t):
    m, blur = 1.0, 0.0
    for c in CUTS:
        if c - OUT_TR[0] <= t < c:
            u = (t - (c - OUT_TR[0])) / OUT_TR[0]
            k = OUT_TR[1] * u ** 2
            m *= 1 + k; blur = max(blur, k * 0.9)
        elif c <= t < c + IN_TR[0]:
            u = (t - c) / IN_TR[0]
            k = IN_TR[1] * (1 - ease_out(u))
            m *= 1 + k; blur = max(blur, k * 0.7 if u < 0.45 else 0)
    if hook and t < HOOK_SNAP[0]:
        u = t / HOOK_SNAP[0]
        k = HOOK_SNAP[1] * (1 - ease_out(u))
        m *= 1 + k; blur = max(blur, k * 0.35 if u < 0.4 else 0)
    return m, blur


def shake(t):
    sx = sy = sr = 0.0
    for (c, d, amp) in SHAKES:
        if c <= t < c + d:
            u = (t - c) / d
            a = amp * (1 - u) ** 2
            ph = (t - c) * 2 * math.pi
            sx += a * (math.sin(ph * 23.0) * 0.7 + math.sin(ph * 37.0 + 1.3) * 0.3)
            sy += a * (math.cos(ph * 19.0 + 0.4) * 0.7 + math.sin(ph * 31.0) * 0.3)
            sr += a * 0.03 * math.sin(ph * 17.0)
    return sx, sy, sr


def affine(z, dx, dy, rot_deg):
    th = math.radians(rot_deg)
    c, s = math.cos(th) * z, math.sin(th) * z
    return np.array([[c, -s, AX + dx - (c * AX - s * AY)],
                     [s, c, AY + dy - (s * AX + c * AY)]], np.float32)


def warp(img, z, dx, dy, rot, blur):
    if blur < 0.004:
        return cv2.warpAffine(img, affine(z, dx, dy, rot), (W, H),
                              flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    n = 7
    acc = np.zeros((H, W, 3), np.float32)
    for j in range(n):
        acc += cv2.warpAffine(img, affine(z * (1 + blur * j / (n - 1)), dx, dy, rot), (W, H),
                              flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)


# ---------- end card ----------
def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


ACCENT = hex_rgb(EC.get("accent", "#FFCA00")) if EC else (255, 202, 0)
FONT = args.font or next((p for p in [os.path.join(args.out, "Montserrat.ttf")] if os.path.exists(p)),
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
SC = W / 1080


def font(sz, wght=900):
    f = ImageFont.truetype(FONT, int(sz * SC))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def fit(txt, sz, maxw, wght=900):
    while sz > 20:
        f = font(sz, wght); l, t, r, b = f.getbbox(txt)
        if r - l <= maxw: return f
        sz -= 2
    return font(sz, wght)


def text_sprite(txt, sz, fill=(255, 255, 255)):
    """Black-weight caps with a solid black outline + soft shadow - matches burned-in captions."""
    f = fit(txt, sz, W * 0.88)
    sw = max(3, round(f.size * 0.075))              # outline width
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    pad = 30
    w, h = r - l + pad * 2, b - t + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l + 3, pad - t + 6), txt, font=f, fill=(0, 0, 0, 170),
                            stroke_width=sw, stroke_fill=(0, 0, 0, 170))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=fill + (255,),
                            stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return im


def plate_sprite(txt, sz):
    f = fit(txt, sz, W * 0.8, wght=800)
    l, t, r, b = f.getbbox(txt)
    px, py, pad = 34, 22, 30
    pw, ph = r - l + px * 2, b - t + py * 2
    w, h = pw + pad * 2, ph + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 4, pad + 8, pad + pw + 4, pad + ph + 8), 14, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + pw, pad + ph), 14, fill=ACCENT + (255,))
    d.text((pad + px - l, pad + py - t), txt, font=f, fill=(0, 0, 0, 255))
    return im, (pad, pad, pad + pw, pad + ph)


def paste_rgba(dst, spr, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0 or scale <= 0.01:
        return
    a = np.asarray(spr).astype(np.float32)[..., [2, 1, 0, 3]]   # PIL RGBA -> BGRA
    a[..., :3] *= a[..., 3:4] / 255.0                           # premultiply: no dark halos
    if abs(scale - 1) > 1e-3:
        # INTER_CUBIC overshoots past 0..255 and the uint8 cast wrapped it into
        # green/red fringes around every glyph - resize linearly and clip.
        a = np.clip(cv2.resize(a, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR), 0, 255)
    h, w = a.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    s = a[ya - y0:yb - y0, xa - x0:xb - x0]
    al = np.clip(s[..., 3:4] / 255.0 * alpha, 0, 1)
    roi = dst[ya:yb, xa:xb].astype(np.float32)
    out = roi * (1 - al) + s[..., :3] * alpha               # colour is premultiplied
    dst[ya:yb, xa:xb] = np.clip(out, 0, 255).astype(np.uint8)


def build_card(bg_frame):
    ch = int(H * P.get("caption_top", 0.60)); cw = int(W * ch / H); x0 = (W - cw) // 2
    bg = cv2.resize(bg_frame[0:ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
    bg = (cv2.GaussianBlur(bg, (0, 0), 34 * SC).astype(np.float32) * 0.55).astype(np.uint8)
    lines = EC.get("lines", [])[:2]
    return dict(bg=bg, title=text_sprite(EC.get("title", ""), 76) if EC.get("title") else None,
                plate=plate_sprite(EC["phone"], 88) if EC.get("phone") else None,
                lines=[text_sprite(t, 54 if k == 0 else 46, ACCENT if k == 0 else (255, 255, 255))
                       for k, t in enumerate(lines)])


def card_frame(k, A):
    t = k / FPS
    z = 1.08 + 0.08 * (t / CARD_DUR)
    m, blur = transition_mult(CUT_END + t)
    sx, sy, sr = shake(CUT_END + t)
    img = warp(A["bg"], z * m, sx, sy, sr, blur)
    Y = lambda y: y * H / 1920

    def pop(t0, dur=0.32):
        u = (t - t0) / dur
        if u <= 0: return 0.0, 0.0
        if u >= 1: return 1.0, 1.0
        return 0.35 + 0.65 * ease_out_back(u), min(1.0, u * 2.5)

    if A["title"]:
        s, a = pop(0.05); paste_rgba(img, A["title"], W / 2, Y(720), s, a)
    if A["plate"]:
        plate, (x0, y0, x1, y1) = A["plate"]
        s, a = pop(0.22, 0.36)
        if t > 0.75:
            s *= 1 + 0.035 * math.sin(2 * math.pi * 1.7 * (t - 0.75))
        spr = plate
        if 1.0 <= t <= 1.55:                       # shine sweep
            u = (t - 1.0) / 0.55
            pa = np.asarray(plate).astype(np.float32).copy()
            xs = np.arange(pa.shape[1])[None, :]; ys = np.arange(pa.shape[0])[:, None]
            cx = lerp(x0 - 120, x1 + 120, ease_io(u))
            band = np.clip(1 - np.abs((xs - cx) + (ys - y0) * 0.45) / 38.0, 0, 1)
            inside = np.zeros_like(band); inside[y0:y1, x0:x1] = 1
            g = (band * inside * 0.75)[..., None]
            pa[..., :3] = pa[..., :3] * (1 - g) + 255 * g
            spr = Image.fromarray(pa.astype(np.uint8), "RGBA")
        paste_rgba(img, spr, W / 2, Y(860), s, a)
    for n, (spr, cy) in enumerate(zip(A["lines"], (1010, 1085))):
        u = (t - (0.48 + 0.14 * n)) / 0.3
        if u > 0:
            u = min(1, u)
            paste_rgba(img, spr, W / 2, Y(cy) + 40 * SC * (1 - ease_out(u)), 1.0, ease_out(u))
    return img


# ---------- main ----------
g = P.get("grade", {})
vf = f"eq=contrast={g.get('contrast', 1.04)}:saturation={g.get('saturation', 1.10)}:gamma={g.get('gamma', 1.01)}"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P["source"], "-f", "rawvideo", "-pix_fmt", "bgr24",
                        "-vf", f"fps={FPS},scale={W}:{H}", "-"], stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL)
out_mp4 = os.path.join(args.out, "video_noaudio.mp4")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", out_mp4], stdin=subprocess.PIPE)
FS = W * H * 3
bg_t = EC.get("bg_time") if EC else None
bg_i = round((bg_t if bg_t is not None else CUT_END / 2) * FPS)
bg_src = last = last_out = None
RC = None
if P.get("recolor"):
    from recolor import Recolor
    RC = Recolor(P["recolor"], W, H)
KA = None
if P.get("karaoke"):                     # pre-pass: find phrases and words, time them on the voice
    from karaoke import Karaoke
    KA = Karaoke(P["karaoke"], W, H, FPS, P["source"])
    pre = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P["source"], "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-vf", f"fps={FPS},scale={W}:{H}", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for _ in range(SRC_END):
        bb = pre.stdout.read(FS)
        if len(bb) < FS:
            break
        f0 = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
        KA.observe(RC(f0) if RC is not None else f0)
    pre.stdout.close(); pre.terminate(); pre.wait()
    KA.finalize()
# The source's last frame before its own end card is often already dissolving into it:
# with the lux card (which dissolves from our last frame) skip it and hold one more card frame.
TAIL = 1 if (CARD_FR and STYLE == "lux") else 0
for i in range(SRC_END - TAIL):
    buf = dec.stdout.read(FS)
    if len(buf) < FS:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    if RC is not None:
        fr = RC(fr)
    if KA is not None:
        fr = KA(fr, i)
    last = fr
    if i == bg_i:
        bg_src = fr.copy()
    t = i / FPS
    z, dx, dy, rot = base_params(t)
    m, blur = transition_mult(t)
    sx, sy, sr = shake(t)
    last_out = warp(fr, z * m, dx + sx, dy + sy, rot + sr, blur)
    enc.stdin.write(last_out.tobytes())
dec.stdout.close(); dec.terminate(); dec.wait()

if CARD_FR and STYLE == "lux":
    from endcard_lux import LuxCard
    serif = args.serif or os.path.join(args.out, "CormorantGaramond.ttf")
    lux = LuxCard(W, H, FPS, CARD_DUR, EC, serif, FONT, P.get("caption_top", 0.60))
    lux.build(bg_src if bg_src is not None else last)
    for k in range(CARD_FR + TAIL):
        enc.stdin.write(lux.frame(k, last_out).tobytes())
elif CARD_FR:
    A = build_card(bg_src if bg_src is not None else last)
    for k in range(CARD_FR):
        enc.stdin.write(card_frame(k, A).tobytes())
enc.stdin.close(); enc.wait()

json.dump({"duration": round(CUT_END + CARD_DUR, 3), "cut_end": CUT_END,
           "events": [{"sfx": n, "t": round(t, 3), "vol": v} for n, t, v in sorted(EVENTS, key=lambda e: e[1])]},
          open(os.path.join(args.out, "events.json"), "w"), indent=1)
print(f"video: {out_mp4}  ({SRC_END + CARD_FR} frames, {CUT_END + CARD_DUR:.2f}s)")
