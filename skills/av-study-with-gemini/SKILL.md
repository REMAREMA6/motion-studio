---
name: av-study-with-gemini
description: Protocol for asking a video-watching model (Gemini) about the CONTEXT and MEANING of a reference video, its raw clips and the finished video, then checking the answers. Use for Stage 2 Pass 0, 1, 9 and 10. Untested end to end.
---
# Study with Gemini (protocol, no script)

Uses the gemini-automation skill for access (never print its service key). This file is the protocol; it has not been run on a real video yet.

## Rules (from the owner's workflow)
1. Ask for **context and meaning**, not a description of what is on screen: where the song, meme or clip comes from, what it meant there, why it was used here, what message the video passes.
2. When studying our finished video, show Gemini all three together: the reference video, the raw clips used, and the finished video.
3. Never trust Gemini alone. Check each answer with the measures (cuts, time, sound, sync, frames) and with your own look at stills. Write down where they disagree.
4. An example is never a definition. Do not give Gemini an example as if it were the rule.

## Prompt shapes
- Context: "What is the origin of the sound and of each clip? What did it mean there? Why would someone put them together here? Answer with what you are sure of and mark guesses."
- Meaning: "What message does this video pass, and which moments carry it? For each, say what it does for the message, not what is shown."
- Match: "Do the finished video and the reference tell the same story (same meaning)? Where do they differ in meaning?"

## Record
Keep three columns: what Gemini said, what the measures or stills show, status (agree, disagree, unknown).
