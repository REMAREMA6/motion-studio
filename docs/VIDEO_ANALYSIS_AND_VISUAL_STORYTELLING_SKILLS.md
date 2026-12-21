# Video Analysis, Visual Storytelling & Sound Design Skills

Research date: 21 December 2026  
Project: [motion-studio](https://github.com/REMAREMA6/motion-studio)  
Tracking issue: [#2 — Document video analysis and visual storytelling skills](https://github.com/REMAREMA6/motion-studio/issues/2)

## Purpose

These skills support a reference-led motion graphics workflow. The goal is not merely to identify objects, cuts, or technical properties in a video. It is to understand the creative decisions that make the work effective, explain the relationship between picture and sound, and extract principles that can guide an original production.

**Technical analysis** establishes observable evidence: duration, frame rate, shot boundaries, frame samples, audio events, dialogue, and timing.

**Artistic analysis** interprets that evidence: why a composition attracts attention, how movement communicates, how typography behaves, how pacing creates emotion, how sound changes the meaning of an image, and how all of these choices form a coherent style.

A strong analysis must keep the two connected. Do not present an automated measurement as an artistic conclusion, or an interpretation as an observed fact.

## The seven skills

### 1. Reference-video analysis — `analyze-video`

- **Publisher/repository:** [woven-video/skills](https://github.com/woven-video/skills)
- **Skills.sh page:** [woven-video/skills/analyze-video](https://www.skills.sh/woven-video/skills/analyze-video)
- **Purpose:** Analyse a supplied reference video and produce a structured account of its hook, pacing, format, shot structure, and text-overlay system.
- **Why it matters artistically:** Gives the studio a reference breakdown to work from before scripting or designing. It is aimed directly at studying a video as a creative reference, rather than only summarising its subject.
- **Evidence and tools:** Requires FFmpeg and FFprobe; the analysis reads extracted frame mosaics and requires a vision-capable model. The URL workflow may require yt-dlp.
- **Install:**
  ```bash
  npx skills add https://github.com/woven-video/skills --skill analyze-video
  ```
- **Use it for:** First-pass reference breakdowns, especially when the deliverable needs a structured description of the visual format and timing.

**Correction to the initial research:** The previously listed name `video-by-reference` could not be verified on skills.sh. This verified `analyze-video` skill is documented as the replacement; the unverified name is not treated as an installable skill.

### 2. Editorial and cinematic analysis — `analyze-video-editing`

- **Publisher/repository:** [gitethanwoo/video-editing](https://github.com/gitethanwoo/video-editing)
- **Skills.sh page:** [analyze-video-editing](https://www.skills.sh/gitethanwoo/video-editing/analyze-video-editing)
- **Purpose:** Reverse-engineer how a finished video creates attention, emotion, and momentum. It treats the work as synchronized picture, sound, speech, typography, and structure—not just a sequence of cuts.
- **Why it matters artistically:** Helps explain the grammar of the edit: shot choices, camera movement, titles, dialogue, music, sound transitions, pacing, and how B-roll or interviews are structured.
- **Evidence and tools:** Includes a video-analysis script and supporting references for editorial analysis and audio/timing. Its workflow distinguishes measured evidence from estimates and interpretations.
- **Install:**
  ```bash
  npx skills add https://github.com/gitethanwoo/video-editing --skill analyze-video-editing
  ```
- **Use it for:** The deeper editorial and audiovisual breakdown after establishing the overall reference structure.

### 3. Evidence selection and video understanding — `video-analysis`

- **Publisher/repository:** [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)
- **Skills.sh page:** [video-analysis](https://www.skills.sh/ericosiu/ai-marketing-skills/video-analysis)
- **Purpose:** Choose the right evidence for the question. It uses transcripts for spoken content and calls for footage inspection when the answer depends on visuals, sound, or timing.
- **Why it matters artistically:** Prevents a transcript-only review from being mistaken for a complete film analysis. It explicitly calls for video and audio inspection when evaluating editing, delivery, and visual pacing.
- **Evidence approach:** Matches evidence to the task: transcript, relevant video sections, or the entire video when full-video analysis is requested. It requires verification of uncertain wording against audio.
- **Install:**
  ```bash
  npx skills add https://github.com/ericosiu/ai-marketing-skills --skill video-analysis
  ```
- **Use it for:** Choosing what must actually be watched or listened to, and deciding how much of the source must be inspected.

### 4. Sonic identity and designed sound — `design-sound`

- **Publisher/repository:** [josearron/skills](https://github.com/josearron/skills)
- **Skills.sh page:** [design-sound](https://www.skills.sh/josearron/skills/design-sound)
- **Purpose:** Design sound to serve the communication goal and identity of a piece, including atmospheric, narrative, and functional sound.
- **Why it matters artistically:** Treats sound as designed material, not decoration. It considers acoustic material, envelope, pitch, spectral character, and spatial perspective. It also encourages research into distinct acoustic precedents and avoiding predictable category clichés.
- **Sound-design scope:** Develop a sonic direction and cue briefs that describe what each sound communicates and how it behaves.
- **Install:**
  ```bash
  npx skills add https://github.com/josearron/skills --skill design-sound
  ```
- **Use it for:** Establishing a distinctive sonic identity and designing intentional sound cues.

### 5. Visual narrative and storytelling — `visual-storyteller`

- **Publisher/repository:** [poorvith-mp/skills-design](https://github.com/poorvith-mp/skills-design)
- **Skills.sh page:** [visual-storyteller](https://www.skills.sh/poorvith-mp/skills-design/visual-storyteller)
- **Purpose:** Transform ideas and information into engaging visual stories.
- **Why it matters artistically:** Supports narrative arcs, storyboards, visual metaphors, concept development, and the translation of complex ideas into images and motion.
- **Creative scope:** Brand narratives, multimedia storytelling, animation, motion graphics, illustration, iconography, and data visualisation.
- **Install:**
  ```bash
  npx skills add https://github.com/poorvith-mp/skills-design --skill visual-storyteller
  ```
- **Use it for:** Understanding the story beneath the visuals and deciding what the audience should feel, understand, and remember.

### 6. Music-led motion graphics — `motion-graphics-music-video`

- **Publisher/repository:** [visualxintelligence/motion-tools-and-skills](https://github.com/visualxintelligence/motion-tools-and-skills)
- **Skills.sh page:** [motion-graphics-music-video](https://www.skills.sh/visualxintelligence/motion-tools-and-skills/motion-graphics-music-video)
- **Purpose:** Create expressive music-video work with purposeful animation, character acting, visual jokes, varied scale, rhythmic camera changes, and callbacks.
- **Why it matters artistically:** Demonstrates how motion can respond to music and how visual style, performance, rhythm, and recurring motifs can form a coherent piece.
- **Production/tooling notes:** Its documented execution system uses Ruby as its entry point and delegates media work to tools including FFmpeg and other backends. Some workflows use Fal services and credentials; certain VFX paths are macOS-specific. Review its requirements before enabling or running those workflows.
- **Install:**
  ```bash
  npx skills add https://github.com/visualxintelligence/motion-tools-and-skills --skill motion-graphics-music-video
  ```
- **Use it for:** Learning music-led visual expression and as a production-oriented reference. It is not a substitute for the independent analysis skills above.

### 7. Technical video inspection — `video-analyzer`

- **Publisher/repository:** [dhruvjainin/absolute](https://github.com/dhruvjainin/absolute)
- **Skills.sh page:** [video-analyzer](https://www.skills.sh/dhruvjainin/absolute/video-analyzer)
- **Purpose:** Extract structured information from video: metadata, keyframes, scene boundaries, colour palettes, motion data, and audio characteristics.
- **Why it matters:** Supplies technical evidence that supports artistic interpretation. It can help locate visual changes, identify recurring colour choices, and inspect audio properties.
- **Evidence and tools:** Uses FFprobe for media metadata, FFmpeg for frame extraction and scene detection, audio analysis for silence and volume, and AI vision for semantic understanding.
- **Install:**
  ```bash
  npx skills add https://github.com/dhruvjainin/absolute --skill video-analyzer
  ```
- **Use it for:** Technical inspection and evidence gathering—not as the final artistic judgement.

## How the skills work together

| Stage | Skill | Main question |
|---|---|---|
| 1. Reference overview | `analyze-video` | What is the video's structure, hook, pacing, and visual format? |
| 2. Evidence selection | `video-analysis` | What must be watched, heard, transcribed, or measured to answer the brief? |
| 3. Technical inspection | `video-analyzer` | What can be established from frames, scenes, motion, colour, and audio measurements? |
| 4. Editorial interpretation | `analyze-video-editing` | How do shots, cuts, titles, speech, music, and sound create attention and emotion? |
| 5. Narrative interpretation | `visual-storyteller` | What is the visual story, and how do metaphors and composition communicate it? |
| 6. Sonic direction | `design-sound` | What does each sound communicate, and what sonic identity holds the work together? |
| 7. Music-led creative application | `motion-graphics-music-video` | How can rhythm, animation, performance, and recurring motifs become a coherent moving-image piece? |

These are complementary skills, not seven steps that must always be run in a rigid order. Select the coverage that the reference and production brief require.

## Artistic analysis checklist

A reference-video analysis should address all of the following where present:

### Image and composition
- Subject, focal hierarchy, framing, negative space, balance, depth, perspective, and visual flow.
- Lighting direction, contrast, shadow, texture, materials, colour relationships, and palette changes.
- Camera angle, lens impression, camera movement, and the relationship between camera and subject.

### Motion and animation
- What moves: camera, typography, shapes, objects, characters, backgrounds, or the whole composition.
- Motion qualities: acceleration, deceleration, overshoot, anticipation, follow-through, weight, elasticity, and pauses.
- Spatial paths, scale changes, parallax, transitions, loops, morphs, and how motion directs attention.
- Timing and easing: how movement begins, develops, lands, and connects to the next event.

### Typography and graphic language
- Typeface character, hierarchy, scale, weight, alignment, spacing, line breaks, and legibility.
- How type enters, exits, transforms, tracks, follows paths, or interacts with imagery.
- Graphic devices, shapes, icons, grids, textures, and visual-system consistency.

### Editing and narrative
- Hook, scene/shot structure, cut rhythm, transitions, continuity, contrast, reveal, escalation, and resolution.
- Story beats, emotional progression, visual metaphors, callbacks, and information hierarchy.
- What the viewer is expected to notice, understand, feel, and remember at each moment.

### Sound — analyse it as multiple interacting layers
- **Dialogue/voice:** spoken content, delivery, tone, pauses, processing, and intelligibility.
- **Music:** instrumentation, genre or sonic character, harmony, melody, tempo, beat, dynamics, and arrangement.
- **Sound effects:** impacts, whooshes, clicks, transitions, designed cues, foley, and their material character.
- **Ambience/room tone:** environmental beds, spatial atmosphere, and continuity.
- **Layering and interaction:** which elements overlap, answer, mask, build, or drop away.
- **Mix and spatial treatment:** relative levels, frequency balance/EQ, compression, reverb, delay, stereo placement, width, and transitions.
- **Synchronization:** how sound events align with cuts, movement, typography, reveals, and emotional beats.

Do not collapse the sound track into a single label such as “music” or “sound effects.” Record distinct layers and how they interact.

## Required analysis output for a reference

For each shot or meaningful sequence, record:

1. Timecode or time range.
2. What is visibly and audibly present (observations).
3. Composition, colour, lighting, typography, and graphic treatment.
4. Camera behaviour and animation/motion principles.
5. Editing function and narrative/emotional purpose.
6. Sound layers present and their timing/relationship to the image.
7. Why the creative choices appear effective (interpretation, clearly labelled).
8. Reusable principle and a proposed way to apply it in an original design.
9. Confidence or evidence gaps where details cannot be established.

Finish with a style bible: visual rules, motion rules, typography rules, colour/material rules, sound identity, pacing principles, and a list of elements that should not be copied literally.

## Important operating principles

- Inspect the actual source. A transcript, thumbnail, filename, or metadata report cannot establish the complete visual experience.
- Use timecodes and frame/audio evidence for specific claims.
- Separate observation, measurement, and interpretation.
- Treat sound as a layered composition that interacts with the image.
- Extract transferable principles; do not simply reproduce the reference's exact scenes or assets.
- Do not install or run a skill's scripts, external services, or paid APIs without first checking its requirements and the project's execution rules.
- These skills are agent instruction packages, not necessarily formal courses or proof of artistic mastery. They guide a workflow; creative judgement and review remain necessary.

## Research links

- [Skills.sh — analyze-video](https://www.skills.sh/woven-video/skills/analyze-video)
- [Skills.sh — analyze-video-editing](https://www.skills.sh/gitethanwoo/video-editing/analyze-video-editing)
- [Skills.sh — video-analysis](https://www.skills.sh/ericosiu/ai-marketing-skills/video-analysis)
- [Skills.sh — design-sound](https://www.skills.sh/josearron/skills/design-sound)
- [Skills.sh — visual-storyteller](https://www.skills.sh/poorvith-mp/skills-design/visual-storyteller)
- [Skills.sh — motion-graphics-music-video](https://www.skills.sh/visualxintelligence/motion-tools-and-skills/motion-graphics-music-video)
- [Skills.sh — video-analyzer](https://www.skills.sh/dhruvjainin/absolute/video-analyzer)
