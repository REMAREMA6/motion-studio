"""Strict per-frame check of collected clips. Usage: verify.py CLIP_DIR MANIFEST_JSON  -> prints kept file names, writes keep.json.
Why: the collector's first cut detector misses slow dissolves (common in old films) and cuts in black-and-white footage."""
import glob, json, os, sys
import cv2, numpy as np

def read(p, size):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.resize(f, size, interpolation=cv2.INTER_AREA))
    cap.release(); return np.array(fr)

def strict(p):
    """frame-to-frame jump, low frame-to-frame correlation, dark/bright/flat (title-like) frames"""
    a = read(p, (160, 90))
    if len(a) < 60: return "short"
    g = a.mean(axis=3).astype(np.float32)
    d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    s = np.array([cv2.resize(x, (32, 18), interpolation=cv2.INTER_AREA) for x in g]).reshape(len(g), -1); s = s - s.mean(axis=1, keepdims=True)
    n = np.linalg.norm(s, axis=1) + 1e-6
    for i in range(len(d)):
        nb = np.concatenate([d[max(0, i - 8):i], d[i + 1:i + 9]])
        if d[i] > 8 and d[i] > 3.2 * (nb.max() if len(nb) else 0): return f"jump at {i / 24:.1f}s"
        if np.dot(s[i], s[i + 1]) / (n[i] * n[i + 1]) < 0.55: return f"correlation drop at {i / 24:.1f}s"
    if g.mean() < 28 or g.mean() > 222: return "too dark or bright"
    if np.mean([x.std() for x in g[::12]]) < 22: return "flat, title-like"
    return "ok"

def dissolve(p, lag=14):
    """compare frames 14 apart (0.6 s): a slow dissolve or cut makes some pair very different. Returns (min correlation, max blurred difference)"""
    a = read(p, (96, 54)); g = a.mean(axis=3).astype(np.float32)
    s = np.array([cv2.resize(x, (24, 14), interpolation=cv2.INTER_AREA) for x in g]).reshape(len(g), -1); s = s - s.mean(axis=1, keepdims=True)
    n = np.linalg.norm(s, axis=1) + 1e-6
    corr = [float(np.dot(s[i], s[i + lag]) / (n[i] * n[i + lag])) for i in range(len(s) - lag)]
    b = np.array([cv2.GaussianBlur(x, (0, 0), 3) for x in g])
    mad = [float(np.abs(b[i] - b[i + lag]).mean()) for i in range(len(b) - lag)]
    return min(corr), max(mad)

if __name__ == "__main__":
    clips, manifest = sys.argv[1], json.load(open(sys.argv[2]))
    keep = []
    for m in manifest:
        p = os.path.join(clips, m["file"])
        r = strict(p)
        if r != "ok": print("drop", m["file"], r); continue
        c, mad = dissolve(p)
        if c < 0.75 or mad > 14: print("drop", m["file"], f"dissolve/cut? corr={c:.2f} mad={mad:.1f}"); continue
        keep.append(m["file"])
    json.dump(keep, open("keep.json", "w"))
    print("kept", len(keep), "of", len(manifest))
