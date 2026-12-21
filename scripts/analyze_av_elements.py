#!/usr/bin/env python3
"""Evidence-first audiovisual analysis baseline for Stage 3.

Outputs separate detector evidence; it does not claim artistic labels are proven.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

try:
    import pytesseract
except Exception:
    pytesseract = None

try:
    import librosa
except Exception:
    librosa = None

from scenedetect import open_video, SceneManager
from scenedetect.detectors import AdaptiveDetector, ContentDetector, ThresholdDetector


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, check=True, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    return p.stdout


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    raw = run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
               "-of", "json", str(path)])
    return json.loads(raw)


def detect_scenes(path: Path, detector, label: str, out: Path) -> list[dict]:
    video = open_video(str(path))
    manager = SceneManager()
    manager.add_detector(detector)
    manager.detect_scenes(video=video, show_progress=False)
    scenes = manager.get_scene_list()
    rows = []
    for index, (start, end) in enumerate(scenes):
        rows.append({
            "scene_index": index + 1,
            "start_seconds": round(start.get_seconds(), 6),
            "end_seconds": round(end.get_seconds(), 6),
            "duration_seconds": round(end.get_seconds() - start.get_seconds(), 6),
            "detector": label,
        })
    with (out / f"scenes_{label}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else
                                ["scene_index", "start_seconds", "end_seconds",
                                 "duration_seconds", "detector"])
        writer.writeheader()
        writer.writerows(rows)
    return rows


def extract_frame(cap, seconds: float):
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, seconds) * 1000)
    ok, frame = cap.read()
    return frame if ok else None


def visual_evidence(path: Path, metadata: dict, boundaries: list[float], out: Path) -> dict:
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = frame_count / fps if fps else 0.0
    sample_times = sorted(set([round(t, 3) for t in np.arange(0, duration, 1.0)] +
                              [round(max(0.0, t + d), 3)
                               for t in boundaries for d in (-0.20, -0.04, 0.0, 0.04, 0.20)]))
    samples, ocr = [], []
    previous_gray = None
    motion = []
    for t in sample_times:
        frame = extract_frame(cap, t)
        if frame is None:
            continue
        h, w = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if previous_gray is not None and previous_gray.shape == gray.shape:
            diff = float(cv2.absdiff(previous_gray, gray).mean())
            flow = cv2.calcOpticalFlowFarneback(previous_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            magnitude = cv2.magnitude(flow[..., 0], flow[..., 1])
            motion.append({"time_seconds": t, "mean_frame_difference": round(diff, 4),
                           "median_optical_flow": round(float(np.median(magnitude)), 4),
                           "p95_optical_flow": round(float(np.percentile(magnitude, 95)), 4)})
        previous_gray = gray
        name = f"frame_{t:08.3f}s.jpg"
        cv2.imwrite(str(out / name), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
        samples.append({"time_seconds": t, "file": name, "width": w, "height": h})
        if pytesseract is not None:
            try:
                text = pytesseract.image_to_data(frame, output_type=pytesseract.Output.DICT)
                words = [{"text": text["text"][i].strip(),
                          "confidence": float(text["conf"][i])}
                         for i in range(len(text["text"]))
                         if text["text"][i].strip() and float(text["conf"][i]) >= 35]
                if words:
                    ocr.append({"time_seconds": t, "words": words})
            except Exception as exc:
                ocr.append({"time_seconds": t, "error": str(exc)})
    cap.release()
    return {"sampled_frames": samples, "frame_motion_metrics": motion, "ocr_candidates": ocr}


def audio_evidence(path: Path, out: Path) -> dict:
    audio_path = out / "audio_for_analysis.wav"
    try:
        run(["ffmpeg", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "22050",
             str(audio_path)])
    except Exception as exc:
        return {"status": "unavailable", "reason": str(exc)}
    if librosa is None:
        return {"status": "unavailable", "reason": "librosa not installed"}
    try:
        y, sr = librosa.load(str(audio_path), sr=22050, mono=True)
        duration = len(y) / sr if sr else 0
        hop = 512
        rms = librosa.feature.rms(y=y, hop_length=hop)[0]
        onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
        tempo = librosa.feature.tempo(onset_envelope=onset, sr=sr, hop_length=hop)
        rows = []
        for i, value in enumerate(rms):
            time = i * hop / sr
            rows.append({"time_seconds": round(time, 3), "rms": round(float(value), 7),
                         "spectral_centroid_hz": round(float(centroid[i]), 3)
                         if i < len(centroid) else None})
        with (out / "audio_features_approx_0.023s.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["time_seconds", "rms", "spectral_centroid_hz"])
            writer.writeheader()
            writer.writerows(rows)
        return {"status": "analysed", "duration_seconds": round(duration, 3),
                "sample_rate": sr, "estimated_tempo_bpm": [round(float(x), 2) for x in np.atleast_1d(tempo)],
                "onset_strength_frames": int(len(onset)),
                "note": "Waveform-derived candidates only; this is not perceptual listening, speech recognition, source attribution, or stem separation."}
    except Exception as exc:
        return {"status": "error", "reason": str(exc)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    source, out = Path(args.input), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    metadata = probe(source)
    duration = float(metadata.get("format", {}).get("duration", 0) or 0)
    video_stream = next((s for s in metadata.get("streams", []) if s.get("codec_type") == "video"), {})
    audio_streams = [s for s in metadata.get("streams", []) if s.get("codec_type") == "audio"]

    detectors = [
        (AdaptiveDetector(), "adaptive"),
        (ContentDetector(), "content"),
        (ThresholdDetector(), "threshold"),
    ]
    detector_results = {}
    boundary_times = set()
    for detector, label in detectors:
        scenes = detect_scenes(source, detector, label, out)
        detector_results[label] = scenes
        boundary_times.update(s["start_seconds"] for s in scenes[1:])

    boundaries = sorted(t for t in boundary_times if 0 < t < duration)
    visual = visual_evidence(source, metadata, boundaries, out)
    audio = audio_evidence(source, out) if audio_streams else {
        "status": "no_audio_stream", "note": "No audio stream reported by ffprobe."}
    report = {
        "source": str(source),
        "sha256": sha256(source),
        "duration_seconds": duration,
        "video_stream": video_stream,
        "audio_streams": audio_streams,
        "detectors": detector_results,
        "candidate_edit_boundaries_seconds": boundaries,
        "visual_evidence": visual,
        "audio_evidence": audio,
        "limits": [
            "Detector boundaries are candidates, not verified edit labels.",
            "A detector disagreement is retained, not hidden.",
            "Dissolves, wipes, match cuts, J/L cuts, montage functions and narrative meaning are not proven by this baseline.",
            "OCR results are text candidates, not typography classifications.",
            "Optical flow is not a reliable camera-versus-subject motion classifier by itself.",
            "Audio measurements do not replace listening and do not identify sources or original stems."
        ]
    }
    (out / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# Automated audiovisual evidence report",
        "",
        f"- Source: `{source.name}`",
        f"- SHA-256: `{report['sha256']}`",
        f"- Duration: {duration:.3f} seconds",
        f"- Video: {video_stream.get('width')}×{video_stream.get('height')} at {video_stream.get('avg_frame_rate') or video_stream.get('r_frame_rate')}",
        f"- Audio streams: {len(audio_streams)}",
        "",
        "## Candidate edit boundaries",
        "",
        "These are machine-generated candidates. They are not yet confirmed edit classifications.",
        "",
    ]
    lines += [f"- {t:.3f}s — reported by: " + ", ".join(
        label for label, scenes in detector_results.items()
        if any(abs(s["start_seconds"] - t) < 0.0001 for s in scenes[1:]))
        for t in boundaries] or ["- None reported."]
    lines += ["", "## Detector scene counts", ""]
    lines += [f"- {label}: {len(scenes)} scenes" for label, scenes in detector_results.items()]
    lines += ["", "## OCR candidates", ""]
    lines += [f"- {item['time_seconds']:.3f}s: " + " ".join(w["text"] for w in item.get("words", []))
              for item in visual["ocr_candidates"] if item.get("words")] or ["- No confident text candidates."]
    lines += ["", "## Audio measurements", "", json.dumps(audio, indent=2),
              "", "## Limitations", ""]
    lines += [f"- {item}" for item in report["limits"]]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote evidence report to {out}; {len(boundaries)} unique candidate boundaries.")


if __name__ == "__main__":
    main()
