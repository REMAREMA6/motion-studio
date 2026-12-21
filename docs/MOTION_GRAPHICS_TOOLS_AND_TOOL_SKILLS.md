# Motion Graphics Production Tools & Tool Skills

Research date: 21 December 2026  
Project: [motion-studio](https://github.com/REMAREMA6/motion-studio)  
Tracking issue: [#3 — Map motion-graphics art skills to production tools and tool-specific skills](https://github.com/REMAREMA6/motion-studio/issues/3)  
Related art/research guide: [Video Analysis, Visual Storytelling & Sound Design Skills](./VIDEO_ANALYSIS_AND_VISUAL_STORYTELLING_SKILLS.md)

## 1. Purpose: connect artistic intent to execution

The studio needs three connected kinds of knowledge:

1. **Art skills — what and why.** The creative principles and judgement: composition, visual hierarchy, timing, weight, anticipation, typography, colour, narrative, sound, rhythm and emotional effect.
2. **Tools — where and with what.** The software and technical systems capable of producing the intended result.
3. **Tool skills — how.** Practical, tool-specific instructions for operating those systems: building compositions, animating properties, shaping curves, creating materials, editing timelines, routing audio, compositing, rendering and checking outputs.

The production chain is:

**Artistic requirement → creative decision → suitable tool → tool-specific skill → execution technique → reviewable output.**

A tool name alone is not enough. A tutorial about a tool is not automatically relevant either. The skill must teach an operation that helps realise a defined artistic requirement.

The existing art guide explains how to analyse and understand the creative work. This document connects those principles to practical production.

## 2. Core production toolset

These tools have distinct responsibilities. They are complementary, not interchangeable.

| Tool | Main role in the studio | Best suited to |
|---|---|---|
| Adobe After Effects | Layer-based 2D motion design and compositing | Kinetic typography, shape animation, title sequences, logo animation, masks, tracking, expressions and motion templates |
| Blender | 3D creation and animation | Modelling, materials, lighting, cameras, 3D typography, procedural geometry, simulations and 3D rendering |
| DaVinci Resolve | Editorial, colour, finishing, compositing and audio post | Shot assembly, pacing, colour grade, Fusion compositing, Fairlight sound editing/mixing and final delivery |
| Remotion | Programmatic, frame-accurate video creation in React | Repeatable branded graphics, data-driven animation, charts, captions, templates and automated rendering |
| FFmpeg / FFprobe | Media processing and technical verification | Frame/audio extraction, transcodes, trims, stream mapping, compositing operations, encoding and output inspection |

**Selection principle:** choose the tool according to the artistic and delivery requirement. Do not force every task into one application.

## 3. Artistic requirement → tool → tool skill → execution

### A. Composition, visual hierarchy and layout

**Art objective:** create a clear focal point, balanced visual weight, intentional negative space, readable hierarchy and a composition that guides the eye.

**Tools:** After Effects for animated layouts; Blender for spatial/3D composition; Remotion for code-driven layouts; Resolve Fusion for composited graphics.

**Relevant tool skills:**

- [Remotion — `remotion-video` (iart-ai/motion-design-skills)](https://www.skills.sh/iart-ai/motion-design-skills/remotion-video)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill remotion-video`  
  Teaches composition and sequence construction in React, frame-based layout and animation, and rendering repeatable video outputs.
- [After Effects — `after-effects` (iart-ai/motion-design-skills)](https://www.skills.sh/iart-ai/motion-design-skills/after-effects)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill after-effects`  
  Provides practical composition workflows, expressions, rigs, project organisation and export guidance.
- [Fusion motion graphics — `cutagent-fusion-motion-graphics`](https://www.skills.sh/jindratilk/cutagent-sdk/cutagent-fusion-motion-graphics)  
  Install: `npx skills add https://github.com/jindratilk/cutagent-sdk --skill cutagent-fusion-motion-graphics`  
  Teaches building a readable settled frame first, establishing type hierarchy and focal phrase, then choreographing attention through entrances, holds and exits.

**How we apply them:** design the still composition first; establish focal hierarchy and safe margins; animate only after the frame reads clearly; review at the actual delivery size, including phone-size viewing.

**Output:** a composition or scene layout with clear reading order and editable design elements.

### B. Motion principles, timing and 2D animation

**Art objective:** make movement feel intentional through anticipation, staging, arcs, spacing, timing, easing, follow-through, overlap, weight and controlled stillness.

**Tools:** After Effects for 2D layer/property animation; Blender for 3D object and camera animation; Remotion for deterministic frame-based animation.

**Relevant tool skills:**

- [Video Motion Graphics — `video-motion-graphics` (dylantarre/animation-principles)](https://www.skills.sh/dylantarre/animation-principles/video-motion-graphics)  
  Install: `npx skills add https://github.com/dylantarre/animation-principles --skill video-motion-graphics`  
  Connects the 12 animation principles to After Effects, Premiere Pro and motion design. This is a useful bridge between art principles and application workflows.
- [After Effects — `after-effects`](https://www.skills.sh/iart-ai/motion-design-skills/after-effects)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill after-effects`  
  Covers expressions, rig controls, reusable motion setups and export. Use the referenced expression and rigging recipes to control relationships between animated properties.
- [Blender Animation — `blender-animation` (roble3/cc-blender-skill)](https://www.skills.sh/roble3/cc-blender-skill/blender-animation)  
  Install: `npx skills add https://github.com/roble3/cc-blender-skill --skill blender-animation`  
  Covers keyframes, F-curves, shape keys, drivers and time-based animation in Blender.
- [Remotion — `remotion-video`](https://www.skills.sh/iart-ai/motion-design-skills/remotion-video)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill remotion-video`  
  Uses `useCurrentFrame()` and frame-driven values to make animation deterministic, scrubbable and reproducible.

**How we apply them:** block the main poses or key states; decide timing and spacing; choose easing that expresses the object's material and intent; add secondary motion only when it supports the main action; inspect the movement at playback speed, not only as still frames.

**Output:** editable animation curves, rigs or frame-driven compositions, plus a preview render.

### C. 3D form, materials, lighting and camera

**Art objective:** use volume, silhouette, perspective, depth, surface character, light direction, shadow, reflections and camera movement to create a believable or deliberately stylised world.

**Tool:** Blender.

**Relevant tool skills:**

- [Blender Expert — `blender-expert` (sandraschi/blender-mcp)](https://www.skills.sh/sandraschi/blender-mcp/blender-expert)  
  Install: `npx skills add https://github.com/sandraschi/blender-mcp --skill blender-expert`  
  Broad workflow coverage for modelling, materials, lighting, rendering, animation, scene management and scripting.
- [Blender Geometry Nodes — `blender-geometry-nodes` (edemaistre/blender-expert-skills)](https://www.skills.sh/edemaistre/blender-expert-skills/blender-geometry-nodes)  
  Install: `npx skills add https://github.com/edemaistre/blender-expert-skills --skill blender-geometry-nodes`  
  Teaches procedural geometry systems, node fields and reusable modifier-driven systems.
- [Blender Animation — `blender-animation` (edemaistre/blender-expert-skills)](https://www.skills.sh/edemaistre/blender-expert-skills/blender-animation)  
  Skill page: [skills.sh entry](https://www.skills.sh/edemaistre/blender-expert-skills/blender-animation)  
  Covers pose blocking, key poses, spacing, arcs, F-curve review and playblast checks. Confirm the repository's current installation instructions before installing this entry.

**How we apply them:** establish silhouette and camera framing; choose materials based on the intended surface; light for shape and focal hierarchy; block camera and object motion; then refine shading, reflections, depth and render settings.

**Output:** a reusable 3D scene, animated camera/object actions, material and lighting setup, and rendered passes.

### D. Typography, titles and graphic identity

**Art objective:** make type communicate through typeface character, hierarchy, scale, spacing, line breaks, contrast and animated behaviour. Typography must remain legible while moving.

**Tools:** After Effects for kinetic typography and text animators; Resolve Fusion for editable text/shape animation; Remotion for data-driven and reusable type systems.

**Relevant tool skills:**

- [After Effects — `after-effects`](https://www.skills.sh/iart-ai/motion-design-skills/after-effects)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill after-effects`  
  Covers text/shape composition workflows, expressions, rigs and reusable templates.
- [Fusion motion graphics — `cutagent-fusion-motion-graphics`](https://www.skills.sh/jindratilk/cutagent-sdk/cutagent-fusion-motion-graphics)  
  Install: `npx skills add https://github.com/jindratilk/cutagent-sdk --skill cutagent-fusion-motion-graphics`  
  Connects type hierarchy, graphic elements, masks and animation timing inside Fusion.
- [Remotion — `remotion-video`](https://www.skills.sh/iart-ai/motion-design-skills/remotion-video)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill remotion-video`  
  Useful for reusable title cards, animated captions and type systems driven by data or props.

**How we apply them:** define type roles and hierarchy before animating; test line breaks and contrast at final viewing size; animate entrance, reading hold and exit; give viewers enough time to read; avoid motion that competes with the message.

**Output:** a title system, kinetic typography sequence, caption package or reusable motion template.

### E. Editing, rhythm, transitions and narrative pacing

**Art objective:** control attention and emotion through shot order, duration, contrast, rhythm, transitions, reveals, pauses, escalation and resolution.

**Tools:** DaVinci Resolve for editorial control and timeline finishing; Remotion for code-authored sequences; FFmpeg for deterministic media operations and assembly.

**Relevant tool skills:**

- [DaVinci Resolve — `davinci-resolve` (terminalskills/skills)](https://www.skills.sh/terminalskills/skills/davinci-resolve)  
  Skill page: [skills.sh entry](https://www.skills.sh/terminalskills/skills/davinci-resolve)  
  Covers Resolve scripting for projects, media pools, timelines, grades, Fusion compositions and render jobs. It is automation-focused, not a replacement for learning editorial judgement.
- [Remotion — `remotion-video`](https://www.skills.sh/iart-ai/motion-design-skills/remotion-video)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill remotion-video`  
  Covers sequencing and frame-accurate timing for programmatic video.
- [FFmpeg — `ffmpeg` (magnus919/agent-skills)](https://www.skills.sh/magnus919/agent-skills/ffmpeg)  
  Install: `npx skills add https://github.com/magnus919/agent-skills --skill ffmpeg`  
  Teaches evidence-led media processing, probing, bounded extraction, transformations and verification.
- [FFmpeg Video Editing — `ffmpeg-video-editing`](https://www.skills.sh/cecil-ia-labs/ffmpeg-dev/ffmpeg-video-editing)  
  Install: `npx skills add https://github.com/cecil-ia-labs/ffmpeg-dev --skill ffmpeg-video-editing`  
  Covers precise trims, time ranges, speed changes, still-image video and normalisation for downstream editing.

**How we apply them:** create an edit decision/beat map; assemble the narrative in the timeline; test pace against picture and soundtrack; use transitions only when they communicate a relationship; review the complete sequence at real speed.

**Output:** an editable timeline or sequenced composition, plus a review export.

### F. Sound design, audio layers and mixing

**Art objective:** design a coherent soundtrack from independent elements and their interactions. Sound is not one layer. At minimum, evaluate dialogue/voice, music, sound effects, ambience/room tone, intentional silence and the relationships between them.

**Tool:** DaVinci Resolve Fairlight for integrated video sound post and mixing. A dedicated DAW can be added when a production requires deeper music composition or sound editing; no Reaper-specific skills are included here because this research pass did not verify a suitable Reaper tool skill.

**Relevant tool skills:**

- [Resolve Audio / Fairlight — `resolve-audio`](https://www.skills.sh/samuelgursky/davinci-resolve-mcp/resolve-audio)  
  Install: `npx skills add https://github.com/samuelgursky/davinci-resolve-mcp --skill resolve-audio`  
  Covers Fairlight audio workflows, timeline audio boundaries, bus routing and rough-mix planning.
- [Clean DaVinci Dialogue — `clean-davinci-dialogue`](https://www.skills.sh/forward-future/alexs-davinci-editing-skills/clean-davinci-dialogue)  
  Skill page: [skills.sh entry](https://www.skills.sh/forward-future/alexs-davinci-editing-skills/clean-davinci-dialogue)  
  Teaches an editable dialogue chain using noise reduction, expansion, EQ, compression and limiting, with listening and measurement checks. Confirm install instructions on the skill page.
- [DaVinci Resolve Audio Cleanup — `davinci-resolve-audio-cleanup-podcast`](https://www.skills.sh/chaiwithjai/davinci-resolve-claude-skills/davinci-resolve-audio-cleanup-podcast)  
  Install: `npx skills add https://github.com/chaiwithjai/davinci-resolve-claude-skills --skill davinci-resolve-audio-cleanup-podcast`  
  Covers rumble/hum removal, denoising, levelling and music ducking.
- [Sound design — `sound-design` (josearron/skills)](https://www.skills.sh/josearron/skills/sound-design)  
  Install: `npx skills add https://github.com/josearron/skills --skill sound-design`  
  Provides the design brief and cue-design logic: what an event should sound like, its material, envelope, pitch and spatial perspective. This is sound-design guidance, not a DAW operation manual.

**How we apply them:**

1. Keep dialogue, music, effects and ambience as distinct tracks/stems.
2. Design each sound cue for a specific visual event, material or emotional function.
3. Align transients and musical events to the intended visual timing without mechanically adding a sound to every movement.
4. Route related tracks to buses; use EQ, dynamics, reverb, delay, stereo placement and automation intentionally.
5. Manage masking and ducking so dialogue remains intelligible and important effects remain audible.
6. Listen to the complete mix on appropriate playback systems. Measurements support listening; they do not replace it.

**Output:** separate editable audio layers/stems, a routed mix session and a synchronised final soundtrack.

### G. Compositing, media processing, rendering and delivery

**Art objective:** combine elements cleanly, preserve the intended image and sound, and deliver a technically valid file in the required format.

**Tools:** After Effects and Resolve Fusion for visual compositing; Blender for 3D render passes; Remotion for code-authored compositions; FFmpeg/FFprobe for processing, encoding and verification.

**Relevant tool skills:**

- [After Effects — `after-effects`](https://www.skills.sh/iart-ai/motion-design-skills/after-effects)  
  Install: `npx skills add https://github.com/iart-ai/motion-design-skills --skill after-effects`  
  Includes export recipes, alpha-channel guidance, project hygiene and performance troubleshooting.
- [DaVinci Resolve — `davinci-resolve`](https://www.skills.sh/terminalskills/skills/davinci-resolve)  
  Skill page: [skills.sh entry](https://www.skills.sh/terminalskills/skills/davinci-resolve)  
  Covers render-job automation and project/timeline management.
- [FFmpeg Expert — `ffmpeg`](https://www.skills.sh/magnus919/agent-skills/ffmpeg)  
  Install: `npx skills add https://github.com/magnus919/agent-skills --skill ffmpeg`  
  Teaches probing inputs, selecting streams, applying media operations, rendering to a new output path and verifying the result.
- [FFmpeg Composition — `ffmpeg-composition`](https://www.skills.sh/cecil-ia-labs/ffmpeg-dev/ffmpeg-composition)  
  Install: `npx skills add https://github.com/cecil-ia-labs/ffmpeg-dev --skill ffmpeg-composition`  
  Covers multi-source construction, concatenation, transitions and slideshow-style sequences.

**How we apply them:** choose the required resolution, aspect ratio, frame rate, codec, audio format and alpha requirements; render; probe the result; inspect representative frames and audio; verify duration, dimensions, frame rate, streams and playback before delivery.

**Output:** a verified master render and any required platform-specific versions.

## 4. How the tools work together

A typical production can use this hand-off:

1. **Creative direction and storyboard:** establish the message, visual language, sequence, timing and sound direction.
2. **Design and asset creation:** create graphic assets and layouts; use Blender when the design requires 3D objects, environments or camera work.
3. **Motion authoring:** animate 2D elements in After Effects, 3D elements in Blender, or data-driven scenes in Remotion.
4. **Editorial assembly:** bring shots and assets into Resolve; establish the final sequence and pacing.
5. **Compositing and finishing:** use Fusion or After Effects for layered effects and compositing; grade and finish in Resolve.
6. **Sound post:** build the layered soundtrack in Fairlight, keeping dialogue, music, effects and ambience separately controllable.
7. **Render and verification:** export from the chosen authoring/finishing tool; use FFmpeg/FFprobe for conversion, inspection and technical checks.
8. **Review:** judge the actual moving image and complete soundtrack, not only project settings or still frames.

Not every project needs every tool. A simple typography-led piece might use After Effects and Resolve. A procedural 3D ident might use Blender, Resolve and FFmpeg. A repeatable data-driven series might use Remotion and FFmpeg, with Resolve for editorial/audio finishing when needed.

## 5. Tool skills are not the same as art skills

A tool skill can explain how to keyframe a property, edit an F-curve, build a node graph, route a bus or encode a file. It cannot by itself decide whether the motion has the right emotional weight, whether the composition is compelling, or whether a sound belongs in the scene.

The studio must keep both sides active:

- **Art review:** Is the creative decision effective?
- **Technical review:** Was it executed correctly in the chosen tool?
- **Integration review:** Do the image, motion, edit and separate sound layers work together?

A technically correct render can still be artistically weak. An excellent creative concept can also fail through poor timing, illegible type, broken compositing or a bad mix.

## 6. Skills research register

The entries below were located on skills.sh during this research pass. They are skill packages/instructions, not endorsements or proof of formal training quality. Some are broad guides, some are narrow recipes, and some focus on automation/API use. Check dependencies, supported software versions, operating-system limits, credentials and licensing before installation or execution.

| Tool/area | Verified skill | Skills.sh |
|---|---|---|
| After Effects | `after-effects` | [Open](https://www.skills.sh/iart-ai/motion-design-skills/after-effects) |
| Animation principles applied to motion graphics | `video-motion-graphics` | [Open](https://www.skills.sh/dylantarre/animation-principles/video-motion-graphics) |
| Blender animation | `blender-animation` | [Open](https://www.skills.sh/roble3/cc-blender-skill/blender-animation) |
| Blender procedural geometry | `blender-geometry-nodes` | [Open](https://www.skills.sh/edemaistre/blender-expert-skills/blender-geometry-nodes) |
| Blender general workflow | `blender-expert` | [Open](https://www.skills.sh/sandraschi/blender-mcp/blender-expert) |
| DaVinci Resolve automation | `davinci-resolve` | [Open](https://www.skills.sh/terminalskills/skills/davinci-resolve) |
| Resolve Fairlight audio | `resolve-audio` | [Open](https://www.skills.sh/samuelgursky/davinci-resolve-mcp/resolve-audio) |
| Dialogue cleanup in Fairlight | `clean-davinci-dialogue` | [Open](https://www.skills.sh/forward-future/alexs-davinci-editing-skills/clean-davinci-dialogue) |
| Dialogue/music cleanup | `davinci-resolve-audio-cleanup-podcast` | [Open](https://www.skills.sh/chaiwithjai/davinci-resolve-claude-skills/davinci-resolve-audio-cleanup-podcast) |
| Remotion | `remotion-video` | [Open](https://www.skills.sh/iart-ai/motion-design-skills/remotion-video) |
| Fusion motion graphics | `cutagent-fusion-motion-graphics` | [Open](https://www.skills.sh/jindratilk/cutagent-sdk/cutagent-fusion-motion-graphics) |
| Sound design | `sound-design` | [Open](https://www.skills.sh/josearron/skills/sound-design) |
| FFmpeg processing and verification | `ffmpeg` | [Open](https://www.skills.sh/magnus919/agent-skills/ffmpeg) |
| FFmpeg timeline composition | `ffmpeg-composition` | [Open](https://www.skills.sh/cecil-ia-labs/ffmpeg-dev/ffmpeg-composition) |
| FFmpeg single-video editing | `ffmpeg-video-editing` | [Open](https://www.skills.sh/cecil-ia-labs/ffmpeg-dev/ffmpeg-video-editing) |

## 7. Recommended learning and implementation order

The studio should learn and validate the production chain in manageable stages:

1. **2D motion foundation:** After Effects, with the animation-principles bridge skill. Practise hierarchy, key poses, spacing, easing, anticipation and kinetic typography.
2. **3D foundation:** Blender. Practise modelling, materials, lighting, camera framing, keyframes and procedural geometry.
3. **Editorial and finishing:** Resolve. Practise timeline editing, colour, Fusion compositing, Fairlight routing and mix review.
4. **Programmatic production:** Remotion. Practise frame-based animation, reusable compositions, data-driven graphics and deterministic rendering.
5. **Media pipeline:** FFmpeg/FFprobe. Practise extraction, stream handling, encoding and independent output verification.

This is a proposed learning order, not a requirement that all tools be mastered before production begins. Select the tools needed for the actual brief and deepen the relevant skills as projects demand.

## 8. Acceptance test for every future tool skill

Before adding a skill to the studio's approved toolkit, answer:

- Which artistic requirement does it help achieve?
- Which exact tool and version does it target?
- What specific operation or workflow does it teach?
- What inputs, dependencies, credentials, hardware or licences are required?
- What editable output or rendered result should it produce?
- How do we inspect and verify that result?
- Does it overlap with an existing skill, or fill a genuine capability gap?

Only keep skills that have a clear place in the production chain. The objective is not to collect the largest number of tools or skills. It is to build a coherent system that can translate artistic intent into high-quality, reviewable work.
