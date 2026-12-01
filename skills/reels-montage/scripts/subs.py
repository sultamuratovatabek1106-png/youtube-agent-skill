#!/usr/bin/env python3
"""Word-synced subtitles (.ass) from words.json.

Styles:
  minimal - (default) white Inter SemiBold, 2-3 words; the whole phrase is shown dimmed and the word
            being spoken turns bright white. No colour, no glow. Chosen by the client on the 2nd job
            ("green is too much, make it minimal"). --keys is ignored.
  neon    - trend style: thin white italic words, KEY words heavy neon green with glow, words appear
            one by one as spoken, centred at chest height. Section headers (e.g. "Birinshiden") big green.
  classic - bold CAPS white with black outline, current word yellow and slightly larger.

usage: subs.py WORKDIR [--style minimal|neon|classic] [--keys "w1,w2"] [--heads "birinshiden,ekinshiden"]
               [--end SECONDS] [--y 1150] [--size 80] [--max-words 3] [--gap 0.45] [--color 39FF88] [--caps-dotless-i I]
  --max-words: words on screen at once (3 reads calm; 4+ felt "too fast" to the client)
  --gap: a pause longer than this starts a new phrase
writes WORKDIR/subs.ass and WORKDIR/groups.json (used by sfx.py)
"""
import argparse, json, os, re
from PIL import ImageFont
p = argparse.ArgumentParser(); p.add_argument("wd")
p.add_argument("--style", default="minimal", choices=["minimal","neon","classic"])
p.add_argument("--keys", default=""); p.add_argument("--heads", default="")
p.add_argument("--end", type=float, default=None); p.add_argument("--y", type=int, default=1150)
p.add_argument("--size", type=int, default=80); p.add_argument("--max-words", type=int, default=3)
p.add_argument("--gap", type=float, default=0.45)
p.add_argument("--color", default="39FF88", help="RGB hex of the accent")
p.add_argument("--caps-dotless-i", default="I", help="uppercase of ı in classic style: I (common on IG) or Í (official Karakalpak)")
a = p.parse_args()
W = json.load(open(os.path.join(a.wd,"words.json")))
END = a.end or W[-1][2]+0.4
FONTS = "/usr/share/fonts/opentype/inter/"
norm = lambda w: re.sub(r"[^\w\-]", "", w.lower())
KEY = {norm(k) for k in a.keys.split(",") if k.strip()}; HEAD = {norm(k) for k in a.heads.split(",") if k.strip()}
r, g, b = a.color[0:2], a.color[2:4], a.color[4:6]; ACC = f"&H{b}{g}{r}&"; ACCs = f"&H00{b}{g}{r}"
clean = lambda w: re.sub(r"[«»()\"“”]", "", w)
def up(w):
    w = re.sub(r"[«»().,:;!?\"]", "", w)
    return w.replace("ı", "\0").upper().replace("\0", a.caps_dotless_i)
