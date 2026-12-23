# Round 1 result: 50 names, held-out footage

Model: Qwen3-VL-2B-Instruct + LoRA (r=16), fp16 on a free Colab T4. Input: the whole 3 s clip (48 frames, 160x96). Output: the effect name.
Training: 1,963 synthetic clips (40 per name) made from 39 training source clips, 1.5 epochs, 2,944 samples, 63.8 min (1.3 s per sample).
Test: 487 clips (about 10 per name) made from 13 *different* source clips with different seeds. Exact match on the name.

**Accuracy: 68.0% (331 of 487). Chance is 2%. 100% of answers were valid names from the list.**

- 23 of 50 names at 100%, 29 at 80% or more, 11 at 20% or less.
- Weak names: black point, S-curve, punch-in, "none", saturation, sharpen, freeze frame (all 0%), canted frame, speed ramp, jump cut (10-11%).
- Top confusions: S-curve -> high contrast (5), saturation -> creeping zoom (4), 9:16 vertical -> directional blur (3), jump cut -> speed ramp (3), sharpen -> S-curve (3), white point -> underexposure (3), canted frame -> freeze frame (3).
- The "none" class (clip with no effect) scored 0%: the model always names some effect. Needs more negatives and harder ones.
- Caveats: data is synthetic (programmatic labels), test footage is the same 52-clip pool split by source, 160x96 hides fine detail (sharpen, grain), no sound.

## Per name (test accuracy)
| name | accuracy |
|---|---|
| chromatic aberration | 1.00 |
| dip to colour | 1.00 |
| dip to white | 1.00 |
| directional blur | 1.00 |
| duotone | 1.00 |
| fade to white | 1.00 |
| fade-in | 1.00 |
| fade-out | 1.00 |
| flash frame | 1.00 |
| gaussian blur | 1.00 |
| grain | 1.00 |
| invert | 1.00 |
| letterbox | 1.00 |
| mirror effect | 1.00 |
| mosaic | 1.00 |
| position/translation | 1.00 |
| scale | 1.00 |
| screen shake | 1.00 |
| sepia | 1.00 |
| strobe | 1.00 |
| teal and orange | 1.00 |
| whip-pan transition | 1.00 |
| wipe-on | 1.00 |
| light leak | 0.90 |
| overexposure | 0.90 |
| rotation | 0.90 |
| posterization | 0.80 |
| underexposure | 0.80 |
| zoom pulse | 0.80 |
| high contrast | 0.78 |
| 9:16 vertical | 0.60 |
| desaturation | 0.60 |
| vignette | 0.60 |
| black and white | 0.40 |
| creeping zoom | 0.40 |
| tint | 0.40 |
| motion trails | 0.38 |
| glow | 0.30 |
| reverse motion | 0.30 |
| white point | 0.20 |
| jump cut | 0.11 |
| canted frame | 0.10 |
| speed ramp | 0.10 |
| S-curve | 0.00 |
| black point | 0.00 |
| freeze frame | 0.00 |
| none | 0.00 |
| punch-in | 0.00 |
| saturation | 0.00 |
| sharpen | 0.00 |
