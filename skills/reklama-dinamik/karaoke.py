"""Karaoke captions on BURNED-IN subtitles: every caption word goes semi-transparent and only
the word being spoken stays fully white.

How: caption glyphs are white fill + black outline, so white pixels next to near-black ones in
the caption band, on the caption's text line, are the text. The background under the text is
rebuilt with inpainting and the text is blended back over it at a per-word alpha. Words are
split by column gaps; a phrase is a run of frames with the same text. Word timing has no ASR
(Karakalpak has none): the phrase's voiced energy is shared out in proportion to word widths.

plan.karaoke = {"dim": 0.38, "band": [0.55, 0.80]}
"""
import subprocess

import cv2
import numpy as np

ELL = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))


class Karaoke:
    def __init__(self, cfg, W, H, fps, src):
        self.W, self.H, self.fps = W, H, fps
        b = cfg.get("band", [0.55, 0.80])
        self.y0, self.y1 = int(b[0] * H), int(b[1] * H)
        self.dim = cfg.get("dim", 0.38)
        self.gap = cfg.get("word_gap", 14) * W / 1080
        sc = W / 1080
        self.k_dark = np.ones((9, 9), np.uint8)
        self.k_close = ELL(int(27 * sc) | 1)        # fills thick stroke interiors
        self.k_reg = ELL(int(23 * sc) | 1)          # covers outline + drop shadow
        self.src = src
        self.frames = []          # per frame: list of word (x0, x1) on the caption line
        self.alpha = None

    # ---------- detection ----------
    def text_mask(self, frame):
        b = frame[self.y0:self.y1]
        white = b.min(axis=2) > 215
        dark = (b.max(axis=2) < 45).astype(np.uint8)
        txt = white & (cv2.dilate(dark, self.k_dark) > 0)
        self.plates = self.find_plates(white)
        for (x0, y0, x1, y1) in self.plates:
            txt[y0:y1, x0:x1] = False
        txt[:, :int(0.055 * self.W)] = False; txt[:, int(0.945 * self.W):] = False
        n, lab, st, _ = cv2.connectedComponentsWithStats(txt.astype(np.uint8), 8)
        comps = []
        for j in range(1, n):
            x, y, w, h, a = st[j]
            if not (8 <= h <= 110 and a >= 12):          # small ones = punctuation, kept if on the line
                continue
            if w > 150 and a > 0.45 * w * h:          # solid box = phone plate: leave it opaque
                continue
            comps.append((j, y + h / 2, a))
        if not comps:
            return None
        # the caption line: row centre carrying the most text
        ys = np.array([c[1] for c in comps]); ar = np.array([c[2] for c in comps])
        best = max(ys, key=lambda yc: ar[np.abs(ys - yc) < 40].sum())
        big = [c for c in comps if c[2] >= 25]
        if not big:
            return None
        keep = np.isin(lab, [c[0] for c in comps if abs(c[1] - best) < 40])
        return keep if keep.sum() > 150 else None

    def find_plates(self, white):
        """Solid light boxes (the phone plate): kept fully opaque, never dimmed."""
        n, lab, st, _ = cv2.connectedComponentsWithStats(white.astype(np.uint8), 8)
        out, p = [], int(8 * self.W / 1080)
        for j in range(1, n):
            x, y, w, h, a = st[j]
            if w > 0.14 * self.W and h > 35 and a > 0.45 * w * h:
                out.append((max(0, x - p), max(0, y - p), x + w + p, y + h + p))
        return out

    def words(self, keep):
        xs = np.nonzero(keep.any(axis=0))[0]
        out, s, p = [], xs[0], xs[0]
        for x in xs[1:]:
            if x - p > self.gap:
                out.append((int(s), int(p))); s = x
            p = x
        out.append((int(s), int(p)))
        return [w for w in out if w[1] - w[0] >= 8]

    def observe(self, frame):
        keep = self.text_mask(frame)
        self.frames.append(self.words(keep) if keep is not None else [])

    # ---------- timing ----------
    def _energy(self, n):
        sr = 16000
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", self.src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.float32)
        hop = sr / self.fps
        e = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
        db = 20 * np.log10(e)
        floor = np.percentile(db, 15)
        return np.clip(db - (floor + 6), 0, None)          # voiced energy above the noise floor

    def finalize(self):
        n = len(self.frames)
        ev = self._energy(n)
        # phrases: runs with the same word count and the same text extent (pop-in frames merge forward)
        sig = [(len(w), (w[0][0] + w[-1][1]) // 2 if w else 0, (w[-1][1] - w[0][0]) if w else 0) for w in self.frames]
        runs, s = [], 0
        for i in range(1, n + 1):
            if i == n or sig[i][0] != sig[s][0] or abs(sig[i][1] - sig[s][1]) > 30 or abs(sig[i][2] - sig[s][2]) > 40:
                runs.append([s, i]); s = i
        merged = []
        for r in runs:                       # 1-3 frame runs are the caption's pop-in: join the next run
            if merged and merged[-1][2]:
                merged[-1][1] = r[1]; merged[-1][2] = (r[1] - r[0]) <= 3
                continue
            merged.append([r[0], r[1], (r[1] - r[0]) <= 3])
        self.alpha = [None] * n
        for s, e, _ in merged:
            ref = self.frames[(s + e) // 2]
            if not ref:
                continue
            w = np.array([b - a for a, b in ref], np.float32)
            cw = np.concatenate([[0], np.cumsum(w) / w.sum()])
            en = ev[s:e] + 1e-3
            ce = np.cumsum(en) / en.sum()
            for i in range(s, e):
                c = ce[i - s] - en[i - s] / en.sum() / 2                  # progress at frame centre
                k = int(np.clip(np.searchsorted(cw, c, side="right") - 1, 0, len(ref) - 1))
                self.alpha[i] = (len(ref), k)
        # smooth per-word alpha (fast attack, quick release) to avoid flicker
        sm, prev = [], None
        for i in range(n):
            st = self.alpha[i]
            if st is None:
                sm.append(None); prev = None; continue
            cnt, k = st
            tgt = np.full(cnt, self.dim, np.float32); tgt[k] = 1.0
            cur = tgt if prev is None or len(prev) != cnt else prev + (tgt - prev) * np.where(tgt > prev, 0.75, 0.55)
            sm.append(cur); prev = cur
        self.alpha = sm

    # ---------- apply ----------
    def __call__(self, frame, i):
        al = self.alpha[i] if self.alpha and i < len(self.alpha) else None
        if al is None:
            return frame
        keep = self.text_mask(frame)
        if keep is None:
            return frame
        ws = self.words(keep)
        region = cv2.dilate(cv2.morphologyEx(keep.astype(np.uint8), cv2.MORPH_CLOSE, self.k_close), self.k_reg)
        b = frame[self.y0:self.y1]
        bg = cv2.inpaint(b, region, 7, cv2.INPAINT_TELEA)
        a = np.zeros(region.shape, np.float32)
        if len(ws) == len(al):
            edges = [0] + [(ws[j][1] + ws[j + 1][0]) // 2 for j in range(len(ws) - 1)] + [self.W]
            for j in range(len(ws)):
                a[:, edges[j]:edges[j + 1]] = al[j]
        else:                                   # mid pop-in: dim the whole line
            a[:] = self.dim
        for (x0, y0, x1, y1) in self.plates:
            region[y0:y1, x0:x1] = 0
        a = np.where(region > 0, a, 1.0)
        a = cv2.GaussianBlur(a, (0, 0), 1.2)[..., None]
        out = frame.copy()
        out[self.y0:self.y1] = np.clip(bg * (1 - a) + b * a, 0, 255).astype(np.uint8)
        return out
