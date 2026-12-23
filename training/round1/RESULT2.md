# Round 2 result

Model: Qwen3-VL-2B + LoRA (continued from round 1), trained on the 50 new round-2 names (1,885 clips) plus 600 replayed round-1 clips, 1 epoch, 53 min on a free Colab T4. Tested on held-out footage: 462 new-name clips and 487 round-1 clips (949 total).

| | accuracy |
|---|---|
| All 100 names | **61.2%** (581/949) |
| 50 new names (round 2) | **65.8%** |
| 50 old names (round 1) | **56.9%** (was 68.0% after round 1) |

Valid label rate 99.9%. 14 of the 50 new names are at 100%.

Reading: the new names were learned, but the old ones lost about 11 points (forgetting). Time-based effects are the weakest: boomerang, ultra slow motion, frame skipping, stutter edit and speed up are all at or near 0%. The model reads 48 frames at 160x96 with frames merged in pairs, so small timing differences between frames are probably lost. Most frequent confusions: frame skipping -> lens distortion (5), glow -> lens flare (4), glow -> bleach bypass (4), S-curve -> high contrast (4), ultra slow motion -> lens distortion (4), jump cut -> speed up (4).

## New names (round 2)
| name | accuracy |
|---|---|
| boomerang | 0% |
| ultra slow motion | 0% |
| frame skipping | 0% |
| stutter edit | 0% |
| bloom | 0% |
| interlacing artefacts | 0% |
| solarize | 0% |
| soft focus | 0% |
| faded look | 10% |
| dust and scratches | 10% |
| speed up | 12% |
| wobble | 20% |
| scanlines | 40% |
| CRT effect | 50% |
| glitch | 50% |
| step printing | 50% |
| lens flare | 60% |
| lap dissolve | 60% |
| matte look | 70% |
| anamorphic flare | 70% |
| whip zoom | 70% |
| slide edit | 80% |
| lens distortion | 80% |
| black bars | 80% |
| monochrome | 88% |
| bleach bypass | 88% |
| flip transition | 90% |
| fisheye lens | 90% |
| double exposure | 90% |
| shine sweep | 90% |
| iris | 90% |
| cross processing | 90% |
| selective focus | 90% |
| blurred background fill | 90% |
| VHS effect | 90% |
| spotlight | 90% |
| barn door wipe | 100% |
| iris in | 100% |
| split-screen montage | 100% |
| tile effect | 100% |
| film burn | 100% |
| threshold | 100% |
| zoom blur | 100% |
| tritone | 100% |
| 360-degree rotation | 100% |
| colour flash | 100% |
| TV static | 100% |
| iris out | 100% |
| radial wipe | 100% |
| halftone | 100% |

## Old names (round 1)
| name | accuracy |
|---|---|
| jump cut | 0% |
| S-curve | 0% |
| speed ramp | 0% |
| sharpen | 0% |
| white point | 0% |
| freeze frame | 0% |
| black point | 0% |
| none | 0% |
| punch-in | 0% |
| canted frame | 0% |
| saturation | 10% |
| glow | 10% |
| creeping zoom | 10% |
| motion trails | 12% |
| reverse motion | 20% |
| vignette | 20% |
| high contrast | 22% |
| black and white | 30% |
| chromatic aberration | 40% |
| tint | 40% |
| desaturation | 40% |
| zoom pulse | 50% |
| overexposure | 60% |
| dip to white | 70% |
| 9:16 vertical | 70% |
| mirror effect | 70% |
| teal and orange | 70% |
| posterization | 80% |
| letterbox | 80% |
| invert | 80% |
| underexposure | 80% |
| grain | 90% |
| flash frame | 90% |
| screen shake | 90% |
| rotation | 90% |
| gaussian blur | 90% |
| sepia | 90% |
| light leak | 90% |
| wipe-on | 90% |
| directional blur | 100% |
| fade to white | 100% |
| position/translation | 100% |
| fade-in | 100% |
| fade-out | 100% |
| duotone | 100% |
| strobe | 100% |
| whip-pan transition | 100% |
| dip to colour | 100% |
| mosaic | 100% |
| scale | 100% |
