# Round 8: time effects retrained (no new names)

Round 8 added no new names. It gave 18 time-effect names that scored 0% in round 7 about 200 fresh clips each (about 3,000 train clips) and trained on top of the round 7 adapter, with full replay of rounds 1-7.

Overall: 71.0% on 2000 test clips (round 7: 74.6%). Valid-label rate 98.25%. Training 314.4 min, evaluation 20.3 min.

| Name | r7 | r8 |
|---|---|---|
| boomerang | 0% | 85% |
| extended hold | 12% | 67% |
| speed ramp down | 0% | 58% |
| freeze frame | 0% | 28% |
| near-freeze | 0% | 22% |
| speed ramp up | 0% | 20% |
| stutter edit | 0% | 20% |
| none | 0% | 12% |
| speed up | 0% | 11% |
| slow-fast-slow | 0% | 8% |
| reverse motion | 0% | 7% |
| step printing | 0% | 7% |
| frame blending | 0% | 6% |
| frame skipping, optical-flow interpolation, slow motion, time displacement, ultra slow motion | 0% | 0% |

12 of the 17 names that were at 0% moved off 0% (extended hold rose from 12%). Five names still sit at 0% (speed-relative effects with no reference speed inside a 3 s clip). Overall accuracy fell 3.6 points: the extra time clips pulled predictions from other names.

Top confusions: speed ramp down->hue shift 5, frame blending->perspective 5, rolling shutter->glitch 5, speed ramp up->vignette 5, time displacement->hue shift 5.

Adapter backup: see BACKUP.md (r8 row).
