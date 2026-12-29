#!/usr/bin/env python3
"""One Actions job of the round-1 data build.
usage: gen_job.py GROUP NGROUPS N_TRAIN N_TEST [FOOTAGE_DIR]
Takes every NGROUPS-th label (starting at GROUP) from labels.json, makes N_TRAIN clips per label from the TRAIN source clips and
N_TEST clips per label from the TEST source clips (different footage, different seeds), keeps only clips that passed their automatic
test, packs each split in a tar, uploads to Sanity (if SANITY_PROXY_KEY is set) and writes result_<GROUP>.json."""
import os, sys, json, glob, subprocess, tarfile, urllib.request, shutil, time

group, ngroups, ntrain, ntest = map(int, sys.argv[1:5])
HERE = os.path.dirname(os.path.abspath(__file__)); PILOT = os.path.join(HERE, "..", "pilot")
FOOT = "https://cdn.sanity.io/files/gjyaqzhk/production/860b31daf85a707ca12285487d0b2a8bdc2b8211.tar"
W = os.environ.get("WORK", "/tmp/r1"); os.makedirs(W, exist_ok=True)
src = sys.argv[5] if len(sys.argv) > 5 else os.path.join(W, "src")
if not os.path.isdir(src):
    os.makedirs(src); tf = os.path.join(W, "foot.tar")
    urllib.request.urlretrieve(FOOT, tf)
    with tarfile.open(tf) as t: t.extractall(src)
clips = sorted(glob.glob(os.path.join(src, "*.mp4")))
test_src = [c for i, c in enumerate(clips) if i % 4 == 3]; train_src = [c for c in clips if c not in test_src]
man = {m["file"]: m for m in json.load(open(os.path.join(src, "manifest.json")))}
def cuts(files, path):
    json.dump({os.path.basename(f): {"windows": [[0.0, round(man[os.path.basename(f)]["dur"] - 0.05, 2)]]} for f in files}, open(path, "w"))
cuts(train_src, f"{W}/cuts_train.json"); cuts(test_src, f"{W}/cuts_test.json")
RND = os.environ.get("ROUND", "round1")
labels = json.load(open(os.path.join(HERE, {"round1": "labels.json", "round2": "labels2.json", "round3": "labels3.json", "round4": "labels4.json", "round5": "labels5.json", "round6": "labels6.json", "round7": "labels7.json", "round8": "labels8.json", "round9": "labels9.json"}[RND])))[group::ngroups]
print("group", group, "labels", [l["name"] for l in labels], "train sources", len(train_src), "test sources", len(test_src), flush=True)

result = {"group": group, "names": [l["name"] for l in labels], "ntrain": ntrain, "ntest": ntest, "splits": {}}
key = os.environ.get("SANITY_PROXY_KEY", "")
for split, n, off, cf, sdir in (("train", ntrain, int(os.environ.get("TRAIN_OFF", 0)), f"{W}/cuts_train.json", train_src), ("test", ntest, int(os.environ.get("TEST_OFF", 5000)), f"{W}/cuts_test.json", test_src)):
    # the generators need the files next to each other: link the split's sources into one folder
    sd = f"{W}/src_{split}"; os.makedirs(sd, exist_ok=True)
    for f in sdir:
        d = os.path.join(sd, os.path.basename(f))
        if not os.path.exists(d): os.symlink(os.path.abspath(f), d)
    out = f"{W}/out_{split}"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    env = dict(os.environ, CUTS_FILE=cf, SEED_OFFSET=str(off))
    for mod in ("gen", "gen2", "gen3", "gen4", "gen5", "gen6", "gen7", "gen8", "gen9"):
        names = [l["name"] for l in labels if l["module"] == mod]
        if names:
            subprocess.run([sys.executable, os.path.join(PILOT, f"{mod}.py"), sd, out, str(n)] + names, env=env, check=True)
    rows = [json.loads(l) for l in open(f"{out}/manifest.jsonl")]
    keep = []
    for r in rows:
        if r["passed"] and r["file"]:
            r["file"] = os.path.relpath(r["file"], out); keep.append(r)
    tarp = f"{W}/{RND}_{split}_g{group}.tar"
    with tarfile.open(tarp, "w") as t:
        for r in keep: t.add(os.path.join(out, r["file"]), arcname=r["file"])
        mf = f"{W}/manifest_{split}_{group}.jsonl"; open(mf, "w").write("\n".join(json.dumps(r) for r in keep) + "\n"); t.add(mf, arcname="manifest.jsonl")
    per = {}
    for r in rows: per.setdefault(r["name"], [0, 0])[0 if r["passed"] else 1] += 1
    url = None
    if key:
        u = f"https://token-proxy-wb30.onrender.com/api/forward/6dd754a6-f9c6-4681-8431-940de72443c5/gjyaqzhk.api.sanity.io/v2024-06-24/assets/files/production?filename={os.path.basename(tarp)}"
        r = subprocess.run(["curl", "-s", "-m", "280", "-X", "POST", u, "-H", f"Authorization: Bearer {key}", "-H", "x-token-proxy-transfer: stream",
                            "-H", "Content-Type: application/x-tar", "--data-binary", f"@{tarp}"], capture_output=True, text=True)
        try: url = json.loads(r.stdout)["document"]["url"]
        except Exception: url = "UPLOAD FAILED: " + r.stdout[:200]
    result["splits"][split] = {"clips": len(keep), "mb": round(os.path.getsize(tarp) / 1e6, 1), "url": url, "pass_fail_per_name": per}
    print(split, result["splits"][split], flush=True)
json.dump(result, open(os.path.join(HERE, {"round1": f"result_{group}.json", "round2": f"result2_{group}.json", "round3": f"result3_{group}.json", "round4": f"result4_{group}.json", "round5": f"result5_{group}.json", "round6": f"result6_{group}.json", "round7": f"result7_{group}.json", "round8": f"result8_{group}.json", "round9": f"result9_{group}.json"}[RND]), "w"), indent=1)

