# Issue #5 — Stage 1 Category C audit: motion graphics, animation and visual effects

**First-pass audit completed for 91/91 Category C names.** Not completion of all 390 Stage 1 names.

## Scope and limitations
- One baked video track from 0–21.8667s inside a 1080×1920 canvas; no separate native text/shape/overlay tracks in the Descript composition.
- Evidence: high-resolution screenshots at 2.428s, 7.283s, 16.994s; prior 20 uniform/boundary screenshots and 8 media-inspection frames.
- Continuous playback unavailable (`take_clip` returned `Forbidden`). In-shot animation, easing, interpolation and motion-dependent effects are marked unresolved/not assessable where stills cannot establish them.
- The white handwritten LOVE graphic is baked into the source video. Its exact authoring method cannot be inferred from the flattened output.

## Outcome counts
- unresolved: **10**
- not observed after adequate inspection: **49**
- not assessable from this clip: **21**
- observed and supported: **11**
- Total reviewed: **91/91**.

## Item-by-item findings
### 1. position/translation — UNRESOLVED

`"LO   VE"` sits at different horizontal/vertical placements across shots (`2.428s` mid-frame, `4.856s` top-left, `16.994s` lower-mid, `20.500s`–`21.513s` bottom), but continuous animated translation *within* a single shot cannot be confirmed without playback.

### 2. scale — UNRESOLVED

Letter size varies across shots, but active animated scaling within a shot is not assessable from stills alone.

### 3. rotation — NOT OBSERVED AFTER ADEQUATE INSPECTION

No animated rotation detected across held frames (`2.400s`–`3.288s`, `20.500s`–`21.513s`); slight slant of `"L"`, `"O"`, `"V"`, `"E"` looks inherent to the handwritten letterforms.

### 4. anchor/pivot — NOT ASSESSABLE FROM THIS CLIP

Cannot inspect authoring pivot points from a baked video render.

### 5. skew — NOT OBSERVED AFTER ADEQUATE INSPECTION

Letters show casual hand-drawn slant, not uniform geometric shear/skew animation.

### 6. perspective — NOT OBSERVED AFTER ADEQUATE INSPECTION

`"LOVE"` sits flat in 2D screen space in all inspected frames, with no 3D perspective tilt matching the pitch or players.

### 7. 2D/3D camera movement — NOT ASSESSABLE FROM THIS CLIP

No continuous playback; baked sports footage shows real-world camera perspective, not confirmed virtual 2D/3D camera rigging.

### 8. mask reveal — UNRESOLVED

At `7.283s` only `"L"` is visible while other shots show `"LO   VE"` / `"LOVE"`; without continuous playback, cannot verify whether letters appear via a mask reveal, cut-on, or per-letter layer pop.

### 9. matte reveal — NOT ASSESSABLE FROM THIS CLIP

Cannot distinguish matte-based authoring from other reveal methods in a baked render.

### 10. track matte — NOT ASSESSABLE FROM THIS CLIP

Not verifiable from flattened video output.

### 11. luma matte — NOT ASSESSABLE FROM THIS CLIP

Not verifiable from flattened video output.

### 12. alpha matte — NOT ASSESSABLE FROM THIS CLIP

Not verifiable from flattened video output.

### 13. clipping — NOT OBSERVED AFTER ADEQUATE INSPECTION

No clipped graphic/text masking artifacts observed in the high-res frames (`2.428s`, `7.283s`, `16.994s`).

### 14. wipe-on — UNRESOLVED

Progressive appearance of `"L"` (`7.283s`) vs. full `"LO   VE"` (`2.428s`, `16.994s`) could be a wipe-on, type-on, or discrete cut; continuous playback is needed.

### 15. draw-on — UNRESOLVED

Handwritten brush aesthetic makes draw-on a plausible method, but no partial mid-stroke letter appears in the sampled frames (even `"L"` at `7.283s` is complete).

### 16. stroke reveal — UNRESOLVED

Same as *draw-on*: no partial-stroke frame captured; *method unresolved*.

### 17. line reveal — NOT OBSERVED AFTER ADEQUATE INSPECTION

No standalone graphic lines reveal across the sampled frames.

### 18. shape reveal — NOT OBSERVED AFTER ADEQUATE INSPECTION

No geometric shape overlays reveal across the sampled frames.

### 19. kinetic typography — OBSERVED AND SUPPORTED

*(visible result identified / method unresolved)*  
    - **Timestamps**: `2.400s`–`3.288s`, `4.856s`, `7.283s`, `12.139s`, `15.5s`, `16.994s`, `20.500s`–`21.513s`.  
    - **Evidence**: White handwritten `"LOVE"` changes state/spacing/position across the montage (including partial `"L"` at `7.283s` and split `"LO   VE"` at `2.428s`/`16.994s`).  
    - **Inspection method**: High-res & uniform `screenshot` frames.  
    - **Recognition cue**: Expressive, temporally changing display typography integrated with the edit.  
    - **Nearest alternative**: Static *title* — rejected because the word splits, repositions, and appears progressively (`"L"` at `7.283s`).  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Reinforces the emotional theme visually alongside the highlights.

