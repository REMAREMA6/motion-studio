# Pilot result (2026-12-23)

20 names plus a no-effect class, 5 clips each, made by `gen.py` on a 2-core machine.

- Names: none, fade-in, fade-out, dip to white, dip to colour, freeze frame, reverse motion, speed ramp, jump cut, vignette, grain, chromatic aberration, posterization, desaturation, letterbox, 9:16 vertical, glow, white-noise sweep, vinyl crackle, reverse cymbal.
- 98 of 100 clips passed their automatic check (failed: 1 jump cut, 1 chromatic aberration; failed clips are deleted).
- Speed: 1.94 s per clip on 2 cores. Size: 0.22 MB per clip (3 s, 448x252, 16 fps).
- Projection (estimate, not measured at scale): 100,000 clips = about 22 GB and about 54 core-hours, so about 3 hours across 20 parallel Actions jobs.
- Pilot shard (21.7 MB tar) is in the Sanity project Video Editing Rules: file id `file-1f2b6492a245b792ae1a0bcd493fd3eb194b6fd9-tar`.

## What the checking found

- Source clips contained hidden cuts of their own, which would give false labels. `cuts.py` now finds real cuts (histogram jump plus pixel jump) and `gen.py` only draws 3 s segments from single-shot windows.
- Several effects were too weak to see at first (vignette, glow, grain); strengths were raised until each was clearly visible in contact sheets I looked at myself.
- Sound names are checked by numbers only (rising brightness, build-up then abrupt end, click sparsity). Nobody has listened to them yet.
- Seeds are reproducible (same seed gives the same clip). The pilot shard was made before this fix for the three sound names, so those three cannot be rebuilt from their seeds.

## The real limit: base footage

Only about 110 s of single-shot footage exists in the 12 source clips used, and all of it is football. Scaling to 100,000 clips needs far more, and far more varied, single-shot footage (other sports, people, places, screen recordings), or the model will learn football instead of the effects.

## Rerun on real footage (52 clean clips, see training/footage/CLEAN.md)

20 names x 5 clips = 100 clips, all passed their automatic test after the change below. Shard on Sanity:
https://cdn.sanity.io/files/gjyaqzhk/production/8df4d03116c140527859b911d997b730d8aa9b63.tar (9.8 MB, with manifest.jsonl).

Finding: on the first pass only "jump cut" failed (4 of 5). On slow real scenes (ISS, Earth, talking heads) a cut with a short gap
shows no visible jump, so the automatic test correctly refused it. Fix: gen.py now retries a clip up to 4 times with a new
source window and seed before counting it as failed. Sources are passed as a folder plus cuts.json (cuts_clean52.json here:
one window per clip). I looked at a contact sheet of one clip per name: every effect is visible and correct.
Speed on 2 cores: about 0.9 s per clip (the earlier 1.94 s was on the long football clips).
