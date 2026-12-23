# Gemini Web finds, checked by me (2026-12-23)

Belongs to issues #10 and #11. Gemini was asked through the signed-in Chrome on the InstaBox machine (same method as video-editing-rules lab/gemini/gemini_ask.py). The question first asked Gemini to say what it understood; it did so correctly, and only then was it told to go. Gemini's answers are inference. Everything below was checked by me against Hugging Face and GitHub. Gemini's full answer is kept below the table of checks.

## What I checked

| Item | Gemini said | What I found |
|---|---|---|
| maxwelljones14/refVFX_dataset | VFX, ~697 rows, licence unsure | Exists, CC BY 4.0, not gated, but about 471 GB and an unofficial reimplementation of RefVFX made with AI help |
| netflix/Vera-Layered-Video-Dataset | layered edit and alpha, Apache 2.0 | Exists, Apache 2.0, not gated, 90,105 files, about 221 GB |
| ViTeX-Bench/ViTeX-Dataset | scene text editing, licence unsure | Exists, CC BY-NC 4.0, not gated, about 0.74 GB |
| KlingTeam/CameraClone-Dataset | camera moves, licence unsure | Exists, Apache 2.0, not gated, about 298 GB in split parts |
| tqliu/Light-Syn | lighting, licence unsure | Exists, licence marked other, not gated, about 18.6 GB |
| zarnite/reolyy-edit-intent-to-timeline | intent to timeline, ~1.2k rows | Exists, Apache 2.0, not gated, about 0.04 GB; text only, made by the Zarnite team |
| Einsia/FrontierCutBench | public, ~1.68k rows | Exists but GATED (auto), licence other, about 52 GB. Gemini was wrong that it is open |
| marcuskwan/ReelCodeBench | reel editing, ~840 rows | Exists, licence other, not gated, about 3.7 GB |
| lovartai/MTVEdit-Bench | music-video editing | Exists, CC BY-NC 4.0, not gated, about 5 GB. The H3 variant is about 0.45 GB, licence other |
| Uday-4/djmix-v3 | beat timestamps, transitions | Hugging Face answered 401. That id does not open. Not usable as given |
| Netflix/videoannotator (GitHub) | 153k labels, 56 tasks, 3 professional editors | Repo exists, Apache 2.0, 59 stars. I did not open the label files yet |
| SeonmiP/KineTy (GitHub) | kinetic typography, dataset link | Repo exists, licence not stated (Other), 59 stars. Whether its dataset link is open is not checked |
| snap-research/EgoEdit (GitHub) | editing pairs | Repo exists, licence Other, 160 stars. Whether the raw video pairs are open is not checked |
| Uday-461/ai-dj-v4 (GitHub) | beat-sync notes | Repo exists, no licence, 2 stars. I did not read the CLAUDE.md notes Gemini quoted |

Already known from the earlier sweep and confirmed by Gemini: flreey/sfxmint-youtube-transitions-cc0 and wyzowl/sfx-kit.

## What Gemini could not find

Nothing open for speed ramps, meme or edit-culture styles, or colour-grading pairs. It suggested generating these ourselves with FFmpeg or OpenCV so the labels are exact.

## Practitioner accounts

Gemini found no independent accounts. The three it gave were notes written by the dataset authors themselves (ai-dj-v4 CLAUDE.md, the Netflix videoannotator write-up, the Vera dataset card). Treat them as author notes, not independent experience. I have not read them.

## Still to do

Open the Netflix label files and the KineTy and EgoEdit data links. Check whether the small sets (ViTeX 0.74 GB, Reolyy 0.04 GB, MTVEdit-H3 0.45 GB, ReelCodeBench 3.7 GB) have labels that match our element names. The 200+ GB sets are too big for the free Colab disk (about 113 GB) unless we take a slice.
