#!/usr/bin/env python3
"""Mehrjon-style reel renderer.

plan.json -> video_noaudio.mp4 (1080x1920, 30 fps)

Segments are cut from the source clips and stacked one after another. On top:
  * zoom per segment (slow push z0 -> z1, ease) + optional punch-ins at times
  * "bw" segment effect: white flash that decays into black-and-white + vignette
  * word-by-word subtitles (Montserrat ExtraBold Italic, white, soft shadow,
    chest level); "hl" words get a white box with black text
  * keyword cards (Anton, big caps) that pop in (1.18 -> 1.0) and fade to grey
  * end card: blurred, darkened still with small line / big name / small line
"""
import json, subprocess, sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.environ.get("FONTS", "fonts")
W, H, FPS = 1080, 1920, 30


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.7):
    x = min(max(x, 0.0), 1.0) - 1
    return x * x * ((s + 1) * x + s) + 1


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ---------- text sprites ----------
_font_cache = {}


def font(name, size, wght=None):
    key = (name, size, wght)
    if key not in _font_cache:
        f = ImageFont.truetype(os.path.join(FONTS, name), size)
        if wght is not None:
            f.set_variation_by_axes([wght])
        _font_cache[key] = f
    return _font_cache[key]


def sprite_text(text, fnt, fill=(255, 255, 255, 255), shadow=0.75, blur=7, off=(0, 4),
                box=None, pad=(22, 8), radius=10, stroke=0, stroke_fill=(0, 0, 0, 255),
                tracking=0):
    """RGBA numpy sprite (premultiplied later). box = RGBA fill for a plate."""
    l, t, r, b = fnt.getbbox(text, stroke_width=stroke)
    tw = r - l + abs(tracking) * len(text)
    th = b - t
    m = blur * 3 + 10
    bw_, bh_ = tw + 2 * pad[0] + 2 * m, th + 2 * pad[1] + 2 * m
    img = Image.new("RGBA", (bw_, bh_), (0, 0, 0, 0))
    ox, oy = m + pad[0] - l, m + pad[1] - t

    def draw_text(d, xy, col):
        if tracking:
            x = xy[0]
            for ch in text:
                d.text((x, xy[1]), ch, font=fnt, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)
                x += fnt.getlength(ch) + tracking
        else:
            d.text(xy, text, font=fnt, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)

    if shadow > 0:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        if box is not None:
            d.rounded_rectangle([m, m, bw_ - m, bh_ - m], radius, fill=(0, 0, 0, int(255 * shadow)))
        else:
            draw_text(d, (ox + off[0], oy + off[1]), (0, 0, 0, int(255 * shadow)))
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    if box is not None:
        d.rounded_rectangle([m, m, bw_ - m, bh_ - m], radius, fill=box)
    draw_text(d, (ox, oy), fill)
    return np.array(img)


def paste(frame, spr, cx, cy, scale=1.0, alpha=1.0, gray=0.0):
    """Alpha-blend RGBA sprite centred at (cx, cy) onto BGR float frame."""
    if alpha <= 0.003:
        return
    s = spr
    if abs(scale - 1.0) > 0.002:
        s = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    sh, sw = s.shape[:2]
    x0, y0 = int(round(cx - sw / 2)), int(round(cy - sh / 2))
    x1, y1 = x0 + sw, y0 + sh
    fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if fx0 >= fx1 or fy0 >= fy1:
        return
    sub = s[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0].astype(np.float32)
    a = (sub[..., 3:4] / 255.0) * alpha
    rgb = sub[..., :3][..., ::-1]
    if gray > 0:
        rgb = rgb * (1 - gray) + 150.0 * gray
    roi = frame[fy0:fy1, fx0:fx1]
    roi[:] = roi * (1 - a) + rgb * a


