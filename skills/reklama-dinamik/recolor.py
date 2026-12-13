"""Recolour burned-in caption graphics (highlight words and the phone plate) without touching
the footage: the captions use one flat colour (e.g. #FFCA00) anti-aliased against a black
outline, so every caption pixel lies on the line  k*colour + (1-k)*black.  Products rarely do.

plan.recolor = {"from": "#FFCA00", "words": "#FFFFFF", "box": "#FFFFFF", "box_text": "#000000",
                "band": [0.55, 0.80]}       # caption rows, fraction of height
"""
import cv2
import numpy as np


def _bgr(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32)


class Recolor:
    def __init__(self, cfg, W, H):
        self.src = _bgr(cfg.get("from", "#FFCA00"))
        self.words = _bgr(cfg.get("words", "#FFFFFF"))
        self.box = _bgr(cfg.get("box", cfg.get("words", "#FFFFFF")))
        self.box_text = _bgr(cfg.get("box_text", "#000000"))
        b = cfg.get("band", [0.55, 0.80])
        self.y0, self.y1 = int(b[0] * H), int(b[1] * H)
        self.x0, self.x1 = int(0.07 * W), int(0.93 * W)
        i = int(np.argmax(self.src))                       # dominant channel of the source colour
        self.i = i
        self.ratio = self.src / max(1.0, self.src[i])
        self.ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        c = self.src - self.src.mean()                     # chroma direction of the old colour
        self.dirn = (c / (np.linalg.norm(c) + 1e-6)).astype(np.float32)

    def __call__(self, frame):
        y0, y1 = self.y0, self.y1
        f = frame[y0:y1].astype(np.float32)
        d = f[..., self.i]                                  # "k * 255" along the colour->black line
        k = np.clip(d / 255.0, 0, 1)
        exp = d[..., None] * self.ratio                     # what a caption pixel would be
        on_line = (np.abs(f - exp).max(axis=2) <= 0.07 * d + 9) & (d >= 30)
        strong = on_line & (k > 0.75)
        strong[:, :self.x0] = False; strong[:, self.x1:] = False
        if not strong.any():
            return frame
        near = cv2.dilate(strong.astype(np.uint8), self.ker) > 0
        m = on_line & near
        out = f.copy()
        # phone plate: big, solid component -> box colour with text colour
        n, lab, st, _ = cv2.connectedComponentsWithStats(strong.astype(np.uint8), 8)
        plate = np.zeros_like(m)
        for j in range(1, n):
            x, y, w, h, a = st[j]
            if w > 0.18 * f.shape[1] and h > 40 and a > 0.5 * w * h:
                xa, ya, xb, yb = x + 1, y + 1, x + w - 1, y + h - 1
                sub = f[ya:yb, xa:xb]
                kk = k[ya:yb, xa:xb, None]
                dark = sub.max(axis=2, keepdims=True) < 70
                pick = on_line[ya:yb, xa:xb, None] | dark
                new = kk * self.box + (1 - kk) * self.box_text
                o = np.where(pick, new, sub)
                lean = (o @ self.dirn) - o.mean(axis=2) * self.dirn.sum()      # leftover tint at glyph edges
                wgt = np.clip(lean / 20.0, 0, 1)[..., None]
                gry = o.mean(axis=2, keepdims=True)
                out[ya:yb, xa:xb] = o * (1 - wgt) + gry * wgt
                plate[ya:yb, xa:xb] = True
                # anti-aliased rim against the background: desaturate it
                ring = (slice(max(0, y - 3), y + h + 3), slice(max(0, x - 3), x + w + 3))
                r = out[ring]; g = r.mean(axis=2, keepdims=True)
                rim = ~plate[ring][..., None]
                out[ring] = np.where(rim, 0.15 * r + 0.85 * g, r)
        w_ = m & ~plate
        out[w_] = f[w_] + k[w_][:, None] * (self.words - self.src)
        # video compression smears chroma: the glyph edges keep a faint tint of the old colour.
        # Pull pixels near the recoloured words that still lean toward it back to neutral.
        if w_.any():
            rim = (cv2.dilate(w_.astype(np.uint8), self.ker) > 0) & ~w_ & ~plate
            o = out[rim]
            lean = (o @ self.dirn) - o.mean(axis=1) * self.dirn.sum()
            g = o.mean(axis=1, keepdims=True)
            wgt = np.clip(lean / 25.0, 0, 1)[:, None]
            out[rim] = o * (1 - wgt) + g * wgt
        frame = frame.copy()
        frame[y0:y1] = np.clip(out, 0, 255).astype(np.uint8)
        return frame
