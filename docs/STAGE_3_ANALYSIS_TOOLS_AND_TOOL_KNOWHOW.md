# Stage 3 — Analysis Tools and Tool Know-How

**Status: PARTIAL, IN PROGRESS, AND EXPANDABLE.**  
**Branch:** `add-sonar-video`  
**Parent issue:** [#4 — Develop story-first audiovisual analysis system](https://github.com/REMAREMA6/motion-studio/issues/4)  
**Vocabulary source:** [Stage 1 name index](./VIDEO_ELEMENT_NAME_INDEX_AND_IDENTIFICATION_ART.md)  
**Recognition source:** [Stage 2 name-aligned art](./STAGE_2_NAME_ALIGNED_IDENTIFICATION_ART.md)

## 1. Purpose and rule

Stage 3 maps each Stage 1 recognition requirement to tools that can expose the necessary evidence and to tool-specific operating knowledge. It is not a list of fashionable software and it does not assume that one application can recognise every audiovisual element.

The required chain is:

**Stage 1 name → Stage 2 recognition test → evidence required → tool or combination of tools → operating procedure → measured result → human/artistic validation.**

A detector output is a candidate, not an artistic conclusion. Tool coverage must be assessed term by term. Where no reliable automated method exists, record the limitation and specify the human review or further research required. Never silently drop a Stage 1 term because a tool cannot detect it.

## 2. Initial analysis toolchain

| Tool | Evidence it can expose | Stage 1 families it supports | Important limits |
|---|---|---|---|
| **FFmpeg / FFprobe** | Exact stream metadata, frame timestamps, frame/audio extraction, frame-rate and duration checks, filter-based measurements | All families as a media-access and verification layer; especially editing, time, image and soundtrack | It is a media toolkit, not an artistic recogniser. A filter result does not establish narrative function. |
| **PySceneDetect** | Per-frame content scores; candidate hard cuts; threshold-based fades; scene boundaries and CSV metrics | Hard/straight cuts, candidate fades, shot duration, pacing, long takes, montage segmentation | Pixel-change detectors can confuse camera motion, flashes, rapid action and graphic changes with edits. Dissolves, wipes and complex transitions need additional temporal tests and review. |
| **OpenCV** | Frame differencing, histograms, perceptual similarity, optical flow, feature tracking, object/region tracking and image measurements | Edit candidates, camera/object motion, speed/motion behaviour, composition changes, tracking evidence, some optical/temporal effects | Motion vectors do not by themselves tell camera motion from subject motion or identify the creative technique. |
| **Tesseract OCR** | Text regions and recognised characters on sampled frames | Titles, captions, lower thirds, kinetic typography, on-screen labels and text changes | OCR does not identify typography style or animation method. Fast, stylised, rotated or obscured text may be missed. |
| **MediaPipe (candidate)** | Face, hand and body landmarks/pose over time | Performance, gesture, body motion, screen position and some action timing | Pose/landmarks are geometric evidence, not emotion, acting intention or reliable action labels. Validate model coverage and licensing before adoption. |
| **Whisper (candidate)** | Speech transcription and word/segment timestamps | Dialogue, narration, voice-over, speech timing, possible J/L-cut investigation | Transcription is not source separation and can hallucinate or omit words. It cannot prove speaker identity or exact production provenance. |
| **librosa** | Waveform-derived loudness/RMS, onset strength, spectral features, chroma, tempo and beat candidates | Music pulse/tempo, rhythmic pattern, accents, sound density and audio-event timing | Features are estimates. Beat tracking can be ambiguous; listening to the complete mix remains essential. |
| **Demucs (optional candidate)** | Estimated vocal/drum/bass/other stems | Investigating layered music and possible source components | Estimated stems are not original production stems and can contain artefacts. Use only as supporting evidence. |
| **SAM/segmentation + tracking (research candidate)** | Candidate object masks and their movement across frames | Occlusion, foreground wipes, masks, mattes, reveals, compositing and spatial relationships | A visible mask-like boundary does not prove a particular compositing technique. Model masks are not production mattes. |
| **Human frame-by-frame and full-speed review** | Context, perceptual grouping, performance, story, ambiguity and complete audiovisual relationships | Every Stage 1 family | Required for interpretation and for techniques whose cues cannot be inferred reliably from automated measurements alone. |

Official technical references:
- FFmpeg: https://ffmpeg.org/documentation.html
- PySceneDetect detector reference: https://www.scenedetect.com/docs/latest/api/detectors.html
- PySceneDetect CLI and detector guidance: https://www.scenedetect.com/cli/
- OpenCV documentation: https://docs.opencv.org/
- Tesseract documentation: https://tesseract-ocr.github.io/
- MediaPipe: https://ai.google.dev/edge/mediapipe/solutions/guide
- Whisper: https://github.com/openai/whisper
- librosa: https://librosa.org/doc/latest/
- Demucs: https://github.com/adefossez/demucs
- Segment Anything: https://github.com/facebookresearch/segment-anything

## 3. Editing recognition requires multiple detectors

Do not reduce editing recognition to adjacent-frame comparison. The initial pipeline should combine independent evidence:

1. **Hard-cut candidates:** PySceneDetect adaptive and content detectors, plus histogram/perceptual comparisons.
2. **Fade candidates:** brightness trajectory and PySceneDetect threshold detector; inspect the full transition.
3. **Dissolve candidates:** test for a sustained blend of outgoing and incoming image content across multiple frames, not a single difference spike. This needs a dedicated temporal model/heuristic and human confirmation.
4. **Wipe candidates:** track a moving boundary or spatially expanding/revealing region across frames; distinguish an inter-shot wipe from an object passing in front of the lens.
5. **Dip to colour / iris:** inspect frame-wide colour/brightness trajectories and spatial shape evolution.
6. **J/L cuts and sound bridges:** compare picture edit timestamps with independently identified audio-source entry/exit intervals. RMS alone cannot attribute a source; full listening and speech/music analysis are required.
7. **Match cuts:** compare the relevant visual/action/audio properties on both sides of an edit. Similarity metrics can surface candidates; the artistic correspondence needs contextual validation.
8. **Jump/smash/contrast cuts:** combine boundary evidence with shot scale, subject/action continuity, and semantic contrast. A pixel-change score alone cannot classify these.
9. **Speed changes, freeze/hold, reverse, time-lapse and interpolation:** inspect frame timestamps, repeated/near-repeated frames, motion trajectories, cadence and optical flow over a sustained interval. Do not infer speed from a few stills.
10. **Montage, cross-cutting, parallel editing, repetition and loops:** analyse the sequence across multiple shots/events; no single-boundary detector can establish these structures.

Each result must retain detector name, parameters, timestamp precision, evidence path, candidate label, alternatives, confidence and validation status.

## 4. Coverage by Stage 1 family

### A. Camera, framing and cinematography
- FFprobe and FFmpeg provide stream/frame access and exact timing.
- OpenCV feature tracking and optical flow provide camera/scene motion candidates.
- Face/object/pose models can locate subjects and estimate changing screen position.
- Lens type, focal length, POV, shot scale, intentional composition, and camera-vs-subject movement often require contextual visual judgement. Do not claim physical camera/lens settings from appearance alone.

### B. Editing and temporal construction
- PySceneDetect plus custom OpenCV/FFmpeg measurements provide the first cut/fade candidate layer.
- Dedicated temporal transition analysis is still required for dissolves, wipes, iris, dip-to-colour and mixed transitions.
- Sequence comparison and audio timing are required for match cuts, J/L cuts, bridges, montage structures, parallel editing and beat alignment.
- Optical-flow/cadence analysis supports speed and frame-treatment hypotheses, but must preserve ambiguity between source motion and post-production effects.

### C. Motion graphics, animation and VFX
- OCR and text-region tracking support animated text and title timing.
- Optical flow, segmentation, feature tracking and object tracking support motion, reveal, occlusion, parallax and mask-like behaviour.
- Frame analysis can describe glow, blur, grain, distortion, chromatic aberration, trails and other visible image properties.
- It generally cannot identify the exact plugin, layer stack, original matte, simulation system or production method from a flattened export. Distinguish visible result from inferred method.
- Animation principles such as anticipation, easing, follow-through, overshoot and settle require motion trajectories and full-speed review, not isolated frames.

### D. Composition, lighting, colour and image treatment
- OpenCV can measure colour distributions, luminance, contrast, edge density, regions and changes over time.
- Subject/face/object localisation can help measure visual hierarchy and framing.
- Lighting design, motivated sources, visual weight, mood and function remain interpretive judgements supported by image evidence.

### E. Sound, music, rhythm and soundtrack construction
- FFmpeg/FFprobe extract and inspect audio streams and timing.
- librosa provides waveform-derived onset, tempo, beat, spectral and chroma candidates.
- Whisper supports speech transcription and word timing.
- Demucs may estimate music components for further listening; never call estimates original stems.
- J/L cuts, bridges, sync points, dialogue/music/effect layering and source attribution require synchronised listening and comparison with picture. Automated audio features do not replace listening.

### F. Narrative and audiovisual function
No tool can reliably infer the whole story or creator intent from a detector label. Tools can retrieve and organise evidence: shot order, people/objects, text, speech, sound events and timing. The analyst must reconstruct the presentation order, distinguish it from story chronology, and state interpretations as interpretations.

## 5. First executable baseline

The first reproducible baseline is being added as a GitHub Actions analysis run for `videos/test-video-01.mp4`. It will:
- probe streams and timing with FFprobe;
- run independent PySceneDetect cut/fade detectors and preserve their separate outputs;
- extract boundary-adjacent and regular sample frames;
- measure frame difference and optical-flow candidates with OpenCV;
- run OCR on sampled frames;
- calculate audio-level and spectral/onset features where an audio stream exists;
- write machine-readable JSON/CSV plus a human-readable report and evidence frames.

This baseline is deliberately not advertised as full recognition. It establishes measurable evidence and exposes gaps. Later iterations must add and validate dedicated transition, tracking, speech, sound-event, music-structure, segmentation and semantic-analysis capabilities against representative clips.

## 6. Validation rules

- Run on the actual source video, not screenshots supplied by a previous analysis.
- Record source file hash, duration, frame rate, resolution, audio streams and tool versions.
- Keep each detector's output separate before any fusion.
- Compare candidate boundaries with frames immediately before/at/after the event and inspect the full transition at playback speed.
- Report false positives, missed events, uncertain labels and unsupported Stage 1 terms.
- Do not equate the number of detected candidates with the number of true edits.
- Do not mark a Stage 1 term as covered until the tool route has been tested on a clip containing that term.
- Keep audio unassessed if the soundtrack has not been perceptually heard.
- Keep this Stage 3 map partial and expandable.

## 7. Immediate gaps after the baseline

The baseline does not yet solve: reliable dissolve/wipe/iris classification; semantic match-cut recognition; shot/reverse-shot and continuity logic; camera-vs-subject motion attribution; precise speed-ramp/reverse/interpolation recognition; robust object/action/face tracking; segmentation-based matte/reveal analysis; particle/fluid/3D/VFX method inference; speech diarisation; sound-event classification; music section/phrase/meter analysis; source attribution; and narrative interpretation. These are explicit research and validation tasks, not silently excluded categories.
