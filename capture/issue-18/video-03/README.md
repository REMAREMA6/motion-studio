# Video 03: Van Dijk vs PSG recreation

Run from a folder beside the reference and clips: `m.py` (find each shot's source), `t.py` (frame-by-frame framing), `t2.py` then `t3.py` (timing for the Neymar shot), `r.py` (render). The video is not stored here.

- Source for almost every shot: the zEb8Li_f8Z4 clips, same frames as the reference.
- Two shots have no source footage (reference 8.7-10.0 s and 18.4-19.9 s, wide play near the centre circle). Other wide play from the same match stands in.
- Grade: colour matrix and light falloff fitted per shot against the reference.
- No watermarks or end card added.
- Checked by frames only. The sound is the reference's own audio and was not listened to.

## Version 2 (`r2.py`)
- Run `r2.py` after the steps above; it uses the functions in `r.py`.
- Grey from each tackle until the clip ends; eight actions re-timed to meet "money".
- "money" times in this sound: 1.42 + 1.672 x k seconds (read with Whisper, about 0.2 s uncertainty on the early ones; not confirmed by ear).
- Slow motion uses blended frames, so there is slight ghosting around 5 s.

## Version 3 (`r3.py`)
- Run `r3.py`; it builds on `r2.py`.
- Six short hits get a zoomed grey replay (0.72 s). The next clip starts that much later; its hit still lands on "money".

## Version 4 (`r4.py`, the current one)
- Run `r4.py`; it builds on `r2.py`.
- Owner could not follow version 3. Now six hits, evenly spaced: colour run-up with Van Dijk marked (white triangle when he is small), hit on "money", about 2 s of grey (short live part, then a zoomed slow replay), next clip.
- Sources: clip and contact frame per hit are in the `HITS` table.
- Checked by frames only; sound not listened to.
