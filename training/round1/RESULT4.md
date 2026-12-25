# Round 4 result (196 names total, held-out footage)

Overall: **57.6%** (749/1300 test clips, chance about 0.5%). Valid-label rate 98.6%. Training 59.6 min, evaluation 13.8 min on Kaggle (free GPU, T4). Round 3 (150 names) was 54.6%.

Average accuracy per name, by the round the name was introduced:

| Names from | Count | Average accuracy | Names at 100% | Names at 0% | After round 3 |
|---|---|---|---|---|---|
| Round 1 | 50 | 52.4% | 15 | 16 | 45.5% |
| Round 2 | 50 | 53.6% | 13 | 16 | 46.5% |
| Round 3 | 50 | 52.6% | 12 | 14 | 70.0% (when new) |
| Round 4 (new) | 46 | 72.4% | 17 | 2 | - |

New names are learned well (72.4%). Forgetting continues: round 3 names fell from 70.0% to 52.6% in one round. Round 1 and 2 names recovered a little (45.5 -> 52.4 and 46.5 -> 53.6), because this round replayed more of them. Replaying a sample of old clips is not enough; a final run over all names together is needed.

Names at 0%: 48 of 196. They are mostly time-based effects (boomerang, freeze frame, jump cut, reverse motion, speed ramp and its variants, speed up, step printing, stutter edit, slow-fast-slow, ultra slow motion, wobble, frame skipping, frame blending, optical-flow interpolation) and subtle tone/colour looks (S-curve, black point, white point, clarity, saturation, sharpen, faded look, bleach bypass, high contrast, high-key), plus "none".

Top confusions: slide edit -> push transition (8), glow -> volumetric light (6), grain -> sensor noise (6), snap zoom -> anticipation (5), threshold -> silhouette (5).

Adapter backup: see `BACKUP.md`. Round 4 ran on Kaggle because Colab's free GPU quota ran out; the setup script used is `kaggle_setup_r4.py` (Sanity: https://cdn.sanity.io/files/gjyaqzhk/production/8bf2d6c143955d8549a71f701a3235e98928d056.py).
