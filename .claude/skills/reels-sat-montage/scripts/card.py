"""Profile pill shown at the end: dark glass, white rim, round avatar with a red ring, name + verified badge, @handle.
build_card(name, handle, avatar_path) -> RGBA image (with soft shadow)."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts')
WHITE = (255, 255, 255)


def _font(size, inter_file, weight):
    p = '/usr/share/fonts/opentype/inter/' + inter_file
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    f = ImageFont.truetype(os.path.join(FONTS, 'Montserrat.ttf'), size)
    f.set_variation_by_axes([weight])
    return f


def _shadow(img, blur=14, alpha=170, off=(0, 8)):
    pad = blur * 3
    out = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(img, (pad, pad))
    return out


def build_card(name, handle, avatar_path=None):
    cw, ch, r = 690, 215, 70
    S = 2
    big = Image.new('RGBA', (cw * S, ch * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([0, 0, cw * S - 1, ch * S - 1], r * S, fill=(235, 235, 235, 255))
    d.rounded_rectangle([5 * S, 5 * S, cw * S - 5 * S, ch * S - 5 * S], (r - 5) * S, fill=(18, 18, 20, 235))
    sheen = Image.new('RGBA', big.size, (0, 0, 0, 0))
    ImageDraw.Draw(sheen).rounded_rectangle([5 * S, 5 * S, cw * S - 5 * S, ch * S // 2], (r - 5) * S, fill=(255, 255, 255, 22))
    big.alpha_composite(sheen)
    card = big.resize((cw, ch), Image.LANCZOS)

    ad = 150
    if avatar_path and os.path.exists(avatar_path):
        av = Image.open(avatar_path).convert('RGBA').resize((ad, ad), Image.LANCZOS)
    else:   # no photo given: initials on a dark disc
        av = Image.new('RGBA', (ad, ad), (60, 60, 66, 255))
        ini = ''.join(w[0] for w in name.split()[:2]).upper()
        ImageDraw.Draw(av).text((ad / 2, ad / 2), ini, font=_font(64, 'Inter-SemiBold.otf', 700), fill=WHITE, anchor='mm')
    m = Image.new('L', (ad * 4, ad * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, ad * 4 - 1, ad * 4 - 1], fill=255)
    av.putalpha(m.resize((ad, ad), Image.LANCZOS))
    ring = Image.new('RGBA', ((ad + 20) * 4,) * 2, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ring)
    dr.ellipse([0, 0, (ad + 20) * 4 - 1, (ad + 20) * 4 - 1], fill=(235, 40, 70, 255))
    dr.ellipse([14, 14, (ad + 20) * 4 - 15, (ad + 20) * 4 - 15], fill=(18, 18, 20, 255))
    ring = ring.resize((ad + 20, ad + 20), Image.LANCZOS)
    ax, ay = 52, (ch - ad - 20) // 2
    card.alpha_composite(ring, (ax, ay))
    card.alpha_composite(av, (ax + 10, ay + 10))

    d = ImageDraw.Draw(card)
    fn = _font(40, 'Inter-SemiBold.otf', 600)
    fh = _font(46, 'Inter-Medium.otf', 500)
    tx = ax + ad + 20 + 40
    d.text((tx + 20, 58), name, font=fn, fill=WHITE)
    d.text((tx, 112), handle, font=fh, fill=(225, 225, 225))
    bx = tx + 20 + int(fn.getlength(name)) + 24
    by, bs = 62, 46
    bdg = Image.new('RGBA', (bs * 4, bs * 4), (0, 0, 0, 0))
    db = ImageDraw.Draw(bdg)
    pts = []
    for i in range(24):
        ang = math.pi * 2 * i / 24
        rr = bs * 2 * (1.0 if i % 2 == 0 else 0.86)
        pts.append((bs * 2 + rr * math.cos(ang), bs * 2 + rr * math.sin(ang)))
    db.polygon(pts, fill=(32, 150, 240))
    db.line([(bs * 1.15, bs * 2.05), (bs * 1.75, bs * 2.65), (bs * 2.9, bs * 1.4)], fill=WHITE, width=int(bs * 0.38), joint='curve')
    card.alpha_composite(bdg.resize((bs, bs), Image.LANCZOS), (bx, by))
    return _shadow(card)
