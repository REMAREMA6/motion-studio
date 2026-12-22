#!/usr/bin/env python3
"""Per-shot picture measures: frame size and aspect, black bars, brightness, colour, text found.
Usage: python3 -I frame_measures.py VIDEO cuts.json > frames.json
Stage 2 steps served: Pass 3 (dimensions per unit): aspect and layout, exposure, colour; Pass 4: text on screen.
"""
import sys, json, subprocess, tempfile, os, re
import cv2, numpy as np

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(",")[:2]); return w, h

def bars(path, t):
    r = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(t), "-i", path, "-frames:v", "8", "-vf", "cropdetect=limit=24:round=2", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r.stderr)
    return tuple(map(int, m[-1])) if m else None

def words(img, td, tag):
    p = os.path.join(td, f"{tag}.png"); cv2.imwrite(p, img)
    r = subprocess.run(["tesseract", p, "-", "--psm", "11", "tsv"], capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines()[1:]:
        c = line.split("\t")
        if len(c) >= 12 and c[11].strip() and c[10] not in ("-1", "") and float(c[10]) >= 60 and re.search(r"[A-Za-z0-9]{2,}", c[11]):
            out.append(c[11].strip())
    return out

def main(path, cuts_path):
    cuts = json.load(open(cuts_path)); W, H = probe(path)
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    shots = []
    with tempfile.TemporaryDirectory() as td:
        for s in cuts["shots"]:
            mid = (s["start"] + s["end"]) / 2
            cap.set(cv2.CAP_PROP_POS_MSEC, mid * 1000); ok, f = cap.read()
            if not ok: continue
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
            hist = np.bincount((hsv[..., 0] // 15).ravel(), minlength=12)
            shots.append({"n": s["n"], "t": round(mid, 2),
                          "brightness": round(float(hsv[..., 2].mean() / 255), 3),
                          "saturation": round(float(hsv[..., 1].mean() / 255), 3),
                          "dominant_hue_bin_of_12": int(hist.argmax()),
                          "text_words": words(f, td, f"s{s['n']}")[:12]})
    cap.release()
    cd = bars(path, cuts["duration_s"] / 2)
    json.dump({"frame_px": [W, H], "aspect": round(W / H, 3),
               "picture_area_after_bar_crop": cd,
               "shots": shots,
               "limits": ["One frame per shot (the middle): things that happen at the start or end of a shot are not seen.",
                          "Text is read only when large and clean; stylised, moving or low-contrast text is missed. Words are what the reader saw, not proof of intent.",
                          "Colour numbers describe the frame; naming a 'look' or grade still needs a person (see kinds list, colour)."]},
              sys.stdout, indent=1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
