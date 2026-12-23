"""Collect free, varied footage on GitHub Actions: download, cut into clean single-shot clips,
make a first|last-frame contact sheet for checking, pack into tar shards, upload to Sanity.
Sources: Tears of Steel (CC-BY 4.0), Internet Archive NASA Ultra High Definition (Public Domain Mark),
Wikimedia Commons videos marked CC0 or public domain."""
import glob, json, os, subprocess, sys, tarfile, time, urllib.parse, urllib.request
import cv2
import numpy as np

W = "work"; os.makedirs(W + "/raw", exist_ok=True); os.makedirs(W + "/src", exist_ok=True); os.makedirs(W + "/clips", exist_ok=True)
UA = "motion-studio-footage/1.0 (research dataset; contact via GitHub REMAREMA6)"
MIN_WIN, MAX_CLIP, PER_SRC, GAP = 4.4, 6.0, 12, 20.0  # clips from one source start at least GAP s apart

def jget(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as f:
        return json.load(f)

def download(url, dst):
    r = subprocess.run(["curl", "-sL", "-m", "900", "--retry", "3", "-A", UA, "-o", dst, url])
    return r.returncode == 0 and os.path.getsize(dst) > 100000

# ---------------- source list
sources = []  # dict(id, url, licence, author, title)
sources.append(dict(id="tos", url="https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov",
                    licence="CC-BY 4.0", author="Blender Foundation (Tears of Steel)", title="Tears of Steel"))
try:
    d = jget("https://archive.org/metadata/NASA-Ultra-High-Definition")
    files = [f for f in d["files"] if f["name"].lower().endswith(".mp4") and 5e6 < int(f.get("size", 0)) < 4e8]
    seen = set(); picked = []
    for f in sorted(files, key=lambda f: -int(f["size"])):
        key = f["name"].split("_")[0].lower()  # the same video is often listed in several encodings
        if key not in seen: seen.add(key); picked.append(f)
    for i, f in enumerate(picked[:6]):
        sources.append(dict(id=f"nasa{i}", url="https://archive.org/download/NASA-Ultra-High-Definition/" + urllib.parse.quote(f["name"]),
                            licence="Public Domain Mark 1.0", author="NASA", title=f["name"]))
except Exception as e:
    print("NASA list failed:", e)
try:
    q = urllib.parse.urlencode({"q": "collection:prelinger AND mediatype:movies AND format:MPEG4", "fl[]": ["identifier", "title", "licenseurl"], "rows": 60, "sort[]": "downloads desc", "output": "json"}, doseq=True)
    got = 0
    for x in jget("https://archive.org/advancedsearch.php?" + q)["response"]["docs"]:
        if got >= 8: break
        md = jget("https://archive.org/metadata/" + x["identifier"])
        fs = [f for f in md["files"] if f["name"].lower().endswith(".mp4") and 5e6 < int(f.get("size", 0)) < 3e8]
        if not fs: continue
        f = sorted(fs, key=lambda f: -int(f["size"]))[0]
        sources.append(dict(id=f"pre{got}", url=f"https://archive.org/download/{x['identifier']}/" + urllib.parse.quote(f["name"]),
                            licence="Public domain (Prelinger Archives)", author="Prelinger Archives", title=str(x.get("title", x["identifier"]))[:80]))
        got += 1
except Exception as e:
    print("Prelinger list failed:", e)
n = 0
for q in ["nature", "city timelapse", "ocean waves", "aerial view", "animals", "street", "mountains", "river", "forest", "traffic", "snow", "fire", "market", "train", "flowers", "birds", "sunset", "beach", "waterfall", "people walking"]:
    if n >= 10: break
    try:
        p = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": "filetype:video " + q, "gsrnamespace": 6, "gsrlimit": 50,
                                    "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist"})
        d = jget("https://commons.wikimedia.org/w/api.php?" + p); found = 0
        for pg in d.get("query", {}).get("pages", {}).values():
            ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {})
            lic = md.get("LicenseShortName", {}).get("value", "")
            if (lic.startswith("CC0") or lic.lower().startswith("public domain") or lic.startswith("PD")) and ii["size"] < 2.5e8 and ii["mime"] in ("video/webm", "video/mp4"):
                if any(s["url"] == ii["url"] for s in sources): continue
                sources.append(dict(id=f"wc{n}", url=ii["url"], licence=lic, author=md.get("Artist", {}).get("value", "")[:80], title=pg["title"]))
                n += 1; found += 1
                if found >= 2: break
    except Exception as e:
        print("commons query failed:", q, e)
    time.sleep(2)
