# Automated audiovisual evidence report

- Source: `test-video-01.mp4`
- SHA-256: `032b961d107d6665156f1322bd8b3df89fab4feaf6acf09acca867b998439793`
- Duration: 21.867 seconds
- Video: 972×1080 at 60/1
- Audio streams: 1

## Candidate edit boundaries

These are machine-generated candidates. They are not yet confirmed edit classifications.

- 0.650s — reported by: adaptive
- 1.000s — reported by: content
- 1.050s — reported by: adaptive
- 3.400s — reported by: adaptive, content
- 6.500s — reported by: adaptive, content
- 6.750s — reported by: adaptive
- 7.033s — reported by: adaptive
- 7.183s — reported by: content
- 9.400s — reported by: adaptive, content
- 12.500s — reported by: adaptive, content
- 14.300s — reported by: adaptive, content
- 15.750s — reported by: adaptive, content
- 17.150s — reported by: adaptive, content
- 18.500s — reported by: adaptive, content

## Detector scene counts

- adaptive: 13 scenes
- content: 11 scenes
- threshold: 0 scenes

## OCR candidates

- 5.000s: Q ex!
- 11.000s: 7

## Audio measurements

{
  "status": "analysed",
  "duration_seconds": 21.867,
  "sample_rate": 22050,
  "estimated_tempo_bpm": [
    103.36
  ],
  "onset_strength_frames": 942,
  "note": "Waveform-derived candidates only; this is not perceptual listening, speech recognition, source attribution, or stem separation."
}

## Limitations

- Detector boundaries are candidates, not verified edit labels.
- A detector disagreement is retained, not hidden.
- Dissolves, wipes, match cuts, J/L cuts, montage functions and narrative meaning are not proven by this baseline.
- OCR results are text candidates, not typography classifications.
- Optical flow is not a reliable camera-versus-subject motion classifier by itself.
- Audio measurements do not replace listening and do not identify sources or original stems.
