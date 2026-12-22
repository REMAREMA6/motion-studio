# Found skills and tools (not installed or run here)

Found by searching on 2026-12-22. What is written here is what each page says about itself. None of these was run, and none was security reviewed by us. Read a skill's files before installing it.

## Cuts, scenes, frames
- **PySceneDetect** (Breakthrough/PySceneDetect). Library and command line. Detectors: content (fast cuts), adaptive (rolling average), threshold (fade in and out), histogram, hash. Its own benchmark page lists recall on fade sets as low for the fast-cut detectors. https://github.com/Breakthrough/PySceneDetect
- **video-frames-skill** (mugnimaestra). Extracts frames with ffmpeg, with scene-change detection, resizing for model vision, OCR mode. https://github.com/mugnimaestra/video-frames-skill
- **ffmpeg-analyse-video** (fabriqaai). Scene detection and frame extraction with ffmpeg, then sub-agents for analysis. https://skills.sh/fabriqaai/ffmpeg-analyse-video-skill/ffmpeg-analyse-video
- **video-scene-analyzer** (soheik). Scene boundaries to structured JSON with summaries and tags. https://skills.sh/soheik/agent-skills/video-scene-analyzer
- **video-analyzer** (AbsolutelySkilled). ffprobe, scene detection, silence and volume detection, AI vision on frames. https://eliteai.tools/agent-skills/video-analyzer
- **analyzing-video** (bsisduck), **analyze-video** (barefootford/buttercut), **claude-video-analyzer** (ItachiDevv; modes include every frame and keyframes, with clip export). Similar frame-and-scene workflows.
- **ffmpeg-skill family** (kajisho5): ffmpeg-skill with probe, silence and scene scripts, plus media-analysis, transcription and subtitle skills. https://github.com/kajisho5/ffmpeg-skill

## Picture measurements in ffmpeg itself
- `freezedetect` (freeze), `blackdetect`, `cropdetect` (black bars) are ffmpeg filters. Freeze detection compares frames against a noise floor and reports start and duration. https://ffmpeg.org/ffmpeg-filters.html

## Sound
- **audio-analyzer** (dkyazzentwatwa): tempo, key, frequency analysis, loudness. https://skills.sh/dkyazzentwatwa/chatgpt-skills/audio-analyzer
- **librosa skill** (agentskillexchange listing) for beats, onsets, spectral features. https://claudskills.com/skills/librosa-python-audio-music-analysis-library/
- **music-analyze** (benzema216): rhythm, emotion, timbre, tonality, lyrics, onset in one JSON. https://skills.sh/benzema216/dreamina-claude-skills/music-analyze
- **audio-analysis-mcp** (zachswift615): numbers, spectrogram images and pitch tracking for audio. https://glama.ai/mcp/servers/@zachswift615/audio-analysis-mcp
- **Demucs** (facebookresearch): splits music into drums, bass, vocals and other (a six-stem model adds guitar and piano). https://pypi.org/project/demucs/
- **video-toolkit** (emdashcodes): ffmpeg plus Whisper transcription, with a Gemini-based music identification script. https://skills.sh/emdashcodes/claude-code-plugins/video-toolkit

## Models that watch the video
- **gemini-video-understanding** (einverne, mrgoonie versions): analyse a local file or a YouTube URL, clip a time range. https://skills.sh/mrgoonie/xxxnaper/gemini-video-understanding
- **claude-vision** (mikefutia): sends a video to Gemini, returns a report with scenes and transcript. https://github.com/mikefutia/claude-vision
- **video-agent-skills** (dunctk): Gemini describe, critique and compare against a reference. https://github.com/dunctk/video-agent-skills
- **iopho-analyzing-videos**: writes a storyboard file from a video with Gemini. https://skills.sh/iopho-team/skills/iopho-analyzing-videos
- **video-analysis** (starchild-ai-agent): native model understanding or frame extraction with transcription. https://www.skills.sh/starchild-ai-agent/official-skills/video-analysis

## Reminder
A model that watches can hallucinate. Every answer from one is checked against measures and stills (see `skills/av-study-with-gemini`).
