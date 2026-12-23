# Verified coverage of the 1,004 element names (2026-12-23)

This replaces the earlier estimate (about 450). It is built only from label files, READMEs and the AudioSet ontology that were actually opened. A name counts as covered only when a dataset has a label with the same meaning. Per-name evidence is in `COVERAGE_VERIFIED_covered.csv` (covered names only; the other 853 have no evidence).

## Result

- Names with a solid or medium source (S or M): **119** of 1,004
- Plus label-only (L), thin (T) and rights-unclear (R): **151** of 1,004 with any evidence
- No dataset label found for **853** names (these need generation, scripting or hand work)

Classes: S = thousands of labelled real examples; M = hundreds or synthetic/AI-made; L = label list only, media not confirmed; T = under about 100 examples; R = licence not stated.

## By section

| Section | Names | S | M | L | T | R | none |
|---|---|---|---|---|---|---|---|
| A Shots and camera | 53 | 19 | 5 | 4 | 3 | 0 | 22 |
| B Transitions and time | 62 | 11 | 0 | 1 | 0 | 0 | 50 |
| C Motion and compositing | 91 | 0 | 0 | 0 | 0 | 0 | 91 |
| D Composition, light, colour | 38 | 0 | 6 | 0 | 0 | 0 | 32 |
| E Sound and music | 112 | 8 | 7 | 0 | 0 | 0 | 97 |
| F Story (parked) | 34 | 0 | 0 | 0 | 0 | 0 | 34 |
| G Shot variants, lens, exposure | 122 | 19 | 4 | 1 | 5 | 0 | 93 |
| H Cut, transition, montage, speed | 120 | 16 | 0 | 0 | 0 | 0 | 104 |
| I Text, overlays, effects | 144 | 0 | 0 | 0 | 0 | 14 | 130 |
| J Colour and delivery | 47 | 0 | 0 | 0 | 0 | 0 | 47 |
| K Sound design and music | 140 | 20 | 4 | 0 | 4 | 0 | 112 |
| L Story roles (parked) | 41 | 0 | 0 | 0 | 0 | 0 | 41 |

## By dataset (names it labels)

| Dataset | Names | Only this one | Class | Licence | Access |
|---|---|---|---|---|---|
| VEU-Bench (HF LeeLi4704/VEU-Bench) | 48 | 8 | S | card says apache-2.0; clips are movie scenes | open on HF; test QA files + AVE/AutoTransition/MovieCuts zips |
| AudioSet ontology and labels (GitHub audioset/ontology) | 28 | 20 | S | ontology CC BY-SA 4.0; labels CC BY 4.0 | labels public; audio must be downloaded from YouTube |
| Netflix Video Annotator labels (GitHub Netflix/videoannotator) | 26 | 6 | L | repo apache-2.0; data licence not stated | 56 labels; data file is on Google Drive; whether raw video is included is NOT confirmed |
| CameraBench test set (HF syCen/CameraBench) | 21 | 16 | S | cc-by-4.0 | open on HF; 1,071 clips, 34 labels; full train set only by request |
| Anatomy of Video Editing (labels on Google Drive) | 20 | 0 | S | label licence not stated; videos not owned by authors | labels public on Drive; videos from MovieClips YouTube by yt-dlp |
| CineTechBench (HF Xinran0906/CineTechBench) | 20 | 14 | M | cc-by-nc-nd-4.0 (non-commercial, no derivatives) | open on HF; 610 annotated images |
| AutoTransition (HF yaojie-shen/AutoTransition) | 19 | 0 | S | cc-by-4.0 | open on HF; 187,644 transitions, 107 names; template videos in 13 tar parts |
| SFX Kit (HF wyzowl/sfx-kit) | 16 | 6 | M | cc0-1.0 | open on HF; 320 original sounds with category and name |
| Subtitle animations (HF Visecall/subtitle_animations) | 14 | 14 | R | NO licence stated | 147 effects with names; 139 preview gifs |
| AI Video Camera Movements (HF FueledByImagination/ai-video-camera-movements) | 10 | 8 | T | cc-by-4.0 | 43 named camera moves, one example clip each |
| SFXMint YouTube transitions (HF flreey/sfxmint-youtube-transitions-cc0) | 9 | 4 | T | cc0-1.0 | 24 sounds |
| SFXMint CC0 library (HF flreey/sfxmint-cc0-sound-effects) | 7 | 2 | M | cc0-1.0; AI-generated sounds | catalog of 7,335; only 294 mp3 on HF, rest by links |
| trailerShotScale (HF emanuelebezzecchi/trailerShotScale) | 5 | 1 | M | no licence stated; frames from film trailers | 20,266 frames, 5 classes |
| Text-to-SFX (HF crawlshark/text-to-sfx) | 4 | 0 | M | cc-by-sa-4.0; procedurally made, not recordings | 21 categories; about 15.7 GB |
| Shot Boundary Detection (HF it-just-works/shot-boundary-detection) | 2 | 0 | S | mit | 3.4M 61-frame clips labelled cut / transition / none; about 293 GB |

## Excluded (gated, not used)

MovieCuts (request form), CameraBench full train/test (email request), FrontierCutBench (gated), ProSoundEffects, FoleyBench, LottieGPT, setica, Zovda camera samples (gated), `dx8152/Video-dataset-slices` (401). MovieCuts also appears as zip parts inside VEU-Bench; its licence is unclear, so it is not counted.

## Read but gave no element names

ViTeX, Vera Layered Video (edit-type split only), ReelCodeBench, MTVEdit, Reolyy, refVFX (effect-LoRA names), Light-Syn, CameraClone, Visecall aio animations (Vietnamese names), Lottie sets, LUT files (colour looks, no footage), contralabs Premiere and Descript trajectories (editing actions: for model 2, not element recognition), Omni-VFX and Open-VFX (effect classes such as Explode or Melt: none matches our names).

## Cautions

- AudioSet matches are class-level (for example Bass drum for kick); the audio must be pulled from YouTube.
- AVE and VEU-Bench share the same shot labels, so they are one source of evidence, not two.
- Netflix Video Annotator: 56 labels read, but the data file is on Google Drive and was not downloaded; whether it includes video is not confirmed.
- Subtitle animations have no licence, so they are rights-unclear.
- Not yet read: AVE label values on Drive (known only through VEU-Bench), MovieNet and ClipShots-type sets.
- Section C (motion and compositing) and J (colour and delivery) have no label evidence at all.
