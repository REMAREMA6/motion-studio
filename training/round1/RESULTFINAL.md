# Final consolidated run (196 names, all old clips replayed)

Overall: **67.9%** (about 882/1300 test clips). Valid-label rate 99.8%. Training 169.4 min, evaluation 13.4 min, Kaggle free GPU (T4). Started from the round 4 adapter, 1 epoch, all training clips of rounds 1-4 used (no sampling). Round 4 was 57.6%.

| Names from | Count | Average accuracy | At 100% | At 0% | Round 4 average |
|---|---|---|---|---|---|
| Round 1 | 50 | 67.3% | 19 | 8 | 52.4% |
| Round 2 | 50 | 64.7% | 18 | 9 | 53.6% |
| Round 3 | 50 | 69.9% | 18 | 5 | 52.6% |
| Round 4 | 46 | 70.0% | 19 | 6 | 72.4% |

Forgetting is fixed: old names rose by about 12-17 points and new names stayed about the same. Names at 0%: 28 of 196 (was 48): speed and time effects (boomerang, freeze frame, reverse motion, speed ramp and variants, speed up, stutter edit, step printing, frame skipping/blending, optical-flow interpolation, slow-fast-slow, time displacement, ultra slow motion), some tone looks (S-curve, black point, white point, soft focus, bloom), and "none".

Top confusions: sharpen -> clarity (6), low-key -> chiaroscuro (4), time displacement -> halation (4).
