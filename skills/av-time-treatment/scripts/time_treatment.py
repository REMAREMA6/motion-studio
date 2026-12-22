#!/usr/bin/env python3
"""Find freezes (a held frame) and hold-heavy stretches (a hint of slow motion).
Usage: python3 -I time_treatment.py VIDEO > time.json
Stage 2 steps served: Pass 4 (time treatments). Freeze is reliable; slow motion is a HINT only (flag ?).
"""
import sys, json
import cv2, numpy as np

def main(path, freeze_tol=0.0006, min_freeze_s=0.25, window_s=1.0):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    prev = None; d = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        d.append(0.0 if prev is None else float(np.abs(g - prev).mean())); prev = g
    cap.release(); d = np.array(d); n = len(d)
    held = d < freeze_tol
    freezes = []; i = 0
    while i < n:
        if held[i]:
            j = i
            while j + 1 < n and held[j+1]: j += 1
            if (j - i + 1) / fps >= min_freeze_s:
                before = d[max(0, i - int(0.5 * fps)):i]
                moving_before = bool(len(before) and (before > 5 * freeze_tol).mean() > 0.6)
                freezes.append({"start": round((i - 1) / fps if i > 0 else 0.0, 3), "end": round((j + 1) / fps, 3),
                                "kind": "held_after_motion" if moving_before else "still_picture_or_static_source"})
            i = j
        i += 1
    w = max(2, int(window_s * fps)); hints = []
    for s in range(0, max(1, n - w), w):
        seg = d[s:s + w]
        ratio = float((seg < freeze_tol).mean())
        inside = any(s < f["end"] * fps and s + w > f["start"] * fps for f in freezes)
        if 0.25 <= ratio < 0.9 and not inside:
            hints.append({"start": round(s / fps, 2), "end": round((s + w) / fps, 2), "held_frame_ratio": round(ratio, 2)})
    json.dump({"fps": fps, "freezes": freezes,
               "slow_motion_hints": hints,
               "limits": ["A held_after_motion span is a true freeze. A still_picture_or_static_source span means the picture never moved before it (a title card, a photo, bars): that is a still, not a freeze.",
                          "Freeze needs the picture to be pixel-still; film grain or compression noise can hide a freeze (raise freeze_tol).",
                          "A held-frame ratio between 0.25 and 0.9 can mean slow motion made by repeating frames, or just a calm shot. Compare with the speed of motion inside the shot by eye.",
                          "Smooth slow motion (frame blending or interpolation) shows no held frames and is not detected here."]},
              sys.stdout, indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
