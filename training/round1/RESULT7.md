# Round 7 result (305 names total)

Overall: **74.6%** (2000 test clips sampled, valid-label rate 99.3%). Training 260.9 min, evaluation 20.5 min on Kaggle (free T4). Started from the round-6 adapter, 1 epoch, every clip of rounds 1-7 replayed. Previous run (274 names): 73.8%.

| Names from | Count | Average accuracy | At 100% | At 0% |
|---|---|---|---|---|
| Round 1 | 50 | 69.9% | 17 | 4 |
| Round 2 | 50 | 63.4% | 18 | 7 |
| Round 3 | 50 | 71.2% | 16 | 4 |
| Round 4 | 46 | 74.3% | 17 | 4 |
| Round 5 | 50 | 80.3% | 24 | 2 |
| Round 6 | 28 | 91.9% | 19 | 0 |
| Round 7 (new) | 31 | 67.8% | 9 | 1 |

Round 7 names: easing in/out/in-out, linear motion, bezier easing, overshoot, settle, spring animation, hold keyframe, arcs, scale and opacity animation, anticipation pop, slow drift, idle motion, trim paths, stroke animation, stroke reveal, write-on, handwriting animation, crawl, text tilt, marker font, brush font, text collage, typographic poster, tracked text, track matte, luma matte, matte reveal, banding.

Weak new names: easing out 0%, linear motion 14%, slow drift 17%, settle 20%, easing in 25%, marker font 25%, ease-in-out 29%. The motion-curve names look almost the same in a 3 s clip at 48 low-resolution frames, so the model mixes them up. Strong: trim paths, text tilt, text collage, typographic poster, track matte, luma matte, opacity animation, hold keyframe, handwriting animation (all 100%).

22 names at 0% (mostly time effects): black point, boomerang, easing out, frame blending, frame skipping, freeze frame, interlacing artefacts, near-freeze, none, optical-flow interpolation, reverse motion, ripple, slow motion, slow-fast-slow, soft light blend, speed ramp down, speed ramp up, speed up, step printing, stutter edit, time displacement, ultra slow motion.

Top confusions: rolling shutter -> glitch (6), tile effect -> duplicate layers (5), frame skipping -> vignette (4), barrel distortion -> vignette (4), slide edit -> push transition (4), multiple exposure -> double exposure (4), stutter edit -> halation (4), boomerang -> frame skipping (4).

Adapter backup: see BACKUP.md (r7 row).
