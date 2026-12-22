#!/usr/bin/env python3
"""Measure the sound track: level over time, silence, onsets, tempo and beats.
Usage: python3 -I sound_layers.py VIDEO_OR_AUDIO > sound.json
Stage 2 steps served: Pass 6 (silence, level changes, rhythm), input for Pass 7 (sync).
It does NOT separate speech from music or name sounds (use a stem tool or a listener for that).
"""
import sys, json, subprocess, tempfile, os
import numpy as np, librosa

def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())

def main(path):
    if not has_audio(path):
        json.dump({"has_audio": False}, sys.stdout); return
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "22050", wav], check=True)
        y, sr = librosa.load(wav, sr=22050, mono=True)
    hop = 512
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    db = 20 * np.log10(rms + 1e-9); t = librosa.frames_to_time(np.arange(len(db)), sr=sr, hop_length=hop)
    silent = db < -60
    spans = []; i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j + 1 < len(silent) and silent[j+1]: j += 1
            if t[j] - t[i] >= 0.3: spans.append({"start": round(float(t[i]), 3), "end": round(float(t[j]), 3)})
            i = j
        i += 1
    # Do not use the default normalisation: one very loud onset (for example sound after digital silence)
    # would make every quieter onset fall below the threshold. Use a threshold relative to the envelope's own spread.
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    med = float(np.median(env)); mad = float(np.median(np.abs(env - med))) + 1e-6
    onsets = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time", normalize=False,
                                        delta=4 * mad, wait=3, pre_max=3, post_max=3, pre_avg=10, post_avg=10)
    onsets = onsets[onsets >= 0.1]  # the first moments of decoded audio often show a false onset
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop, units="time")
    tempo = float(np.atleast_1d(tempo)[0])
    sec = [round(float(db[(t >= s) & (t < s + 1)].mean()), 1) for s in range(int(t[-1]))] if len(t) else []
    json.dump({
        "has_audio": True, "duration_s": round(len(y) / sr, 3),
        "level_db_per_second": sec,
        "level_range_db": [round(float(np.percentile(db, 5)), 1), round(float(np.percentile(db, 95)), 1)],
        "silence_spans": spans,
        "onsets_s": [round(float(x), 3) for x in onsets],
        "tempo_bpm_estimate": round(tempo, 1), "beats_s": [round(float(x), 3) for x in beats],
        "limits": ["Tempo and beats are only meaningful when there is a steady pulse for many beats; in short clips treat them as a guess.",
                   "Onsets include every sudden sound (speech starts, effects, music hits). They say when, not what.",
                   "No speech or music separation here; that needs a stem tool or listening (Chion: causal and semantic listening)."]},
              sys.stdout, indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
