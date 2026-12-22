---
name: av-cuts-and-rhythm
description: Find shot boundaries (hard cuts, fades) in a video and describe cutting rhythm (count, average shot length, spread, speeding up or slowing down). Use for Stage 2 Pass 2 (units) and Pass 8 (pacing).
---
# Cuts and rhythm

**Stage 2 know-how this carries out:** mark every shot boundary (Pass 2); count and look at the spread of shot lengths (principle P12); pacing over time (Pass 8).

## Run
`python3 -I scripts/cuts_rhythm.py VIDEO > cuts.json`  (needs opencv-python-headless, numpy)

## Output
Hard-cut times, fades (start, end, in or out), a numbered shot list with lengths, and a rhythm block: shot count, average and median length, shortest, longest, spread (cv), trend.

## How to use it
1. Treat the list as a first draft. Look at one still just before and after every boundary (test T-boundary in the method). Fix by hand.
2. Report the spread and the trend, not only the average (a video can average 2 s and still be a mix of 0.5 s and 5 s shots).
3. Write the result in the record as mode **S** (shots) and **P** (pacing).

## Does not do
Dissolves, wipes and whip-pans are not found. A cut between two very similar shots can be missed; fast action inside one shot can look like a cut. Say so in the record when it matters. For dissolves use a second look by eye or a model that watches the video (see av-study-with-gemini), and check it.
