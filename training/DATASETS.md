# Datasets and models found (2026-12-23)

"Checked" means I read the dataset's own page or paper for that number. "Not checked" means it came from a search snippet or I could not open the page. Licences marked "not stated" or "not checked" must be confirmed before use.

## Visual editing: shots, camera, cuts, transitions

| Name | What it has | Size | Where | Licence |
|---|---|---|---|---|
| VEU-Bench | 10 editing dimensions (shot size, angle, location, subject, type, colour, motion, speed, cut, transition). Tasks: recognise, explain, judge why. | about 30,000 videos, 49,536 QA, train 45,154 / test 4,382 (checked) | Hugging Face `LeeLi4704/VEU-Bench` | not stated on its page |
| MovieCuts | 10 cut types: cutting on action, cross cut, emphasis cut, cut away, reaction cut, speaker change, J-cut, L-cut, smash cut, match cut | 173,967 clips (checked) | GitHub `PardoAlejo/MovieCuts` | not checked (page blocked) |
| Anatomy of Video Editing (AVE) | shot size, angle, type, motion, subject, location, number of people, sound source | 196,176 shots from 5,591 movie scenes, 1.5M tags (checked) | labels on GitHub `dawitmureja/AVE`; videos from the MovieClips YouTube channel via yt-dlp | videos not owned by authors; labels licence not checked |
| CameraBench | camera motion taxonomy made with cinematographers | about 3,000 videos, over 150K binary labels (checked) | Hugging Face `syCen/CameraBench`, code on GitHub `sy77777en/CameraBench` | not stated |
| AutoTransition | transitions with start, end and type, taken from editing templates, with companion audio | 29,998 train + 5,000 test videos, 93 transition types (paper and follow-up work; not checked on the dataset page) | Hugging Face `yaojie-shen/AutoTransition`; the GitHub page says videos are fetched with a script | not checked |
| MovieNet / MovieShots | shot scale and movement | 46K shots (not checked) | MovieNet project | not checked |
| CineScale | shot scale | about 792K frames from 124 movies (not checked) | paper | not checked |
| CineTechBench | scale, angle, composition, movement, lighting, colour, focal length | 600+ images, 120 clips (not checked) | paper | not checked |
| ClipShots | hard cuts and gradual transitions | 128,636 cuts, 38,120 gradual transitions, 4,039 videos (not checked) | paper | not checked |
| VEBench (2026) | 7 editing techniques to recognise, plus editing-operation simulation | not checked | arXiv 2605.03276 | paper is CC BY 4.0; data not checked |
| "Beyond Coherence" benchmark | professional editing techniques in multi-shot audio-video | 295 videos (checked) | arXiv 2609.08275 | not checked |

## Sound

| Name | What it has | Size | Where | Licence |
|---|---|---|---|---|
| FSD50K | human-labelled sound events, 200 classes from the AudioSet ontology | 51,197 clips, 108.3 hours (checked), about 24.5 GB | Zenodo record 4060432 | Creative Commons; whole set CC-BY (checked); per-clip licences inside |
| AudioSet | 632 sound classes; strong labels for 456 | about 2.08M clips (earlier research, not rechecked) | links to YouTube, so audio must be downloaded | CC BY 4.0 for labels |
| Freesound sound-effect collections on Hugging Face | tagged effects such as hits, impacts, whooshes | varies | for example `0x3/freesound-laion-640k` | per-clip licences vary, including non-commercial types. Check before use. |
| Epidemic Sound effects (HF `marianna13/epidemic_sound_effects`) | has "Whoosh" and similar classes | not checked | Hugging Face | **Do not use.** It is a commercial library, so rights are doubtful. |

## Picture-to-sound timing and rhythm

| Name | What it has | Size | Where | Licence |
|---|---|---|---|---|
| VGGSound-Sparse (SparseSync) | audio-video offset, 21 classes from -2.0 to +2.0 s in 0.2 s steps | annotations free; videos must be fetched from YouTube (checked) | GitHub `v-iashin/SparseSync` | not checked |
| Synchformer | pretrained model that predicts audio-video offset, trained on AudioSet | model | arXiv 2401.16423, Oxford VGG | not checked |
| LRS3 | talking faces, dense sync | about 58K clips used in the SparseSync paper | academic request | restricted |
| AutoMatch (ByteDance) | audio beat matching for transition placement | over 87K annotated background music tracks (paper; availability not checked) | arXiv 2303.01884 | not checked |
| TB-Match | video and music pairs with transition-to-beat labels | about 16,000 videos, about 8,000 high quality (paper; release not stated) | arXiv 2511.09585 | not checked |
| BS-BGM500, AIST-M2B | beat-synced clips; dance motion rhythm | 500 videos; not checked | papers | not checked |
| Harmonix Set, SALAMI | music structure (verse, chorus) and beats | 912 tracks for Harmonix; SALAMI labels CC0 but audio not included (earlier research) | Harmonix needs a licence agreement | restricted |

The finer rule we care about (picture about 0.1 s before sound) is smaller than the 0.2 s steps in the public sync sets. For that rule we generate our own clips with known shifts and measure real clips with onset detection.

## Visual effects (supplementary only)

| Name | What it has | Size | Where | Licence |
|---|---|---|---|---|
| Omni-VFX | 50 effect classes, made with image editing and first/last-frame video synthesis (so AI-made) | not checked | Hugging Face `GD-ML/Omni-VFX` | not checked |
| Open-VFX | 15 effect categories with masks | not checked | arXiv 2502.05979 | not checked |
| EffectData | over 130K videos across 3K effect categories | per paper; availability not checked | arXiv 2603.06014 | paper is CC BY 4.0; data not checked |
| VEFX-Dataset | 5,049 editing examples scored on instruction, quality and edit locality (AI-edited videos) | 5,049 | arXiv 2604.16272 | not checked |
| TransVLM / synthetic transitions | generated transition videos | not checked | arXiv 2604.27975 | CC BY-NC-SA 4.0, so non-commercial |

## Parked (item 3, story roles)

QVHighlights (10,148 YouTube videos with moment and highlight labels) and TVSum (50 videos) are possible later sources for impact and build-up moments. Not used now.

## Models

| Model | Note |
|---|---|
| Qwen3-VL-4B / 8B | Unsloth supports fine-tuning, including video, and lists free-Colab notebooks. |
| video-SALMONN 2+ 3B (`tsinghua-ee/video-SALMONN-2_plus_3B`) | audio + video, with an audio-aligned checkpoint released for further fine-tuning |
| Qwen2.5-Omni 3B / 7B | too large for a T4 (see PLAN.md) |
| Oscars | trained on VEU-50K; weights link not found |
| Synchformer | pretrained sync checker |

## Still to do on this list

- Confirm each licence on the dataset's own page.
- Map every one of the 1,005 names to a dataset or "we generate".
- Find more non-YouTube sources for sound design, motion graphics, lower thirds, text animation and colour grading, since the public sets above barely cover them.
