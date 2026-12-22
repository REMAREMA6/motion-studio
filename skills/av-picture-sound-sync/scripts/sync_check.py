#!/usr/bin/env python3
"""Test whether cuts land on sound onsets or beats more often than chance.
Usage: python3 -I sync_check.py cuts.json sound.json > sync.json
Stage 2 steps served: Pass 7 (picture with sound). Output is evidence, not a verdict.
"""
import sys, json
import numpy as np

def frac_near(times, refs, tol):
    if not len(times) or not len(refs): return 0.0
    refs = np.array(refs)
    return float(np.mean([np.min(np.abs(refs - t)) <= tol for t in times]))

def main(cuts_path, sound_path, tol=0.08, trials=500, seed=1):
    cuts = json.load(open(cuts_path)); snd = json.load(open(sound_path))
    if not snd.get("has_audio"): json.dump({"has_audio": False}, sys.stdout); return
    times = sorted(cuts["hard_cuts_s"] + [f["end"] for f in cuts["fades"] if f["type"] == "fade_out"])
    dur = cuts["duration_s"]; rng = np.random.default_rng(seed); out = {"tolerance_s": tol, "cuts_tested": len(times)}
    for name, refs in (("onsets", snd["onsets_s"]), ("beats", snd["beats_s"])):
        obs = frac_near(times, refs, tol)
        base = [frac_near(rng.uniform(0, dur, len(times)), refs, tol) for _ in range(trials)]
        p = float(np.mean(np.array(base) >= obs)) if times else None
        out[name] = {"fraction_of_cuts_near": round(obs, 3), "chance_mean": round(float(np.mean(base)), 3),
                     "chance_p_at_least_this": round(p, 4) if p is not None else None}
    out["limits"] = ["With under about 8 cuts a result is weak evidence either way.",
                     "Many onsets make chance high; read the chance_mean beside the observed fraction.",
                     "Lead or lag (sound before or after the cut) is not measured; widen tolerance and compare."]
    json.dump(out, sys.stdout, indent=1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
