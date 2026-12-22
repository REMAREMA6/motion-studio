"""Run every Stage 3 skill script on a synthetic video whose answers are known, and check them.
Usage: python3 tests/test_stage3.py   (needs ffmpeg, tesseract, opencv, librosa)
"""
import json, subprocess, sys, os, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
td = tempfile.mkdtemp(); results = []
def run(*a):
    r = subprocess.run([sys.executable, "-I", *a], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"FAILED {a}\n{r.stderr}")
    return r.stdout
def check(name, ok, detail=""): results.append((name, ok, detail)); print(("PASS " if ok else "FAIL ") + name, detail)
run(os.path.join(root, "tests/make_test_video.py"), td)
v = f"{td}/test.mp4"; S = os.path.join(root, "skills")
c = json.loads(run(f"{S}/av-cuts-and-rhythm/scripts/cuts_rhythm.py", v)); open(f"{td}/cuts.json", "w").write(json.dumps(c))
truth = [2.0, 3.5, 4.5, 7.0, 8.2]
check("hard cuts found within 0.1 s", len(c["hard_cuts_s"]) == 5 and all(abs(a - b) <= 0.1 for a, b in zip(c["hard_cuts_s"], truth)), str(c["hard_cuts_s"]))
check("fade out found 7.6-8.2", len(c["fades"]) == 1 and c["fades"][0]["type"] == "fade_out" and abs(c["fades"][0]["start"] - 7.6) <= 0.15 and abs(c["fades"][0]["end"] - 8.2) <= 0.15, str(c["fades"]))
check("shot count 6", c["rhythm"]["shot_count"] == 6, str(c["rhythm"]["shot_count"]))
t = json.loads(run(f"{S}/av-time-treatment/scripts/time_treatment.py", v))
check("one freeze 5.5-7.0 after motion", len(t["freezes"]) == 1 and t["freezes"][0]["kind"] == "held_after_motion" and abs(t["freezes"][0]["start"] - 5.5) <= 0.1 and abs(t["freezes"][0]["end"] - 7.0) <= 0.1, str(t["freezes"]))
check("no slow-motion hint on a clean test", t["slow_motion_hints"] == [], str(t["slow_motion_hints"]))
sd = json.loads(run(f"{S}/av-sound-layers/scripts/sound_layers.py", v)); open(f"{td}/sound.json", "w").write(json.dumps(sd))
check("silence 5.5-7.0 found", len(sd["silence_spans"]) == 1 and abs(sd["silence_spans"][0]["start"] - 5.5) <= 0.1 and abs(sd["silence_spans"][0]["end"] - 7.0) <= 0.1, str(sd["silence_spans"]))
check("5 click onsets found", len(sd["onsets_s"]) == 5 and all(abs(a - b) <= 0.1 for a, b in zip(sd["onsets_s"], truth)), str(sd["onsets_s"]))
y = json.loads(run(f"{S}/av-picture-sound-sync/scripts/sync_check.py", f"{td}/cuts.json", f"{td}/sound.json"))
check("synced clicks: all cuts near onsets", y["onsets"]["fraction_of_cuts_near"] >= 0.99 and y["onsets"]["chance_p_at_least_this"] < 0.01, str(y["onsets"]))
sd2 = run(f"{S}/av-sound-layers/scripts/sound_layers.py", f"{td}/test_offsync.mp4"); open(f"{td}/sound2.json", "w").write(sd2)
y2 = json.loads(run(f"{S}/av-picture-sound-sync/scripts/sync_check.py", f"{td}/cuts.json", f"{td}/sound2.json"))
check("off-sync clicks: not better than chance", y2["onsets"]["chance_p_at_least_this"] > 0.05, str(y2["onsets"]))
f = json.loads(run(f"{S}/av-frame-measures/scripts/frame_measures.py", v, f"{td}/cuts.json"))
check("aspect 16:9 and no black bars", abs(f["aspect"] - 1.778) < 0.01 and f["picture_area_after_bar_crop"][:2] == [320, 180], str(f["picture_area_after_bar_crop"]))
check("text read in shot 1", any(w for w in f["shots"][0]["text_words"]), str(f["shots"][0]["text_words"]))
rep = "# Stage 3 test report\n\n" + "\n".join(f"- {'PASS' if ok else 'FAIL'}: {n} {('(' + d + ')') if d else ''}" for n, ok, d in results) + f"\n\n{sum(ok for _, ok, _ in results)} of {len(results)} passed.\n"
open(os.path.join(root, "tests/stage3-test-report.md"), "w").write(rep)
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
