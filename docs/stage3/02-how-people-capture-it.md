# How people capture the elements we have no skill for

Issue 9, Stage 3. This answers one question: for the 837 element names with no skill yet, is there a known technical way to capture them, or is it always a person looking at the video?

**Answer: it is not always manual.** People have published methods, datasets and code for most groups. The truth is in three levels:

1. **Measure it.** A script can compute it from pixels or sound. No model needed.
2. **A trained model exists.** Researchers built a dataset and a model for it. We can run the model.
3. **Only judgment.** The element is about meaning. The best published tools are weak, so a person (or a video-watching model, then checked) must decide.

## What this document is, and is not

- I read search results, abstracts and project pages. **I ran none of these tools.** Every row below is a lead to test, not a result.
- Numbers quoted are the papers' own numbers on their own data, not ours.
- Where I could not confirm a detail (for example whether model weights are released), the row says so.
- This does not yet say how many of the 837 each row covers. That count comes after we run the tools.

## The groups

### 1. Shot size and camera angle (close-up, medium, wide, high angle, low angle ...)
Level 2, trained model.
- **MovieShots** dataset: 46K shots from 7K movie trailers, labelled with 5 scales and 4 movements. Paper: A Unified Framework for Shot Type Classification Based on Subject Centric Lens (ECCV 2020), model SGNet. Page: movienet.github.io/projects/eccv20shot.html
- **CineScale** dataset: about 792,000 frames labelled with 9 scale classes (extreme close-up to extreme long shot, plus foreground shot). Data in Brief 2021.
- A 2025 paper reports a fine-tuned DINOv2 reaching about 0.90 on MovieShots scale classification. It says earlier top methods were not open-sourced.
- **Limit:** the classes are 5 to 9 sizes. Names like cowboy shot, choker, over-the-hip, god's-eye are finer than any dataset I found.

### 2. Camera movement (pan, tilt, dolly, zoom, handheld, orbit, crane ...)
Levels 1 and 2.
- Classic way (level 1): estimate motion between frames (optical flow or MPEG motion vectors) and read pan, tilt and zoom from the pattern. Examples: CAMHID (motion histogram + SVM), Wang and Cheong taxonomy.
- **CameraBench** (2025): about 3,381 videos, taxonomy of about 50 motion primitives. Findings: geometry-based methods (structure-from-motion) are better at true camera path; MegaSAM about 50 AP, COLMAP about 27. Video-language models are better at meaning but weak at exact movement: GPT-4o about 36, Qwen2.5-VL-72B about 38. Fine-tuned Qwen2.5-VL-72B about 63. Static or rotation-only cameras break the geometry methods.
- **Takeaway:** a script can give pan/tilt/zoom amounts; dolly vs zoom vs crane needs a trained model or geometry tool. Not solved.

### 3. Transitions (dissolve, wipe, iris, whip pan, glitch, flash, light leak ...)
Levels 1 and 2.
- **TransNet V2** (open code): finds hard cuts and gradual transitions. F1 77.9 on ClipShots, 96.2 on BBC Planet Earth, 93.9 on RAI. Gives where a transition is, not its name.
- **AutoTransition** (ECCV 2022): 35K videos from editing-app templates, 93 transition classes (about 30 common: pull-in, mix, dissolve, black fade ...). A transition classifier is trained there. Code and links at github.com/acherstyx/AutoTransition.
- **MovieCuts** (ECCV 2022): 173,967 clips labelled with 10 cut types by professionals. github.com/PardoAlejo/MovieCuts. (I did not retrieve the 10 type names.)
- **Edit3K**: 6 types of editing components (effect, animation, transition, filter, sticker, text) with learned representations.
- **Takeaway:** timing is solved well; naming the exact transition works only for the classes in those datasets.

### 4. Match cuts and continuity (match cut, graphic match, match on action, eyeline match, 180-degree rule)
Level 2 for some.
- **Netflix, Match Cutting (2022):** about 20K labelled pairs for two kinds, character-framing matches and motion matches. Ranks candidate pairs by similarity.
- **Audio Match Cutting (2024):** finds matching audio transitions by sub-spectrogram similarity.
- **Limit:** eyeline, screen direction and the 180-degree rule: no dataset found. Needs a person.

