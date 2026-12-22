#!/usr/bin/env python3
"""Find shot boundaries (hard cuts, fades) and describe the cutting rhythm.
Usage: python3 -I cuts_rhythm.py VIDEO > cuts.json
Stage 2 steps served: Pass 2 (units), Pass 8 (pacing), principle P12 (count and spread).
"""
import sys, json
import cv2, numpy as np

def read_series(path, w=96, h=54):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    prev = None; diffs = []; bright = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        bright.append(float(g.mean()))
        diffs.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
        prev = g
    cap.release()
    return fps, np.array(diffs), np.array(bright)

def find_cuts(d, fps, min_gap_s=0.15):
    if len(d) < 5: return []
    med = np.median(d); mad = np.median(np.abs(d - med)) + 1e-6
    thr = max(0.10, med + 8 * mad)
    cuts = []
    for i in range(1, len(d) - 1):
        if d[i] >= thr and d[i] >= 1.8 * max(d[i-1], d[i+1], 1e-6):
            if not cuts or (i - cuts[-1]) / fps >= min_gap_s: cuts.append(i)
    return cuts

def find_fades(b, d, fps, cuts, dark=0.08, min_s=0.3):
    """Fade out: brightness falls steadily to near black. Fade in: rises from near black."""
    fades = []; n = len(b); i = 0
    cut_set = set(cuts)
    while i < n - 1:
        if b[i] > dark and b[i+1] < b[i] - 0.004 and i not in cut_set:
            j = i
            while j + 1 < n and b[j+1] < b[j] + 0.002 and (j+1) not in cut_set: j += 1
            if b[j] <= dark and (j - i) / fps >= min_s:
                fades.append({"type": "fade_out", "start": i / fps, "end": j / fps}); i = j
        i += 1
    i = 0
    while i < n - 1:
        if b[i] <= dark and b[i+1] > b[i] + 0.004:
            j = i
            while j + 1 < n and b[j+1] > b[j] - 0.002 and (j+1) not in cut_set: j += 1
            if b[j] > dark + 0.1 and (j - i) / fps >= min_s:
                fades.append({"type": "fade_in", "start": i / fps, "end": j / fps}); i = j
        i += 1
    return fades

def main(path):
    fps, d, b = read_series(path)
    n = len(d); dur = n / fps
    cuts = find_cuts(d, fps)
    fades = find_fades(b, d, fps, cuts)
    bounds = sorted([0.0] + [c / fps for c in cuts] + [f["end"] for f in fades if f["type"] == "fade_out"] + [dur])
    # a hard cut right after a fade-out to black is the same boundary; merge near duplicates
    merged = [bounds[0]]
    for t in bounds[1:]:
        if t - merged[-1] > 0.2: merged.append(t)
    if merged[-1] < dur - 0.2: merged.append(dur)
    lens = np.diff(merged)
    out = {
        "fps": fps, "duration_s": round(dur, 3),
        "hard_cuts_s": [round(c / fps, 3) for c in cuts],
        "fades": [{**f, "start": round(f["start"], 3), "end": round(f["end"], 3)} for f in fades],
        "shots": [{"n": k + 1, "start": round(merged[k], 3), "end": round(merged[k+1], 3), "len": round(float(lens[k]), 3)} for k in range(len(lens))],
        "rhythm": {
            "shot_count": int(len(lens)),
            "average_shot_length_s": round(float(lens.mean()), 3),
            "median_s": round(float(np.median(lens)), 3),
            "shortest_s": round(float(lens.min()), 3), "longest_s": round(float(lens.max()), 3),
            "spread_cv": round(float(lens.std() / lens.mean()), 3) if lens.mean() else None,
            "trend": ("speeding up" if len(lens) > 3 and np.polyfit(range(len(lens)), lens, 1)[0] < -0.05 * lens.mean()
                      else "slowing down" if len(lens) > 3 and np.polyfit(range(len(lens)), lens, 1)[0] > 0.05 * lens.mean()
                      else "no clear trend"),
        },
        "limits": ["Dissolves, wipes and whip-pans are not detected as boundaries.",
                   "A fast action inside one shot can be mistaken for a cut; a cut between two similar shots can be missed.",
                   "Check boundaries on stills before trusting the count (test T-boundary in the method)."],
    }
    json.dump(out, sys.stdout, indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