neon = a.style == "neon"; minimal = a.style == "minimal"
if minimal: KEY.clear(); HEAD.clear()
SR, SK, SH = (74, 102, 124) if neon else (a.size, a.size, a.size) if minimal else (78, 78, 104)
fr = ImageFont.truetype(FONTS+("Inter-MediumItalic.otf" if neon else "Inter-SemiBold.otf" if minimal else "InterDisplay-Black.otf"), SR)
fk = ImageFont.truetype(FONTS+"InterDisplay-Black.otf", SK)
def kind(w): n = norm(w); return "H" if n in HEAD else ("K" if n in KEY else "R")
def txt(w, k): return (clean(w).rstrip(":") if neon or minimal else up(w))
def wid(w, k): return (fk if k != "R" else fr).getlength(w)
groups = []; sent = []
def flush():
    global sent
    if not sent: return
    n = len(sent); k = -(-n//a.max_words)
    while True:
        sizes = [n//k+(1 if i < n%k else 0) for i in range(k)]; idx = 0; chs = []
        for z in sizes: chs.append(sent[idx:idx+z]); idx += z
        if all(sum(wid(x[0],x[3])+20 for x in c) <= (1500 if neon else 1010 if minimal else 1150) for c in chs) or k >= n: break
        k += 1
    if len(chs) > 1 and len(chs[-1]) == 1 and len(chs[-2]) >= 2:
        chs[-1] = [chs[-2][-1]]+chs[-1]; chs[-2] = chs[-2][:-1]
    groups.extend(chs); sent = []
for w, s0, e0 in W:
    k = kind(w); t = txt(w, k)
    if k == "H": flush(); groups.append([(t, s0, e0, "H")]); continue
    if sent and s0-sent[-1][2] > a.gap: flush()
    sent.append((t, s0, e0, k))
    e_ = w.rstrip('»")')[-1:]
    if e_ in list(".!?") or (e_ in list(":;,") and len(sent) >= 2): flush()
flush()
ts = lambda t: f"{int(max(0,t)//3600)}:{int(max(0,t)%3600//60):02d}:{max(0,t)%60:05.2f}"
if minimal:
    styles = f"""Style: R,Inter SemiBold,{SR},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,4,5,0,0,0,1"""
elif neon:
    styles = f"""Style: R,Inter Medium,{SR},&H00FFFFFF,&H00FFFFFF,&H50000000,&H70000000,0,1,0,0,100,100,0,0,1,3,2,1,0,0,0,1
Style: K,Inter Display Black,{SK},{ACCs},{ACCs},&H50000000,&H70000000,0,0,0,0,100,100,0,0,1,3,2,1,0,0,0,1
Style: H,Inter Display Black,{SH},{ACCs},{ACCs},&H50000000,&H70000000,0,0,0,0,100,100,0,0,1,3.5,2,1,0,0,0,1"""
else:
    styles = f"""Style: R,Inter Display Black,{SR},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,5,70,70,0,1
Style: H,Inter Display Black,{SH},&H0000D7FF,&H0000D7FF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,8,5,5,70,70,0,1"""
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []; POS = f"\\an5\\pos(540,{a.y})"
for gi, gr in enumerate(groups):
    ge = gr[-1][2]; nxt = groups[gi+1][0][1] if gi+1 < len(groups) else END
    gend = min(nxt if nxt-ge < 0.5 else ge+0.35, END, nxt-0.045)   # never overlap: libass would stack them
    gs = gr[0][1]-0.04
    if minimal:
        gend = min(nxt-0.02 if nxt-ge < 0.6 else ge+0.4, END)
        for wi, (w, s0, e0, k) in enumerate(gr):
            st = gs if wi == 0 else s0-0.04; en = (gr[wi+1][1]-0.04) if wi+1 < len(gr) else gend
            line = " ".join(("{\\1a&H00&}" if j == wi else "{\\1a&H99&}")+x[0] for j, x in enumerate(gr))
            ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},R,,0,0,0,,{{{POS}\\4a&H70&}}{line}")
        continue
    if neon:
        items = [(w, s0, e0, k, wid(w,k)) for w, s0, e0, k in gr]
        tot = sum(x[4] for x in items)+20*(len(items)-1); split = None
        if tot > 880 and len(items) > 1:
            split = min(range(1, len(items)), key=lambda s_: max(sum(x[4] for x in items[:s_]), sum(x[4] for x in items[s_:])))
        def build(glow):
            parts = []
            for i, (w, s0, e0, k, wd) in enumerate(items):
                t0 = max(0, int((s0-0.04-gs)*1000))
                st = "{\\rR\\i1" if k == "R" else "{\\r"+k
                if glow:
                    col = ACC if k != "R" else "&HFFFFFF&"
                    st += f"\\bord5\\3c{col}\\blur12\\c{col}\\alpha&HFF&\\t({t0},{t0+120},\\1a&HB0&\\3a&HB8&)"
                else:
                    st += f"\\alpha&HFF&\\t({t0},{t0+110},\\alpha&H00&)"
                parts.append(("\\N" if split is not None and i == split else (" " if i else ""))+st+"}"+w)
            return "".join(parts)
        ev.append(f"Dialogue: 0,{ts(gs)},{ts(gend)},R,,0,0,0,,{{{POS}}}{build(True)}")
        ev.append(f"Dialogue: 1,{ts(gs)},{ts(gend)},R,,0,0,0,,{{{POS}}}{build(False)}")
    else:
        if gr[0][3] == "H":
            ev.append(f"Dialogue: 0,{ts(gr[0][1])},{ts(gend)},H,,0,0,0,,{{{POS}\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}{gr[0][0]}"); continue
        YEL = r"{\c&H00D7FF&\fscx112\fscy112}"; RST = r"{\c&HFFFFFF&\fscx100\fscy100}"
        for wi, (w, s0, e0, k) in enumerate(gr):
            st = gr[0][1] if wi == 0 else s0; en = gr[wi+1][1] if wi+1 < len(gr) else gend
            line = " ".join((YEL+x+RST) if j == wi else x for j, (x, _, _, _) in enumerate(gr))
            anim = r"\fscx85\fscy85\t(0,100,\fscx100\fscy100)" if wi == 0 else ""
            ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},R,,0,0,0,,{{{POS}{anim}}}{line}")
open(os.path.join(a.wd,"subs.ass"),"w").write(hdr+"\n".join(ev)+"\n")
json.dump([[list(x[:4]) for x in g] for g in groups], open(os.path.join(a.wd,"groups.json"),"w"), ensure_ascii=False)
for g in groups: print(f"{g[0][1]:6.2f} "+" ".join(("*"+x[0]) if x[3] != "R" else x[0] for x in g))
