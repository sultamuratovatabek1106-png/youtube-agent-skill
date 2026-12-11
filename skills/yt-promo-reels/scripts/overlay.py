"""Stage 2 of the promo-reels style: captions, location pin and end card over the base cut.

Usage: python3 overlay.py build/base.mp4 build/video.mp4
This file is the Mehrjon (Nukus) reel as shipped. For a new reel edit only the
CUT_* / ENDC timings, the El(...) list (texts, times, y positions), PHONE and the
pin keyframes KF. Everything else is the style and should stay as it is.
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BASE, OUT = sys.argv[1], sys.argv[2]
FD = "/usr/share/fonts/opentype/inter/"
def F(name, size): return ImageFont.truetype(FD + name, size)
SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BLUE = (22, 66, 150, 255)      # Mehrjon sign blue
NAVY = (12, 28, 64, 235)
YEL = (255, 206, 10, 255)
WHITE = (255, 255, 255, 255)
RED = (230, 40, 40, 255)

CUT_A, CUT_B, CUT_BROLL, CUT_8424, ENDC = 4.10, 11.50, 12.367, 14.40, 16.80

# ---------- sprite helpers ----------
def text_size(font, s):
    b = font.getbbox(s); return b[2] - b[0], b[3] - b[1], b[0], b[1]

def shadowed(img, r=14, off=(0, 8), a=150):
    pad = r * 3
    big = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, a)); sh.putalpha(img.getchannel("A").point(lambda v: v * a // 255))
    big.alpha_composite(sh, (pad + off[0], pad + off[1]))
    big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad))
    return big

def pill(lines, bg, pad=(44, 26), radius=30, gap=8, align="center"):
    """lines: list of (text, font, color)"""
    sizes = [text_size(f, t) for t, f, c in lines]
    w = max(s[0] for s in sizes) + pad[0] * 2
    h = sum(s[1] for s in sizes) + gap * (len(lines) - 1) + pad[1] * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=bg)
    y = pad[1]
    for (t, f, c), (tw, th, ox, oy) in zip(lines, sizes):
        x = (w - tw) // 2 if align == "center" else pad[0]
        d.text((x - ox, y - oy), t, font=f, fill=c); y += th + gap
    return shadowed(im)

def pin_icon(size, color=RED):
    s = size; im = Image.new("RGBA", (s * 4, int(s * 5.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    S = s * 4; r = S * 0.42; cx = S / 2; cy = r + S * 0.04
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, im.height - 2)], fill=color)
    ri = r * 0.42; d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=WHITE)
    return im.resize((s, int(s * 1.4)), Image.LANCZOS)

def phone_icon(size, color):
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SYM, int(size * 1.7)); tw, th, ox, oy = text_size(f, "☎")
    d.text(((im.width - tw) / 2 - ox, (im.height - th) / 2 - oy), "☎", font=f, fill=color)
    return im.resize((size, size), Image.LANCZOS)

def icon_text_pill(icon, text, font, fg, bg, pad=(36, 22), gap=16, radius=40):
    tw, th, ox, oy = text_size(font, text)
    w = pad[0] * 2 + icon.width + gap + tw; h = pad[1] * 2 + max(th, icon.height)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg: d.rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=bg)
    im.alpha_composite(icon, (pad[0], (h - icon.height) // 2))
    d.text((pad[0] + icon.width + gap - ox, (h - th) // 2 - oy), text, font=font, fill=fg)
    return shadowed(im)

# ---------- easing ----------
def back(t):
    t = min(max(t, 0), 1); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def smooth(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

class El:
    def __init__(self, img, cx, cy, t0, t1, anim="pop", dur=0.28, rot=0.0, track=None):
        self.img, self.cx, self.cy, self.t0, self.t1 = img, cx, cy, t0, t1
        self.anim, self.dur, self.rot, self.track = anim, dur, rot, track
    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1): return
        p = (t - self.t0) / self.dur
        out = min(1.0, (self.t1 - t) / 0.12)   # quick fade-out at end
        cx, cy = (self.track(t) if self.track else (self.cx, self.cy))
        if self.anim == "pop":
            s = back(p); a = smooth(p * 2.5) * out; dy = 0
        elif self.anim == "slide":
            s = 1.0; a = smooth(p * 1.6) * out; dy = (1 - smooth(p)) * 90
        elif self.anim == "drop":   # pin falls in and bounces
            s = 1.0; a = smooth(p * 4) * out
            dy = -260 * (1 - min(p, 1)) ** 2 if p < 1 else -abs(math.sin((t - self.t0 - self.dur) * 5.5)) * 26
        else:
            s, a, dy = 1.0, out, 0
        if s <= 0.02 or a <= 0.01: return
        im = self.img
        if self.rot: im = im.rotate(self.rot, resample=Image.BICUBIC, expand=True)
        if abs(s - 1) > 1e-3:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        if a < 0.999:
            im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2 + dy)))

# ---------- elements ----------
E = []
# Segment A — hook
E.append(El(pill([("Úyińizdi remont qılmaqshımısız?", F("InterDisplay-ExtraBold.otf", 62), WHITE)], NAVY), 540, 300, 0.20, CUT_A))
E.append(El(pill([("MEHRJON", F("InterDisplay-Black.otf", 118), BLUE),
                  ("barlıq qurılıs materialları", F("InterDisplay-Bold.otf", 46), (30, 30, 30, 255))],
                 WHITE, pad=(56, 30), gap=10), 540, 1180, 2.82, CUT_A))
# phone strip (A + B)
PHONE = "+998 97 500-04-14"
# Segment B — offer
E.append(El(pill([("JAŃALÍQ!", F("InterDisplay-Black.otf", 68), (20, 20, 20, 255))], YEL, pad=(38, 20), radius=24), 540, 170, 4.75, CUT_B, rot=4))
E.append(El(pill([("0%", F("InterDisplay-Black.otf", 190), YEL),
                  ("BASLANǴÍSH TÓLEM", F("InterDisplay-Black.otf", 64), WHITE)], NAVY, pad=(54, 24), gap=4), 540, 1010, 7.14, CUT_B))
E.append(El(pill([("UZAQ MÚDDETLI NASIYA", F("InterDisplay-Black.otf", 60), WHITE)], BLUE), 540, 1275, 9.88, CUT_B))
# Segment C — location
E.append(El(icon_text_pill(pin_icon(56), "MÁNZILIMIZ", F("InterDisplay-Black.otf", 70), (20, 20, 20, 255), WHITE), 540, 250, 11.58, ENDC))
E.append(El(pill([("Svoboda kóshesi", F("InterDisplay-ExtraBold.otf", 66), WHITE)], NAVY), 540, 1230, 12.45, ENDC, anim="slide"))
E.append(El(pill([("«Xorazm Gamburg» qarsısında", F("InterDisplay-ExtraBold.otf", 56), (20, 20, 20, 255))], YEL), 540, 1375, 13.05, ENDC, anim="slide"))
# pin tracking the Mehrjon sign in IMG_8424 (source-time keyframes -> timeline)
KF = [(2.4, 495, 730), (3.0, 570, 705), (3.75, 578, 712)]
def sign_xy(t):
    s = (t - CUT_8424) * 1.35 + 0.5
    if s <= KF[0][0]: return KF[0][1], KF[0][2]
    for (s0, x0, y0), (s1, x1, y1) in zip(KF, KF[1:]):
        if s <= s1:
            k = (s - s0) / (s1 - s0); return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return KF[-1][1], KF[-1][2]
PIN = shadowed(pin_icon(120), r=10)
E.append(El(PIN, 0, 0, 15.80, ENDC, anim="drop", dur=0.35, track=lambda t: (sign_xy(t)[0], sign_xy(t)[1] - 175)))
TAG = pill([("USÍ JERDE!", F("InterDisplay-Black.otf", 52), WHITE)], RED, pad=(32, 16), radius=22)
E.append(El(TAG, 0, 0, 15.95, ENDC, track=lambda t: (sign_xy(t)[0], sign_xy(t)[1] - 330)))

# End card
ec = ENDC
E.append(El(pill([("MEHRJON", F("InterDisplay-Black.otf", 150), BLUE),
                  ("qurılıs materialları dúkanı", F("InterDisplay-Bold.otf", 50), (30, 30, 30, 255))],
                 WHITE, pad=(70, 40), gap=12, radius=40), 540, 560, ec + 0.10, 99))
E.append(El(pill([("0% baslanǵısh tólem  •  Nasiya", F("InterDisplay-ExtraBold.otf", 52), (20, 20, 20, 255))], YEL, radius=26), 540, 820, ec + 0.45, 99))
E.append(El(icon_text_pill(phone_icon(84, WHITE), PHONE, F("InterDisplay-Black.otf", 84), WHITE, (225, 30, 40, 255), pad=(48, 34), gap=22, radius=56), 540, 1050, ec + 0.75, 99))
E.append(El(icon_text_pill(pin_icon(48), "Nókis, Svoboda kóshesi", F("InterDisplay-Bold.otf", 50), WHITE, None, pad=(10, 10)), 540, 1250, ec + 1.05, 99, anim="slide"))
E.append(El(pill([("«Xorazm Gamburg» qarsısında", F("InterDisplay-Bold.otf", 46), (230, 230, 230, 255))], None, pad=(10, 6)), 540, 1325, ec + 1.15, 99, anim="slide"))

# ---------- base-frame zoom schedule ----------
def zoom(t):
    if t < CUT_A: return 1.0 + 0.08 * (t / CUT_A)              # slow push-in on the hook
    if t < CUT_B:
        if 7.14 <= t < 9.88: return 1.16                          # punch-in on "0%"
        return 1.04
    if t < CUT_BROLL: return 1.06
    return 1.0

def zoom_frame(arr, z, cy=0.42):
    if z <= 1.0001: return arr
    cw, ch = int(W / z), int(H / z)
    x0 = (W - cw) // 2; y0 = int((H - ch) * cy)
    return np.asarray(Image.fromarray(arr[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BICUBIC))

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
endbg = None; n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS
    arr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    if t >= ENDC:
        if endbg is None:
            im = Image.fromarray(arr).filter(ImageFilter.GaussianBlur(22))
            endbg = (np.asarray(im).astype(np.float32) * 0.45 + np.array([8, 18, 45]) * 0.55).clip(0, 255).astype(np.uint8)
        arr = zoom_frame(endbg, 1.0 + 0.05 * (t - ENDC) / 3.5, cy=0.5)
        # flash-in from the cut
        k = 1 - smooth((t - ENDC) / 0.25)
        if k > 0: arr = (arr.astype(np.float32) * (1 - k) + 255 * k).clip(0, 255).astype(np.uint8)
    else:
        arr = zoom_frame(arr, zoom(t), cy=0.08 if CUT_A <= t < CUT_B else 0.42)
    canvas = Image.fromarray(arr).convert("RGBA")
    for e in E: e.draw(canvas, t)
    enc.stdin.write(canvas.convert("RGB").tobytes())
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", n)
