"""Analyze a finished vertical ad and draft a plan.json for render.py / mix.py.

Finds shot cuts (scdet), phrase pauses (silencedetect), a silent end card, and
proposes punch-in beats on pauses. Writes:
  OUT/plan.json   - draft plan: CHECK shot types, add "emph" beats, fill the end card text
  OUT/sheet.jpg   - one labelled frame per shot, to tell talking shots from B-roll

Usage: python3 analyze.py VIDEO OUT_DIR [--music track.mp3]
"""
import argparse, json, os, re, subprocess, sys

import numpy as np


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    return s["width"], s["height"], round(num / den), float(j["format"]["duration"])


def cuts(path, thr=8.0):
    err = run(["ffmpeg", "-i", path, "-filter_complex", f"[0:v]scdet=threshold={thr},metadata=print",
               "-an", "-f", "null", "-"])
    return sorted({round(float(x), 3) for x in re.findall(r"lavfi\.scd\.time=([0-9.]+)", err)})


def pauses(path, db=-28, d=0.08):
    err = run(["ffmpeg", "-i", path, "-af", f"silencedetect=n={db}dB:d={d}", "-f", "null", "-"])
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    return list(zip(st, en + [None] * (len(st) - len(en))))


def find_drop(music):
    """Time of the first kick after the biggest energy rise in the first 60 s."""
    from scipy.signal import butter, sosfilt
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", music, "-t", "60", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    lo = sosfilt(butter(4, 150, "low", fs=sr, output="sos"), a)
    hop = sr // 100
    e = np.sqrt(np.add.reduceat(lo ** 2, np.arange(0, len(lo), hop)) / hop)
    db = 20 * np.log10(e + 1e-9)
    win = 200  # 2 s
    best, bi = -1e9, 0
    for i in range(win, len(db) - win):
        rise = db[i:i + win].mean() - db[i - win:i].mean()
        if rise > best:
            best, bi = rise, i
    on = np.maximum(np.diff(e), 0)
    seg = on[max(0, bi - 30):bi + 30]
    k = int(np.argmax(seg)) + max(0, bi - 30) + 1
    return round(k / 100 - 0.02, 3), round(best, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--music", help="music file to find the drop in (sets music.offset)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    W, H, fps, dur = probe(a.video)
    cs = cuts(a.video)
    ps = pauses(a.video)
    bounds = [0.0] + [c for c in cs if 0.3 < c < dur - 0.3] + [dur]
    shots = [{"start": round(bounds[i], 3), "end": round(bounds[i + 1], 3)} for i in range(len(bounds) - 1)]

    # silent tail = original end card
    cut_end = round(dur, 3)
    last = ps[-1] if ps else None
    if last and (last[1] is None or last[1] >= dur - 0.1) and dur - last[0] > 1.0:
        tail = last[0]
        for s in shots:
            if s["start"] >= tail - 0.4:
                cut_end = s["start"]; break
    shots = [s for s in shots if s["start"] < cut_end - 0.05]
    shots[-1]["end"] = cut_end

    # punch-in beats on phrase pauses: longest pauses first, >= 1.1 s apart, >= 0.8 s from shot edges
    gaps = sorted([((st + en) / 2, en - st) for st, en in ps if en is not None and st > 0.2],
                  key=lambda g: -g[1])
    for s in shots:
        s["type"] = "talk"
        picked = [s["start"]]
        for g, _ in gaps:
            if s["start"] + 0.8 <= g <= s["end"] - 0.8 and all(abs(g - p) >= 1.1 for p in picked):
                picked.append(g)
        picked.sort()
        s["beats"] = [{"t": round(t, 3), "zoom": [1.0, 1.14][k % 2]} for k, t in enumerate(picked)]
    shots[0]["hook"] = True

    plan = {
        "source": os.path.abspath(a.video),
        "fps": fps, "size": [W, H],
        "anchor_y": 0.60, "caption_top": 0.60,
        "cut_end": cut_end,
        "shots": shots,
        "endcard": {"style": "lux", "duration": 3.5, "bg_time": None, "brand": "BRAND",
                    "title": "BAYLANIS USHIN", "phone": "+998 00 000-00-00",
                    "lines": ["ZAVOD BAHASINDA", "JETKERIP BERIW  ·  BOLIP TOLEW"], "accent": "#CFCFCF"},
        "music": {"file": None, "offset": 0.0, "volume": 0.30},
        "recolor": {"from": "#FFCA00", "words": "#FFFFFF", "box": "#FFFFFF", "box_text": "#000000",
                    "band": [0.55, 0.80]},
        "karaoke": {"dim": 0.38, "band": [0.55, 0.80]},
        "grade": {"contrast": 1.04, "saturation": 1.10, "gamma": 1.01},
    }
    if a.music:
        off, rise = find_drop(a.music)
        plan["music"].update(file=os.path.abspath(a.music), offset=off)
        print(f"music drop ~{off}s (energy rise {rise} dB)")
    json.dump(plan, open(os.path.join(a.out, "plan.json"), "w"), ensure_ascii=False, indent=1)

    # contact sheet: middle frame of each shot
    tiles = []
    for i, s in enumerate(shots + [{"start": cut_end, "end": dur}]):
        if s["end"] - s["start"] < 0.05:
            continue
        t = (s["start"] + s["end"]) / 2
        p = os.path.join(a.out, f"_shot{i}.png")
        lab = f"{i}  {s['start']:.2f}-{s['end']:.2f}" + ("  END" if s["start"] >= cut_end else "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-vf",
                        f"scale=240:-2,drawbox=y=0:w=iw:h=30:color=black@0.7:t=fill,"
                        f"drawtext=text='{lab}':x=6:y=6:fontsize=18:fontcolor=white", p])
        tiles.append(p)
    cols = min(6, len(tiles))
    inputs = sum([["-i", t] for t in tiles], [])
    th = int(240 * H / W) // 2 * 2
    layout = "|".join(f"{(k % cols) * 240}_{(k // cols) * th}" for k in range(len(tiles)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
                    f"xstack=inputs={len(tiles)}:layout={layout}:fill=black" if len(tiles) > 1 else "null",
                    os.path.join(a.out, "sheet.jpg")])
    for t in tiles:
        os.remove(t)

    print(f"{W}x{H} {fps}fps {dur:.2f}s  content ends {cut_end}s  ({'end card found' if cut_end < dur - 0.1 else 'no end card'})")
    for i, s in enumerate(shots):
        print(f"shot {i}: {s['start']:6.2f}-{s['end']:6.2f}  beats at " + ", ".join(f"{b['t']:.2f}" for b in s["beats"]))
    print("pauses:", " ".join(f"{st:.2f}-{en:.2f}" for st, en in ps if en))
    print(f"-> {a.out}/plan.json, {a.out}/sheet.jpg")


if __name__ == "__main__":
    main()