# ---------- source decoding ----------
def decode(src, t_in, dur, speed=1.0):
    n = int(round(dur * FPS))
    vf = f"scale={W}:{H}:flags=lanczos,fps={FPS}"
    if speed != 1.0:
        vf = f"setpts=PTS/{speed}," + vf
    cmd = ["ffmpeg", "-v", "quiet", "-ss", f"{t_in:.3f}", "-i", src, "-t", f"{dur * speed + 0.2:.3f}",
           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    last = None
    for i in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            buf = last
        last = buf
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()


def zoom_frame(img, z, cx=0.5, cy=0.5, rot=0.0, shift=(0, 0)):
    """Scale about (cx, cy) (fractions) keeping that point fixed, clamp to frame."""
    px, py = cx * W, cy * H
    M = cv2.getRotationMatrix2D((px, py), rot, z)
    M[0, 2] += shift[0]; M[1, 2] += shift[1]
    # clamp: ensure no border (only for rot==0)
    if rot == 0:
        tx, ty = M[0, 2], M[1, 2]
        tx = min(0.0, max(W - W * z, tx)); ty = min(0.0, max(H - H * z, ty))
        M[0, 2], M[1, 2] = tx, ty
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grade(img, g):
    f = img.astype(np.float32)
    if g.get("contrast", 1) != 1:
        f = (f - 128) * g["contrast"] + 128
    if g.get("saturation", 1) != 1:
        gr = f.mean(axis=2, keepdims=True)
        f = gr + (f - gr) * g["saturation"]
    return np.clip(f, 0, 255)


_vig = None


def vignette(strength):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.414
        _vig = d[..., None]
    return 1 - strength * _vig ** 2.2


# ---------- main ----------
def main(plan_path, out_path):
    P = json.load(open(plan_path))
    srcdir = P["srcdir"]
    g = P.get("grade", {})
    WY = P.get("word_y", 1185)          # word subtitle centre
    CY = P.get("card_y", 1300)          # keyword card centre

    fw = font("Montserrat-Italic-VF.ttf", P.get("word_size", 56), 800)
    fsmall = font("Montserrat-Italic-VF.ttf", 34, 800)

    words = P["words"]
    cards = P.get("cards", [])
    word_spr = {}
    for w in words:
        k = (w["w"], bool(w.get("hl")))
        if k not in word_spr:
            if w.get("hl"):
                word_spr[k] = sprite_text(w["w"], fw, fill=(10, 10, 10, 255), box=(255, 255, 255, 255),
                                          pad=(16, 6), radius=6, shadow=0.45, blur=8)
            else:
                word_spr[k] = sprite_text(w["w"], fw, shadow=0.85, blur=6, off=(0, 3))
    card_spr = []
    for c in cards:
        size = c.get("size", 150)
        fa = font("Anton-Regular.ttf", size)
        while fa.getlength(c["text"]) > W * c.get("maxw", 0.86) and size > 40:
            size -= 4; fa = font("Anton-Regular.ttf", size)
        big = sprite_text(c["text"], fa, shadow=0.8, blur=10, off=(0, 6))
        sub = sprite_text(c["sub"], fsmall, shadow=0.8, blur=5, off=(0, 2)) if c.get("sub") else None
        card_spr.append((big, sub, size))

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path],
                           stdin=subprocess.PIPE)
    T = 0.0
    fi = 0
    events = []
    for si, seg in enumerate(P["segments"]):
        dur = seg["out"] - seg["in"]
        speed = seg.get("speed", 1.0)
        odur = dur / speed
        n = int(round(odur * FPS))
        z0, z1 = seg.get("zoom", [1.0, 1.06])
        cx, cy = seg.get("cx", 0.5), seg.get("cy", 0.35)
        punches = seg.get("punch", [])  # [{"t": rel, "z": 1.25}]
        fx = seg.get("fx", [])
        seg_t0 = round(T * FPS) / FPS
        events.append({"t": seg_t0, "type": "cut", "fx": fx, "i": si})
        for k, fr in enumerate(decode(os.path.join(srcdir, seg["src"]), seg["in"], odur, speed)):
            if k >= n:
                break
            t = seg_t0 + k / FPS
            rel = k / FPS
            z = z0 + (z1 - z0) * ease_io(rel / max(odur, 0.01))
            ccx, ccy = cx, cy
            for p in punches:
                if rel >= p["t"]:
                    z = p["z"] + (rel - p["t"]) * p.get("drift", 0.015)
                    ccx, ccy = p.get("cx", cx), p.get("cy", cy)
            # cut-in kick: first 5 frames of each segment come in +6% and settle
            if si == 0 and k < 12:
                z *= 1 + 0.30 * (1 - ease_out(k / 12))
            elif seg.get("kick", True) and si > 0 and k < 6:
                z *= 1 + 0.06 * (1 - ease_out(k / 6))
            img = zoom_frame(fr, z, ccx, ccy)
            f = grade(img, g)
            if "bw" in fx:
                gr = f @ np.array([0.114, 0.587, 0.299], np.float32)
                gr = (gr - 128) * 1.18 + 122
                f = np.repeat(gr[..., None], 3, axis=2)
                f *= vignette(0.55)
                fl = 0.0 if seg.get("noflash") else max(0.0, 1 - rel / 0.30)
                if fl > 0:
                    f = f + (255 - f) * (0.85 * fl ** 1.6)
            f = np.clip(f, 0, 255)
            # cards
            active_card = False
            for (c, (big, sub, size)) in zip(cards, card_spr):
                if c["t0"] - 0.001 <= t < c["t1"] + 0.30:
                    active_card = True
                    a_in = ease_out((t - c["t0"]) / 0.10)
                    sc = 1.0 + 0.18 * (1 - ease_out_back((t - c["t0"]) / 0.22, 1.2))
                    sc *= 1 + 0.02 * (t - c["t0"])      # slow growth while on screen
                    fade = 1.0
                    gray = 0.0
                    if t > c["t1"]:
                        x = (t - c["t1"]) / 0.30
                        fade = 1 - ease_io(x); gray = min(1, x * 1.6)
                    cyc = c.get("y", P.get("card_top", 1232) + 0.40 * size)
                    paste(f, big, W / 2, cyc, sc, a_in * fade, gray)
                    if sub is not None:
                        paste(f, sub, W / 2, cyc - big.shape[0] / 2 * sc + 12, 1.0, a_in * fade, gray)
            # words
            hide = any(c.get("hide_words") and c["t0"] - 0.05 <= t < c["t1"] + 0.3 for c in cards)
            for w in ([] if hide else words):
                if w["t0"] <= t < w["t1"]:
                    if w.get("hide"):
                        break
                    spr = word_spr[(w["w"], bool(w.get("hl")))]
                    a = ease_out((t - w["t0"]) / 0.05)
                    sc = 1.0 + 0.10 * (1 - ease_out_back((t - w["t0"]) / 0.14, 1.4))
                    paste(f, spr, W / 2, w.get("y", WY), sc, a)
                    break
            enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
            fi += 1
        T = seg_t0 + n / FPS
        print(f"seg {si} {seg['src']} {seg['in']:.2f}-{seg['out']:.2f} -> {seg_t0:.2f}-{T:.2f}", flush=True)

    # end card
    ec = P.get("endcard")
    if ec:
        events.append({"t": T, "type": "endcard"})
        bg_seg = ec["bg"]
        bg = next(decode(os.path.join(srcdir, bg_seg["src"]), bg_seg["t"], 0.1))
        bgf = zoom_frame(bg, bg_seg.get("zoom", 1.1), 0.5, bg_seg.get("cy", 0.4)).astype(np.float32)
        lines = []
        for L in ec["lines"]:
            if L["kind"] == "big":
                size = L.get("size", 170)
                fa = font("Anton-Regular.ttf", size)
                while fa.getlength(L["text"]) > W * 0.84:
                    size -= 4; fa = font("Anton-Regular.ttf", size)
                lines.append((sprite_text(L["text"], fa, shadow=0.8, blur=10, off=(0, 6)), L))
            elif L["kind"] == "mid":
                fa = font("Anton-Regular.ttf", L.get("size", 74))
                lines.append((sprite_text(L["text"], fa, shadow=0.8, blur=8, off=(0, 4)), L))
            else:
                fs = font("Montserrat-Italic-VF.ttf", L.get("size", 34), 800)
                col = tuple(L.get("color", [255, 255, 255])) + (255,)
                lines.append((sprite_text(L["text"], fs, fill=col, shadow=0.8, blur=5, off=(0, 2)), L))
        n = int(round(ec["duration"] * FPS))
        last = None
        for k in range(n):
            t = k / FPS
            bz = 1.0 + 0.05 * t / ec["duration"]
            bl = min(1.0, t / 0.35)
            b = zoom_frame(bgf.astype(np.uint8), bz, 0.5, 0.45).astype(np.float32)
            blurred = cv2.GaussianBlur(b, (0, 0), 3 + 30 * ease_out(bl))
            dark = 1 - 0.55 * ease_out(bl)
            f = blurred * dark * vignette(0.6)
            for (spr, L) in lines:
                d = L.get("delay", 0.0)
                if t < d:
                    continue
                a = ease_out((t - d) / 0.12)
                sc = 1.0 + 0.15 * (1 - ease_out_back((t - d) / 0.25, 1.3)) if L["kind"] != "small" else 1.0
                dy = 0 if L["kind"] != "small" else 20 * (1 - ease_out((t - d) / 0.3))
                paste(f, spr, W / 2, L["y"] + dy, sc, a)
            enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        T += n / FPS
    enc.stdin.close(); enc.wait()
    json.dump({"duration": T, "events": events}, open(os.path.splitext(out_path)[0] + ".events.json", "w"), indent=1)
    print("done", T)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