print("sources:", len(sources))

# ---------------- cut detection (histogram jump + 2-frame dissolve + pixel jump), as in the pilot
def frames_small(path):
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", "fps=25,scale=96:54:flags=fast_bilinear", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(o, np.uint8); n = len(a) // (96 * 54 * 3)
    return a[:n * 96 * 54 * 3].reshape(n, 54 * 96, 3)

def windows(path):
    a = frames_small(path)
    q = (a // 32).astype(np.int32); idx = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
    h = np.stack([np.bincount(i, minlength=512) for i in idx]).astype(np.float32) / (54 * 96)
    d = np.abs(np.diff(h, axis=0)).sum(axis=1) / 2
    d2 = np.abs(h[2:] - h[:-2]).sum(axis=1) / 2
    cuts = [i + 1 for i in np.where(d > 0.30)[0]] + [i + 2 for i in np.where(d2 > 0.38)[0]]
    g = a.mean(axis=2).astype(np.float32); dp = np.abs(np.diff(g, axis=0)).mean(axis=1)
    for i in range(len(dp)):
        nb = np.concatenate([dp[max(0, i - 12):i], dp[i + 1:min(len(dp), i + 13)]])
        if len(nb) and dp[i] > max(9, 3.0 * np.median(nb)) and dp[i] > 1.8 * nb.max(): cuts.append(i + 1)
    m = []
    for c in sorted(set(cuts)):
        if not m or c - m[-1] > 3: m.append(c)
    t = [c / 25 for c in m]; dur = len(h) / 25
    b = [0] + t + [dur]
    return [(x + 0.3, y - 0.3) for x, y in zip(b[:-1], b[1:]) if y - x - 0.6 >= MIN_WIN], dur

# ---------------- quality gate: no black/white/title-card frames, no hidden cut between first and last frame
def grab(path, t):
    cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read(); cap.release()
    return f if ok else None

def good(path, L):
    fr = [grab(path, t) for t in (0.1, L / 2, L - 0.2)]
    if any(f is None for f in fr): return False
    for f in fr:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if g.mean() < 28 or g.mean() > 222 or g.std() < 14: return False   # black, white or flat frame (title cards, leaders)
    def hist(f):
        h = cv2.calcHist([cv2.resize(f, (96, 54))], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).flatten(); return h / h.sum()
    a, b = hist(fr[0]), hist(fr[2])
    return float(np.minimum(a, b).sum()) >= 0.35                              # first and last frame must still look like one scene

# ---------------- download, transcode, cut
manifest = []
import traceback
def process(s):
        raw = f"{W}/raw/{s['id']}.bin"
        if not download(s["url"], raw):
            print("download failed:", s["id"], s["url"]); return
        src = f"{W}/src/{s['id']}.mp4"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "20", "-t", "520", "-i", raw, "-vf", "scale=640:360:force_original_aspect_ratio=increase,crop=640:360,fps=24",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "64k", "-ac", "2", src], capture_output=True, text=True)
        os.remove(raw)
        if r.returncode != 0 or not os.path.exists(src):
            print("transcode failed:", s["id"], r.stderr[-200:]); return
        wins, dur = windows(src)
        chunks = []
        for a, b in wins:
            t = a
            while b - t >= MIN_WIN:
                L = min(MAX_CLIP, b - t); chunks.append((round(t, 2), round(L, 2))); t += L
        spread = []
        for t_, L_ in chunks:  # variety: neighbouring clips of one shot look alike, so keep them GAP seconds apart
            if not spread or t_ - spread[-1][0] >= GAP: spread.append((t_, L_))
        if len(spread) > PER_SRC:
            spread = [spread[int(i * len(spread) / PER_SRC)] for i in range(PER_SRC)]
        chunks = spread
        print(s["id"], "dur", round(dur), "windows", len(wins), "clips", len(chunks))
        for t, L in chunks:
            name = f"{s['id']}_{int(t * 100):06d}.mp4"
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-t", str(L), "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "64k", f"{W}/clips/{name}"], capture_output=True)
            if r.returncode == 0 and good(f"{W}/clips/{name}", L):
                manifest.append(dict(file=name, source=s["id"], title=s["title"], licence=s["licence"], author=s["author"], url=s["url"], start=t, dur=L))
        os.remove(src)

