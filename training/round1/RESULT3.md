# Round 3 result (150 names total, held-out footage)

Overall: **54.6%** (710/1300 test clips, chance about 0.7%). Valid-label rate 99.8%. Training 54.5 min, evaluation 15.5 min on a free Colab T4.

Average accuracy per name, by the round the name was introduced:

| Names from | Count | Average accuracy | Names at 100% | Names at 0% | Accuracy when first trained |
|---|---|---|---|---|---|
| Round 1 | 50 | 45.5% | 8 | 17 | 68.0% |
| Round 2 | 50 | 46.5% | 11 | 18 | 65.8% |
| Round 3 (new) | 50 | 70.0% | 14 | 5 | - |

New names are learned well (70%), but each round makes the old names worse (round 1 names went 68.0% -> 56.9% -> 45.5%). This is forgetting: the model replays only a sample of old clips each round.

Names at 0%: 40 of 150. They are mostly time-based effects (boomerang, freeze frame, jump cut, reverse motion, speed ramp, speed up, step printing, stutter edit, slow-fast-slow, ultra slow motion, wobble), subtle tone/colour looks (S-curve, black point, white point, clarity, matte look, faded look, saturation, sharpen) and "none".

Top confusions: zoom pulse -> snap zoom (7), glow -> high-key (7), mirror effect -> mirrored fill (7), lap dissolve -> luma fade (7), S-curve -> high contrast (6), overexposure -> high-key (6), black bars -> 4:3 (6).

Adapter backup: see `BACKUP.md`.