### 20. type-on — OBSERVED AND SUPPORTED

*(visible result identified / method unresolved)*  
    - **Timestamps**: `7.283s` (`"L"` only) vs. `2.428s`/`16.994s` (`"LO   VE"`).  
    - **Evidence**: Single complete letter `"L"` appears alone on screen at `7.283s`.  
    - **Inspection method**: High-res `screenshot` @ `7.283s`.  
    - **Recognition cue**: Sequential/partial letter-by-letter display of a complete word.  
    - **Nearest alternative**: *stroke reveal* — `"L"` is already fully formed, not half-drawn.  
    - **Confidence**: Medium.  
    - **Possible function** *(interpretive)*: Creates anticipation/rhythm around the word `"LOVE"`.

### 21. character/word/line animation — OBSERVED AND SUPPORTED

*(character-level progression; visible result identified / method unresolved)*  
    - **Timestamps**: `7.283s` (`"L"`) and `2.428s`/`16.994s` (split `"LO"` / `"VE"`).  
    - **Evidence**: Individual characters appear/space independently rather than as one fixed line.  
    - **Inspection method**: High-res `screenshot` inspection.  
    - **Confidence**: Medium-high.  
    - **Possible function** *(interpretive)*: Integrates the word organically around the players' faces and bodies.

### 22. tracking animation — UNRESOLVED

Spacing between `"L"`, `"O"`, `"V"`, `"E"` clearly varies across shots (tight `"LOVE"` vs. wide split `"LO   VE"`), but continuous animated tracking within a shot cannot be verified without playback.

### 23. text morph — NOT OBSERVED AFTER ADEQUATE INSPECTION

No letterform morphing between shapes/words observed across all 28 frames.

### 24. text displacement — NOT OBSERVED AFTER ADEQUATE INSPECTION

Edges of `"LO   VE"` at `2.428s` and `16.994s` are smooth/clean with soft glow, showing no ripple/turbulent displacement.

### 25. text masking — NOT OBSERVED AFTER ADEQUATE INSPECTION

No video/image fill masked *inside* the `"LOVE"` letterforms; letters are solid white.

### 26. title build — OBSERVED AND SUPPORTED

*(progressive word build)*  
    - **Timestamps**: `7.283s` (`"L"`) and subsequent full `"LOVE"` appearances.  
    - **Evidence**: Word builds from `"L"` to full `"LOVE"` with changing placement.  
    - **Confidence**: Medium.  
    - **Possible function** *(interpretive)*: Keeps the recurring motif engaging across clips.

### 27. lower-third animation — NOT OBSERVED AFTER ADEQUATE INSPECTION

No name/title lower-third banner appears anywhere in the video.

### 28. shape morph — NOT OBSERVED AFTER ADEQUATE INSPECTION

No geometric shape overlays present.

### 29. path animation — NOT OBSERVED AFTER ADEQUATE INSPECTION

No visible animated vector paths.

### 30. trim paths — NOT ASSESSABLE FROM THIS CLIP

Production-side vector technique; cannot be inferred from flattened video.

### 31. stroke animation — UNRESOLVED

Cannot verify whether the brush-like `"LOVE"` letters animate via stroke reveal without continuous playback.

### 32. shape repeater — NOT OBSERVED AFTER ADEQUATE INSPECTION

No repeated geometric pattern arrays.

### 33. booleans — NOT OBSERVED AFTER ADEQUATE INSPECTION

No boolean shape operations visible.

### 34. procedural patterns — NOT OBSERVED AFTER ADEQUATE INSPECTION

No generated grids, noise fields, or geometric textures visible.

### 35. geometric transitions — NOT OBSERVED AFTER ADEQUATE INSPECTION

No shape/geometric wipe or card transitions observed.

### 36. keying — NOT OBSERVED AFTER ADEQUATE INSPECTION

No chroma/luma-keyed foreground cutouts or spill artifacts observed.

### 37. rotoscoping — NOT OBSERVED AFTER ADEQUATE INSPECTION

`"LOVE"` sits *on top of* Ronaldo's neck/face (`2.428s`, `16.994s`) rather than behind a rotoscoped player cutout.

### 38. matte painting — NOT OBSERVED AFTER ADEQUATE INSPECTION

All backgrounds are authentic live-action stadium footage.

### 39. compositing — OBSERVED AND SUPPORTED

