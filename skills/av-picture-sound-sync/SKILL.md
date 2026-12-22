---
name: av-picture-sound-sync
description: Test whether cuts land on sound onsets or beats more often than chance. Use for Stage 2 Pass 7 (picture with sound).
---
# Picture and sound sync

**Stage 2 know-how:** where do picture and sound lock together, lead, lag or contradict (mode R).

## Run
`python3 -I scripts/sync_check.py cuts.json sound.json > sync.json` (cuts.json from av-cuts-and-rhythm, sound.json from av-sound-layers)

## Output
For onsets and for beats: the fraction of cuts within 0.08 s, the fraction expected by chance (random cut times, 500 trials), and the chance that random times do at least as well.

## How to use it
Evidence only. A low chance value says the sync is probably meant; it does not say what it does in the story. Run the mute test by ear for the rest. With few cuts (under about 8) the result is weak. It does not measure lead or lag; widen the tolerance and compare.
