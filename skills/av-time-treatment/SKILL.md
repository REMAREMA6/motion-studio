---
name: av-time-treatment
description: Find freezes (held frames after motion) and hints of slow motion in a video. Use for Stage 2 Pass 4 (time treatments).
---
# Time treatment

**Stage 2 know-how:** time treatments (speed changes, freezes) are spans (mode S) with a start, an end and a way in and out.

## Run
`python3 -I scripts/time_treatment.py VIDEO > time.json`

## Output
- `freezes`: start, end, and `kind`. `held_after_motion` is a real freeze. `still_picture_or_static_source` means the picture never moved before it (title card, photo): that is a still, not a freeze.
- `slow_motion_hints`: one-second windows where 25 to 90 percent of frames repeat. A hint only (flag ?).

## How to use it
Confirm every freeze on two stills (start and end). For a hint, compare how fast things move inside the shot with how fast they would move in life. Slow motion made by smooth interpolation shows no repeated frames and is not found here. Say what the freeze is doing in the story (Pass 9).
