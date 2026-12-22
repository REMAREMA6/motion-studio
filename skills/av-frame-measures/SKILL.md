---
name: av-frame-measures
description: Per-shot picture measures: frame size, aspect, black bars, brightness, colour, and text read on screen. Use for Stage 2 Pass 3 (dimensions per unit) and text on screen in Pass 4.
---
# Frame measures

**Stage 2 know-how:** mode D, values that always have one: aspect and layout, exposure, colour; text and graphics.

## Run
`python3 -I scripts/frame_measures.py VIDEO cuts.json > frames.json`  (needs ffmpeg, tesseract, opencv)

## Output
Frame size, aspect, picture area after black-bar crop, and for the middle frame of each shot: brightness, saturation, dominant hue (12 bins), words read.

## Does not do
It looks at one frame per shot. It does not name a look or grade, shot scale, angle, composition or movement. Those need a person or a model that watches (see av-study-with-gemini) and a check. Words found are what is on screen, not proof of why.