for s in sources:
    try: process(s)
    except Exception:
        print("SOURCE FAILED:", s["id"], s["url"]); traceback.print_exc()
    sys.stdout.flush()
json.dump(manifest, open("training/footage/manifest.json", "w"), indent=1)
print("clips:", len(manifest), "seconds:", round(sum(m["dur"] for m in manifest)))

# ---------------- contact sheets: first | last frame of every clip
def frame_at(path, t):
    cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read(); cap.release()
    return cv2.resize(f, (160, 90)) if ok else np.zeros((90, 160, 3), np.uint8)
import shutil; shutil.rmtree("training/footage/sheets", ignore_errors=True); os.makedirs("training/footage/sheets", exist_ok=True)
PER = 60
for k in range(0, len(manifest), PER):
    part = manifest[k:k + PER]; rows = []
    for r0 in range(0, len(part), 3):
        cells = []
        for m in part[r0:r0 + 3]:
            p = f"{W}/clips/{m['file']}"
            pair = np.hstack([frame_at(p, 0.1), frame_at(p, m["dur"] - 0.2)])
            cv2.putText(pair, str(k + len(cells) + r0), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
            cells.append(np.pad(pair, ((0, 0), (0, 4), (0, 0))))
        while len(cells) < 3: cells.append(np.zeros((90, 324, 3), np.uint8))
        rows.append(np.hstack(cells))
    cv2.imwrite(f"training/footage/sheets/sheet_{k // PER + 1:02d}.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])

# ---------------- shards and Sanity upload
key = os.environ.get("SANITY_PROXY_KEY", "")
SVC, PROJ = "6dd754a6-f9c6-4681-8431-940de72443c5", "gjyaqzhk"
shards, cur, size, idx = [], [], 0, 1
def flush():
    global cur, size, idx
    if not cur: return
    name = f"footage_shard_{idx:03d}.tar"
    with tarfile.open(f"{W}/{name}", "w") as t:
        for m in cur: t.add(f"{W}/clips/{m['file']}", arcname=m["file"])
        mf = f"{W}/manifest_{idx:03d}.json"; json.dump(cur, open(mf, "w")); t.add(mf, arcname="manifest.json")
    shards.append((name, [m["file"] for m in cur])); cur = []; size = 0; idx += 1
for m in manifest:
    sz = os.path.getsize(f"{W}/clips/{m['file']}")
    if size + sz > 45e6: flush()
    cur.append(m); size += sz
flush()
report = ["# Footage collected", "", f"{len(manifest)} single-shot clips, {round(sum(m['dur'] for m in manifest))} s, 640x360, 24 fps", ""]
for name, files in shards:
    url = "(not uploaded)"
    if key:
        u = f"https://token-proxy-wb30.onrender.com/api/forward/{SVC}/{PROJ}.api.sanity.io/v2024-06-24/assets/files/production?filename={name}"
        r = subprocess.run(["curl", "-s", "-m", "300", "-X", "POST", u, "-H", f"Authorization: Bearer {key}", "-H", "x-token-proxy-transfer: stream",
                            "-H", "Content-Type: application/x-tar", "--data-binary", f"@{W}/{name}"], capture_output=True, text=True)
        try: url = json.loads(r.stdout)["document"]["url"]
        except Exception: url = "UPLOAD FAILED: " + r.stdout[:150]
    report.append(f"- {name}: {len(files)} clips, {os.path.getsize(W + '/' + name) / 1e6:.1f} MB  {url}")
report += ["", "## Sources and licences"]
for s in sources:
    n_ = sum(1 for m in manifest if m["source"] == s["id"])
    report.append(f"- {s['id']}: {n_} clips | {s['licence']} | {s['author']} | {s['title']}")
open("training/footage/FOOTAGE.md", "w").write("\n".join(report) + "\n")
print("\n".join(report))
