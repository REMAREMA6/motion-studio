# Round 6 result (274 names total)

Overall: **73.8%** (1475/2000 test clips, chance about 0.4%). Valid-label rate 98.2%. Training 221.2 min, evaluation 19.8 min on Kaggle (free T4). Started from the round-5 adapter, 1 epoch, every clip of rounds 1-6 used. Previous run (246 names): 70.3%.

| Names from | Count | Average accuracy | At 100% | At 0% |
|---|---|---|---|---|
| Round 1 | 50 | 70.1% | 21 | 6 |
| Round 2 | 50 | 63.8% | 18 | 7 |
| Round 3 | 50 | 68.5% | 16 | 6 |
| Round 4 | 46 | 73.8% | 18 | 5 |
| Round 5 | 50 | 79.6% | 17 | 2 |
| Round 6 (new) | 28 | 90.5% | 20 | 1 |

New in round 6: keying and compositing (green screen, chroma key, luma key, background removal, alpha matte, booleans, nested composition, projection mapping), shapes (shape repeater, shape morph, geometric transitions, mask reveal), picture treatments (digital zoom, palette, depth map, refractions, swirl bokeh) and text (text morph, per-letter animation, tracking-out, end title, decode effect, glitch text, hand-drawn font, text displacement, random rotation, subtitle, lyric captions).

Data caveat: glitch text had 21 train / 3 test clips and mask reveal 23 / 8 that passed their generator tests.

27 names at 0%: S-curve, black point, bloom, boomerang, extended hold, frame blending, frame skipping, freeze frame, interlacing artefacts, jump cut, low-key, luma key, near-freeze, none, optical-flow interpolation, reverse motion, ripple, rolling shutter, slow motion, slow-fast-slow, soft light blend, speed ramp down, speed ramp up, speed up, stutter edit, time displacement, ultra slow motion. Most are time effects.

Top confusions: slide edit -> push transition (6), zoom blur -> radial blur (4), low-key -> chiaroscuro (4), optical-flow interpolation -> skew (4), S-curve -> crushed blacks (4), drop-in -> iris in (4), lap dissolve -> luma fade (4), cross processing -> split toning (4). Most are near-synonyms.

Adapter backup: see BACKUP.md (r6 row).