### 5. Editing as a whole (cut types, shot speed, shot colour, transition, reasoning about edits)
Benchmark, level 2 to 3.
- **VEU-Bench** (CVPR 2025): 19 tasks over shot subject, colour, size, angle, location, type, motion, speed, transition and cut type. Scores out of 5: GPT-4o 2.64, Gemini-1.5-Pro 2.44, best open model 1.98, released Oscars-7B (fine-tuned from Qwen2-VL-7B) 2.54. Some models score below chance on shot speed.
- **Takeaway:** current video models are mid-level at editing analysis. This supports our rule: a watching model proposes, we check.

### 6. Speed and time (slow motion, speed ramp, time remap, frame interpolation)
Levels 1 and 2.
- **SpeedNet** (CVPR 2020): a network that says whether a clip is at normal, sped-up or slowed speed, over time. Not the same as motion size. Project page speednet-cvpr20.github.io.
- Frame-rate interpolation detectors exist in video forensics (detect added frames).
- Our own `av-time-treatment` skill already catches freezes and slow-motion hints by repeated frames. SpeedNet would add the real slow-vs-normal call.

### 7. Colour, grade, look (palette, teal and orange, LUT, split toning, cross processing, faded look)
Levels 1 and 2.
- Palette: cluster the pixel colours per shot (standard method, patents exist).
- **Look transfer:** Example-Based Video Color Grading (Bonneel et al.) estimates a colour transform between two videos. **Video Color Grading via LUT Generation** (ICCV 2025, Adobe and others) generates a LUT from a reference look. Code: github.com/YuiLu/UE5_AutoLUT.
- **Takeaway:** we can measure the colour numbers and even estimate a LUT between reference and ours. Naming it "teal and orange" is a rule on top of the numbers.

### 8. Composition (rule of thirds, symmetry, leading lines, framing within frame, balance)
Level 1 plus saliency.
- Rule of thirds: Mai et al. detect it from saliency and object maps (2,089 positive and 2,051 negative images).
- Leading lines: a published method recovers them from detected lines (PMC10816544).
- An 11-category composition taxonomy (rule of thirds, centre, diagonal, symmetric, leading lines, fill the frame ...) was used in a 2026 benchmark.
- **Limit:** works on single images; we would run it per shot on a keyframe.

### 9. Motion graphics and text animation (type-on, per-letter animation, kinetic type, draw-on, pop, bounce)
Level 1 with tracking.
- Video OCR plus tracking gives each word or letter's position, scale and opacity over time. Examples: Lyric Video Analysis Using Text Detection and Tracking (Sakaguchi et al.), Crandall et al. on special-effects caption text, Google Video Intelligence text detection API.
- Once positions over time exist, "scale-in", "slide-in", "overshoot pop" are curve shapes we can test.
- **Limit:** shapes, masks, track mattes, blends, glows have no ready method found; those are mostly detected as picture-level look changes.

### 10. Sound events and sound design (crowd, cheering, applause, whistle, click, impact, glitch, record scratch)
Level 2, trained model.
- **AudioSet** has 527 sound classes. **PANNs** (pretrained, code github.com/qiuqiangkong/audioset_tagging_cnn) and **BEATs** tag clips with those classes. The DCASE challenge covers sound event detection with times. **CLAP-style open-vocabulary detection** lets us ask for a sound by text.
- **Limit:** film-sound words (braam, riser, whoosh, reverse cymbal, tape stop) may not be AudioSet classes. I did not confirm that either way. Text-queried CLAP is the lead for them.
- **Diegetic vs non-diegetic:** Meta's Movie Gen paper scores how likely a sound is diegetic with a contrastive audio-video-text model. Release not confirmed.