*(2D text overlay composited over live action)*  
    - **Timestamps**: `2.400s`–`3.288s`, `4.856s`, `7.283s`, `12.139s`, `15.5s`, `16.994s`, `20.500s`–`21.513s`.  
    - **Evidence**: White glowing `"LOVE"` graphic layered cleanly over live-action soccer clips (plus baked vertical framing inside the `1080×1920` black letterbox canvas).  
    - **Inspection method**: High-res `screenshot` & layout report.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Unifies disparate clips with a single visual theme.

### 40. blending modes — UNRESOLVED

The white `"LOVE"` text reads opaque white with a soft outer halo; could be standard Normal blend + glow/blur or Screen/Add (*visible result identified / method unresolved*).

### 41. opacity animation — OBSERVED AND SUPPORTED

*(terminal fade-out at `21.513s`→`21.850s`)*  
    - **Timestamps**: `21.513s` → `21.850s`.  
    - **Evidence**: Entire frame (picture + `"L O V E"`) dims substantially toward black.  
    - **Inspection method**: Targeted `screenshot` strip (`20.500s`–`21.850s`).  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Smooth closing transition.

### 42. light wrap — NOT OBSERVED AFTER ADEQUATE INSPECTION

No background color bleed wrapped around keyed/rotoscoped edges.

### 43. glow — OBSERVED AND SUPPORTED

*(visible result identified / method unresolved)*  
    - **Timestamps**: `2.428s`, `7.283s`, `16.994s` (and other `"LOVE"` frames).  
    - **Evidence**: Distinct soft white luminous halo extending evenly around every stroke of `"L"`, `"O"`, `"V"`, `"E"`, clearly visible against dark hair, red jersey, and shadowed skin at `detail: "high"`.  
    - **Inspection method**: High-res `screenshot` @ `2.428s`, `7.283s`, `16.994s`.  
    - **Nearest alternative**: *halation* — rejected because the halo is centered evenly on the pure-white graphic text, not on bright highlights across the camera footage.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Gives the text dreamy softness and improves legibility over busy backgrounds.

### 44. bloom — NOT OBSERVED AFTER ADEQUATE INSPECTION

Highlights in the stadium roof (`2.428s`) show mild natural camera exposure, not stylized post-process full-frame bloom.

### 45. lens flare — NOT OBSERVED AFTER ADEQUATE INSPECTION

No optical/synthetic lens flare streaks or orbs appear.

### 46. chromatic aberration — NOT OBSERVED AFTER ADEQUATE INSPECTION

No visible RGB color fringing around high-contrast edges at `detail: "high"`.

### 47. vignette — NOT OBSERVED AFTER ADEQUATE INSPECTION

Corners of the active `972×1080` picture frame show no consistent artificial edge darkening.

### 48. grain — NOT OBSERVED AFTER ADEQUATE INSPECTION

High-res frames show standard compressed video softness rather than added stylized film grain.

### 49. halation — NOT OBSERVED AFTER ADEQUATE INSPECTION

No red/orange film-style halation around highlights; the white halo on `"LOVE"` is a digital *glow*.

### 50. blur — OBSERVED AND SUPPORTED

*(optical/depth defocus and motion blur; no added transition blur confirmed)*  
    - **Timestamps**: `0.000s`, `6.5s`, `9.5s`–`12.139s`, `12.5s`, `16.994s`, `18.5s`.  
    - **Evidence**: Shallow DOF background blur and directional motion blur on moving shots.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Keeps focus on players' faces and expressions.

### 51. distortion — NOT OBSERVED AFTER ADEQUATE INSPECTION

No stylized warping/wave/lens distortion applied.

### 52. displacement — NOT OBSERVED AFTER ADEQUATE INSPECTION

No displacement-map warping visible.

### 53. glitch — NOT OBSERVED AFTER ADEQUATE INSPECTION

No RGB-split, scanline, or digital glitch artifacts observed.

### 54. particle system — NOT OBSERVED AFTER ADEQUATE INSPECTION

No sparks, dust, confetti, or simulated particles visible.

### 55. emitter — NOT OBSERVED AFTER ADEQUATE INSPECTION

No particle emitter elements visible.

### 56. turbulence — NOT OBSERVED AFTER ADEQUATE INSPECTION

No turbulent noise motion/distortion visible.

### 57. trails — NOT OBSERVED AFTER ADEQUATE INSPECTION

No motion trails/echoes behind players or text.

### 58. fluid/smoke/fire simulation — NOT OBSERVED AFTER ADEQUATE INSPECTION

No simulated fluid, smoke, or fire present.

### 59. debris — NOT OBSERVED AFTER ADEQUATE INSPECTION

No debris/shatter elements present.

### 60. sparks — NOT OBSERVED AFTER ADEQUATE INSPECTION

No sparks present.

### 61. cloth — NOT OBSERVED AFTER ADEQUATE INSPECTION

