# Stage 3: skills map

Stage 2 says **what to find and how to think about it**. Stage 3 says **how to do each step with a tool**. A skill here is a short instruction plus, where it helps, a script: "to carry out this Stage 2 step, run this". The tool is not the point; the know-how is.

Status words: **built and tested** (written here, run on a test video whose answers are known; see `tests/stage3-test-report.md`), **found** (exists elsewhere, listed in `01-found-skills.md`, not installed or run here), **gap** (nothing yet).

## Map: Stage 2 step to skill

| Stage 2 step | Know-how needed | Skill | Status |
|---|---|---|---|
| Pass 0 and 1: first viewing, context | Ask a video-watching model for context and meaning, then check | `skills/av-study-with-gemini` (protocol); found Gemini video skills | protocol written, **not run end to end** |
| Pass 2: shots, scenes | Find boundaries, list lengths | `skills/av-cuts-and-rhythm`; found: PySceneDetect and several ffmpeg scene skills | **built and tested** (hard cuts, fades) |
| Pass 2: scenes and sequences (groups of shots) | Group shots by place, time, action | none | **gap** (needs a person or a model, then a check) |
| Pass 3: aspect, exposure, colour | Measure per shot | `skills/av-frame-measures` | **built and tested** (aspect, bars, brightness, colour numbers) |
| Pass 3: shot scale, angle, lens look, composition, lighting style | Judge what the picture shows | found Gemini skills, then check by eye | **gap** (no measuring script) |
| Pass 4: freezes | Held frame after motion | `skills/av-time-treatment` | **built and tested** |
| Pass 4: slow motion, speed ramps | Compare motion speed with life | `av-time-treatment` gives hints only | **partial** (hint, flag ?) |
| Pass 4: camera movement, zoom, reframing | Estimate motion between frames | none | **gap** (optical flow is the known approach; not written) |
| Pass 4: text and graphics | Read text per shot | `skills/av-frame-measures` (one frame per shot) | **partial** |
| Pass 5: what continues across a cut | Compare picture and sound either side | none | **gap** |
| Pass 5: dissolves, wipes | Find slow transitions | PySceneDetect fade detector for fades to black; nothing for dissolves | **partial** |
| Pass 6: level, silence, rhythm | Measure the track | `skills/av-sound-layers` | **built and tested** |
| Pass 6: speech, music, effects apart | Source separation, transcription | found: Demucs, Whisper-based skills | **found, not run** |
| Pass 6: song sections | Find where music changes | none | **gap** |
| Pass 7: picture with sound | Cuts against onsets and beats, versus chance | `skills/av-picture-sound-sync` | **built and tested** |
| Pass 8: patterns, pacing | Rhythm numbers; what returns | rhythm in `av-cuts-and-rhythm`; returns need a person | **partial** |
| Pass 9: meaning and function | Judgement from the Pass 1 context | `av-study-with-gemini` plus checks | **protocol only** |
| Pass 10: checks | Nearest neighbour, separating observation | the method's tests T1 to T9 (by hand) | by hand |

## What was learned while building

- A static source (colour bars, a title card) looks like a "freeze" to a frame-difference test. The script now says `held_after_motion` or `still_picture_or_static_source`.
- librosa's default onset picking divides by the loudest onset, so one loud sound after silence hides every quieter one. The script uses a threshold from the envelope's own spread.
- A cut between two shots with a similar look can be missed by a simple difference detector. This showed up in testing when a randomly coloured test source happened to match its neighbour. Always check boundaries on stills.
- The first moments of decoded audio can give a false onset.

## How the pieces connect

`cuts.json` (from `av-cuts-and-rhythm`) feeds `av-frame-measures` and `av-picture-sound-sync`. `sound.json` (from `av-sound-layers`) feeds `av-picture-sound-sync`. Every output has a `limits` list; copy it into the record under "what this cannot show".

## Honest limits

- Tested only on a small synthetic video. Not yet run on real footage.
- Nothing here names a kind (which kind of narration, which look). Kinds still need a listener or watcher plus the checks in the Stage 2 method.
- Capture modes (Stage 2 file 08) are a first assignment and are not yet tested on real footage.