### 11. Music structure and playing (intro, verse, chorus, bridge, breakdown, outro, beats, downbeats)
Level 2, trained model.
- **allin1** (All-In-One Music Structure Analyzer, pip install allin1): tempo, beats, downbeats and section labels: start, end, intro, outro, break, bridge, inst, solo, verse, chorus. Trained on the Harmonix set. github.com/mir-aidj/all-in-one
- **Omnizart**: transcribes drums, vocal melody, chords (25 chord types) and 11 instruments. **ADTLib** does drum transcription. Drum transcription still has open problems with larger kits.
- Missing from these: pre-chorus, turnaround, fill, pickup, cadence, ostinato, swing as named labels. Chord and drum output can feed rules for some.

### 12. Singing technique (vibrato, melisma, pitch-shifted vocal, ad-lib)
Level 1.
- Track the voice pitch with **pYIN** or **CREPE** (about 90% raw pitch accuracy each on one test set). Vibrato and portamento are read from the pitch curve; a thesis (Yukun Li, QMUL) does this for singing contours.
- Separate the voice first (Demucs, already in our found list) when music is under it.

### 13. Story function (hook, payoff, climax, escalation, foreshadowing, callback, irony, bookend)
Level 3, weakest.
- **Movie Plot Analysis via Turning Point Identification** (Papalampidi et al., 2019): finds five turning points (including major setback and climax) in screenplays and synopses. It works on text, not picture. Dataset TRIPOD. A follow-up builds a movie graph from several kinds of data to pick the turning-point scenes.
- Video-language models are good at what happens and poor at when (TimeLens paper). Qwen2.5-VL and Qwen3-VL are open models with time grounding.
- **Takeaway:** for short edits, this is where the Gemini-then-check process stays. Our rule stands: the story is meaning and context.

### 14. Image treatment faults (banding, compression artefacts, resolution mismatch, interlacing, upscaling)
Level 1 and 2.
- **BBAND / FS-BAND:** no-reference banding detectors. **LIVE-YT-Banding** dataset (160 videos). Patents describe finding the original resolution of an upscaled video from pixels. ffprobe reads frame rate and resolution mismatches directly (we need to check this in our test).

### 15. Culture and format (hype edit, meme format, remix, trend audio, fan edit, template edit)
Mostly Level 3.
- The sources I found are social-science studies (hashtag analysis, visual-similarity maps, sound recognition for trend sounds). The measurable parts: identify the sound (audio fingerprint or Gemini music ID), find near-copies of a template by visual similarity, and read the editing rhythm. The label ("hype edit") is a judgment.

## What this means for Stage 3

| Level | Groups | What we do |
|---|---|---|
| 1 Measure with a script | speed, composition, text animation, singing pitch, image faults, palette | write skills, test on the synthetic video, then real clips |
| 2 Run a trained model | shot size, camera movement, transition naming, cut types, match cuts, sound events, music structure, drums and chords, LUT | install, run on our two videos, write a skill that wraps each |
| 3 Judgment | story function, culture and format, fine film-sound roles | watching model proposes, we check, as in the video-editing rules |

## Suggested order (most elements per tool first)
1. allin1 for music structure, beats and downbeats (one tool, one install).
2. PANNs or BEATs plus CLAP for sound events.
3. TransNet V2 plus the AutoTransition and MovieCuts models for transition and cut naming.
4. MovieShots/SGNet or a fine-tuned DINOv2 for shot size; CameraBench-style tools for camera movement.
5. Video OCR plus tracking skill for text animation.
6. SpeedNet for slow motion and speed ramps.
7. Palette and LUT estimation skill; composition skill.
8. pYIN/CREPE skill for singing technique.

Each step: install, run on `videos/test-video-01.mp4`, record what it found, write the SKILL.md, re-run the count in issue 9.

## Not found
- Eyeline match, screen direction, 180-degree rule, 30-degree rule.
- Named film-sound effects such as braam, riser, tape stop (no dataset confirmed).
- Finer shot names (cowboy shot, choker, over-the-hip).
- Story function from picture and sound together at short-video scale.
