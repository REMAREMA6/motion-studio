# Round 5 result (246 names total)

Overall: **70.3%** (1405/2000 test clips, chance about 0.4%). Valid-label rate 98.3%. Training 210.8 min, evaluation 20.7 min on Kaggle (free GPU, T4). Started from the final consolidated adapter, 1 epoch, every clip of rounds 1-5 used. Previous run (196 names): 67.9%.

| Names from | Count | Average accuracy | At 100% | At 0% |
|---|---|---|---|---|
| Round 1 | 50 | 67.7% | 14 | 5 |
| Round 2 | 50 | 65.7% | 17 | 8 |
| Round 3 | 50 | 64.6% | 13 | 4 |
| Round 4 | 46 | 70.3% | 15 | 4 |
| Round 5 (new) | 50 | 77.1% | 14 | 2 |

Old names stayed where they were (about 65-70%) while 50 new names were added at 77.1%. No new forgetting. Names at 0%: 23 of 246, almost all time effects (boomerang, freeze frame, reverse motion, speed ramp and variants, speed up, slow motion, step printing, stutter edit, frame skipping/blending, optical-flow interpolation, time displacement, ultra slow motion, extended hold, near-freeze) plus black point, bloom, interlacing artefacts, ripple, soft light blend and "none".

Top confusions: black and white -> desaturation (5), barrel distortion -> lens distortion (5), tilt-shift lens -> selective focus (4), iris reveal -> rotate (4), low-key -> black point (4). Several are near-synonyms; they point to names that need merging or a sharper definition.

Round 5 data notes: ripple had only 19/40 train and 3/10 test clips pass the generator tests; extruded text and soft light blend were short by a few clips.