Real soccer jerseys only; no CGI cloth simulation.

### 62. rigid-body dynamics — NOT OBSERVED AFTER ADEQUATE INSPECTION

No simulated rigid-body objects.

### 63. motion blur — OBSERVED AND SUPPORTED

*(in-camera/source footage; production method unresolved)*  
    - **Timestamps**: `0.000s`, `12.5s`, `14.567s`.  
    - **Evidence**: Directional smear on moving players and stadium backgrounds during action.  
    - **Inspection method**: `screenshot` & `inspect_media` frames.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Conveys kinetic speed and live sports energy.

### 64. frame blending — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback or dense consecutive frames to inspect inter-frame ghosting.

### 65. optical flow — NOT ASSESSABLE FROM THIS CLIP

Requires consecutive frame inspection during slow motion.

### 66. frame interpolation — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback/frame-stepping.

### 67. strobing — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback to detect rapid flickering.

### 68. posterization — NOT OBSERVED AFTER ADEQUATE INSPECTION

Skin tones and blurred backgrounds show smooth gradations (aside from minor compression), not stepped color banding.

### 69. pixel sorting — NOT OBSERVED AFTER ADEQUATE INSPECTION

No pixel-sorting streaks visible.

### 70. parallax — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback to assess multi-plane differential motion.

### 71. depth map — NOT ASSESSABLE FROM THIS CLIP

Cannot be inferred from flattened video.

### 72. projection mapping — NOT OBSERVED AFTER ADEQUATE INSPECTION

No projected textures onto 3D geometry visible.

### 73. camera projection — NOT OBSERVED AFTER ADEQUATE INSPECTION

No 2.5D camera-projected still environments visible.

### 74. 2.5D layers — NOT OBSERVED AFTER ADEQUATE INSPECTION

Text sits flat on a single 2D overlay plane; no layered parallax cards observed.

### 75. volumetrics — NOT OBSERVED AFTER ADEQUATE INSPECTION

No volumetric light shafts/fog rays visible.

### 76. reflections — NOT OBSERVED AFTER ADEQUATE INSPECTION

No stylized/added reflective surfaces or mirror effects.

### 77. refractions — NOT OBSERVED AFTER ADEQUATE INSPECTION

No glass/water refraction VFX.

### 78. shadows — NOT OBSERVED AFTER ADEQUATE INSPECTION

The `"LOVE"` text has a bright outer *glow*, not a dark drop shadow.

### 79. environment lighting — NOT OBSERVED AFTER ADEQUATE INSPECTION

Only real-world stadium lighting appears; no synthetic relighting/CG lighting integration.

### 80. anticipation — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback of graphic/text motion.

### 81. follow-through — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback of graphic/text motion.

### 82. overlap — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback of graphic/text motion.

### 83. squash and stretch — NOT OBSERVED AFTER ADEQUATE INSPECTION

Text letterforms keep consistent proportions across shots.

### 84. easing — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback to evaluate acceleration/deceleration curves.

### 85. overshoot — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback.

### 86. settle — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback.

### 87. secondary action — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback.

### 88. arcs — NOT ASSESSABLE FROM THIS CLIP

Requires continuous playback.

### 89. staging — OBSERVED AND SUPPORTED

*(graphic placement around subjects)*  
    - **Timestamps**: `2.428s`, `4.856s`, `7.283s`, `12.139s`, `15.5s`, `16.994s`, `20.500s`–`21.513s`.  
    - **Evidence**: `"LOVE"` is intentionally split/positioned into open space around heads and necks (e.g., `"LO"` left of neck, `"VE"` right of neck at `2.428s`; `"L"` left of Messi at `7.283s`) so key facial features stay unobstructed.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Maintains clear readability and keeps focus on player faces.

### 90. timing — UNRESOLVED

Macro hold timings are confirmed (`2.400s`–`3.288s`, `20.500s`–`21.513s`), but exact per-letter animation timing cannot be determined without continuous playback.

### 91. spacing — OBSERVED AND SUPPORTED

*(spatial kerning/layout)*  
    - **Timestamps**: `2.428s`, `16.994s` (`"LO   VE"` wide center gap) vs. `20.500s`–`21.513s` (`"L O V E"` distributed evenly across lower frame).  
    - **Evidence**: Intentional spatial spacing between characters adapts to each composition.  
    - **Confidence**: High.  
    - **Possible function** *(interpretive)*: Adapts the word cleanly to each shot's focal geometry.

## Key distinction
The visible LOVE typography changes placement/spacing and appears progressively in sampled frames. That supports visible kinetic typography/type-on/title-build results, but does not prove a mask, matte, stroke-path, tracking keyframe, or a particular compositing blend mode. Glow is visible; its exact implementation remains unknown.
