"""Minimal "lux" end card: dark blurred backdrop with vignette and grain, a serif brand
name revealed letter by letter with tracking that tightens, a hairline drawn from the
centre, the phone number wiped in, small tracked lines, and a light sheen on the brand.

Used by render.py when plan.endcard.style == "lux".
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---- timings (seconds from card start) ----
FADE_IN = 0.45                       # dissolve from the last video frame
BRAND_T0, BRAND_STAGGER, BRAND_DUR = 0.30, 0.07, 0.55
TRACK_T = (0.30, 1.60)               # tracking 0.55 em -> 0.28 em
LINE_T = (1.05, 0.60)                # hairline grows from centre
TITLE_T = (1.30, 0.50)
PHONE_T = (1.50, 0.70)               # left-to-right wipe
LINES_T = (2.00, 0.50, 0.12)         # start, dur, stagger
SHEEN_T = (2.35, 0.80)

EVENTS = [("whoosh_soft", -0.05, 0.16), ("boom_soft", 0.30, 0.30),
          ("chime", 1.50, 0.13), ("sparkle", 2.35, 0.08)]


def ease_out(u): return 1 - (1 - u) ** 3
def ease_io(u): return u * u * (3 - 2 * u)
def clamp01(u): return max(0.0, min(1.0, u))


class LuxCard:
    def __init__(self, W, H, fps, dur, ec, serif_path, sans_path, caption_top=0.60):
        self.W, self.H, self.fps, self.dur, self.ec = W, H, fps, dur, ec
        self.sc = W / 1080
        self.serif, self.sans = serif_path, sans_path
        acc = ec.get("accent") or "#CFCFCF"            # silver hairline: no yellow/gold
        acc = acc.lstrip("#")
        self.accent = tuple(int(acc[i:i + 2], 16) for i in (0, 2, 4))
        self.caption_top = caption_top
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.55)) ** 2)
        self.vign = np.clip(1.08 - 0.75 * r ** 2, 0.25, 1.0)[..., None]
        self.rng = np.random.default_rng(3)

    # ---------- type ----------
    def font(self, path, sz, wght):
        f = ImageFont.truetype(path, max(8, int(sz * self.sc)))
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
        return f

    def glyphs(self, txt, f, color):
        """One RGBA sprite per character, baseline-aligned, with advance widths."""
        asc, desc = f.getmetrics()
        pad = int(20 * self.sc)
        out = []
        for ch in txt:
            adv = f.getlength(ch, features=["lnum"])
            im = Image.new("RGBA", (int(adv) + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((pad, pad + asc), ch, font=f, fill=color + (255,), anchor="ls", features=["lnum"])
            out.append((np.asarray(im).astype(np.float32)[..., [2, 1, 0, 3]], adv))
        return out, asc, pad

    def tracked(self, txt, f, color, track_em, alpha=1.0):
        """Whole line as one sprite with letter-spacing."""
        gl, asc, pad = self.glyphs(txt, f, color)
        tr = track_em * f.size
        width = sum(a for _, a in gl) + tr * (len(gl) - 1)
        Wd = int(width + pad * 2 + 4)
        Hd = gl[0][0].shape[0]
        canvas = np.zeros((Hd, Wd, 4), np.float32)
        x = pad
        for spr, adv in gl:
            xi = int(round(x)) - pad
            h, w = spr.shape[:2]
            xa, xb = max(0, xi), min(Wd, xi + w)
            sub = spr[:, xa - xi:xb - xi]
            a = sub[..., 3:4] / 255
            canvas[:, xa:xb, :3] = canvas[:, xa:xb, :3] * (1 - a) + sub[..., :3] * a
            canvas[:, xa:xb, 3:4] = np.maximum(canvas[:, xa:xb, 3:4], sub[..., 3:4])
            x += adv + tr
        canvas[..., 3] *= alpha
        return canvas

    # ---------- compositing ----------
    def paste(self, dst, spr, x0, y0, alpha=1.0, mask=None):
        h, w = spr.shape[:2]
        x0, y0 = int(round(x0)), int(round(y0))
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(self.W, x0 + w), min(self.H, y0 + h)
        if xa >= xb or ya >= yb or alpha <= 0:
            return
        s = spr[ya - y0:yb - y0, xa - x0:xb - x0]
        a = s[..., 3:4] / 255.0 * alpha
        if mask is not None:
            a = a * mask[ya - y0:yb - y0, xa - x0:xb - x0, None]
        dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + s[..., :3] * a

    # ---------- build ----------
    def build(self, bg_frame):
        W, H = self.W, self.H
        ch = int(H * self.caption_top); cw = int(W * ch / H); x0 = (W - cw) // 2
        bg = cv2.resize(bg_frame[0:ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
        bg = cv2.GaussianBlur(bg, (0, 0), 40 * self.sc).astype(np.float32)
        lum = bg.mean(axis=2, keepdims=True)
        bg = (0.35 * bg + 0.65 * lum) * 0.30                       # desaturate + darken
        self.bg = np.clip(bg, 0, 255).astype(np.uint8)

        ec = self.ec
        brand = ec.get("brand") or ""
        # brand: serif, fit to 78 % width at final tracking
        sz = 150
        while sz > 40:
            f = self.font(self.serif, sz, 600)
            wdt = sum(f.getlength(c, features=["lnum"]) for c in brand) + 0.28 * f.size * (len(brand) - 1)
            if wdt <= W * 0.78: break
            sz -= 4
        self.f_brand = f
        self.brand_col = (222, 222, 222)                           # soft white; the sheen lifts it to pure white
        self.brand_gl, self.brand_asc, self.brand_pad = self.glyphs(brand, f, self.brand_col)
        self.brand_white = self.tracked(brand, f, (255, 255, 255), 0.28)

        sans = self.sans
        self.title = self.tracked(ec.get("title", ""), self.font(sans, 34, 500), (255, 255, 255), 0.38, 0.75) \
            if ec.get("title") else None
        ph = ec.get("phone") or []
        ph = [ph] if isinstance(ph, str) else ph
        self.phones = [self.tracked(x, self.font(sans, 78 if len(ph) > 1 else 86, 300), (255, 255, 255), 0.05) for x in ph if x]
        self.lines = [self.tracked(t, self.font(sans, 31, 400), (255, 255, 255), 0.28, 0.80)
                      for t in ec.get("lines", [])[:2]]
        self.Y = lambda y: y * H / 1920

    # ---------- frame ----------
    def frame(self, k, prev_frame):
        W, H, t = self.W, self.H, k / self.fps
        z = 1.06 + 0.06 * t / self.dur
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        img = cv2.warpAffine(self.bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        img = img.astype(np.float32) * self.vign
        Y = self.Y

        # brand, letter by letter
        f = self.f_brand
        u_tr = ease_out(clamp01((t - TRACK_T[0]) / (TRACK_T[1] - TRACK_T[0])))
        tr = (0.55 + (0.28 - 0.55) * u_tr) * f.size
        width = sum(a for _, a in self.brand_gl) + tr * (len(self.brand_gl) - 1)
        x = W / 2 - width / 2
        base_y = Y(800)
        settled = t >= SHEEN_T[0]
        if not settled:
            for i, (spr, adv) in enumerate(self.brand_gl):
                u = clamp01((t - BRAND_T0 - i * BRAND_STAGGER) / BRAND_DUR)
                if u > 0:
                    e = ease_out(u)
                    self.paste(img, spr, x - self.brand_pad,
                               base_y - self.brand_asc - self.brand_pad + 26 * self.sc * (1 - e), e)
                x += adv + tr
        else:
            spr = self.brand_white
            h, w = spr.shape[:2]
            x0, y0 = W / 2 - w / 2, base_y - self.brand_asc - self.brand_pad
            # champagne base, then the sheen band brightens it to white
            base = spr.copy()
            base[..., :3] = np.array(self.brand_col[::-1], np.float32)
            self.paste(img, base, x0, y0)
            u = clamp01((t - SHEEN_T[0]) / SHEEN_T[1])
            if 0 < u < 1:
                xs = np.arange(w)[None, :]; ys = np.arange(h)[:, None]
                cx = -w * 0.3 + (w * 1.6) * ease_io(u)
                band = np.exp(-(((xs - cx) + (ys - h / 2) * 0.5) / (w * 0.07)) ** 2).astype(np.float32)
                self.paste(img, spr, x0, y0, 0.9, band)

        # hairline from centre
        u = clamp01((t - LINE_T[0]) / LINE_T[1])
        if u > 0:
            half = 150 * self.sc * ease_io(u)
            y = int(Y(905)); th = max(1, int(round(2 * self.sc)))
            col = np.array(self.accent[::-1], np.float32)
            xa, xb = int(W / 2 - half), int(W / 2 + half)
            if xb > xa:
                ramp = np.ones(xb - xa, np.float32)
                fade = max(1, int((xb - xa) * 0.18))
                ramp[:fade] = np.linspace(0, 1, fade); ramp[-fade:] = np.linspace(1, 0, fade)
                a = (ramp * 0.9 * min(1, u * 2))[None, :, None]
                img[y:y + th, xa:xb] = img[y:y + th, xa:xb] * (1 - a) + col * a

        def fade_up(spr, cy, t0, dur, rise=12):
            u = clamp01((t - t0) / dur)
            if spr is None or u <= 0:
                return
            e = ease_out(u)
            h, w = spr.shape[:2]
            self.paste(img, spr, W / 2 - w / 2, Y(cy) - h / 2 + rise * self.sc * (1 - e), e)

        fade_up(self.title, 978, *TITLE_T)
        for n, spr in enumerate(self.phones):
            u = clamp01((t - PHONE_T[0] - 0.18 * n) / PHONE_T[1])
            if u > 0:
                h, w = spr.shape[:2]
                edge = 90 * self.sc
                pos = -edge + (w + 2 * edge) * ease_io(u)
                mask = np.clip((pos - np.arange(w, dtype=np.float32)) / edge, 0, 1)[None, :].repeat(h, 0)
                self.paste(img, spr, W / 2 - w / 2, Y(1068 + 96 * n) - h / 2, 1.0, mask)
        extra = 96 * max(0, len(self.phones) - 1)
        for n, spr in enumerate(self.lines):
            fade_up(spr, 1172 + extra + 52 * n, LINES_T[0] + LINES_T[2] * n, LINES_T[1], 10)

        # film grain
        img += self.rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)

        # dissolve from the last video frame (which drifts and softens)
        u = clamp01(t / FADE_IN)
        if u < 1 and prev_frame is not None:
            Mp = cv2.getRotationMatrix2D((W / 2, H * 0.6), 0, 1 + 0.04 * u)
            p = cv2.warpAffine(prev_frame, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if u > 0:
                p = cv2.GaussianBlur(p, (0, 0), 1 + 14 * u)
            b = ease_io(u)
            img = p.astype(np.float32) * (1 - b) + img * b
        return np.clip(img, 0, 255).astype(np.uint8)
