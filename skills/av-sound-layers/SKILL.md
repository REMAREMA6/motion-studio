---
name: av-sound-layers
description: Measure the sound track of a video: level over time, silence spans, onsets, tempo and beats. Use for Stage 2 Pass 6 (silence, level changes, rhythm) and as input to Pass 7.
---
# Sound layers (measures only)

**Stage 2 know-how:** sound studied layer by layer; silence and level changes; rhythm.

## Run
`python3 -I scripts/sound_layers.py VIDEO_OR_AUDIO > sound.json`  (needs librosa, ffmpeg)

## Output
`has_audio`, level per second (dB), the 5th to 95th percentile level range, silence spans (under -60 dB for 0.3 s or more), onset times, tempo estimate, beat times.

## Notes learned while testing
- librosa's default onset picking divides by the loudest onset. One loud sound after silence then hides every quieter one. The script uses a threshold based on the envelope's own spread instead.
- The first 0.1 s of decoded audio often gives a false onset; it is dropped.

## Does not do
Name sounds, separate speech from music, or find sections of a song. For splitting a mix into vocals, drums, bass and the rest, use a source separation tool (Demucs is one), then run this on each part. For words, use a transcription tool. Listening (causal, semantic, reduced) still decides what a sound is.
