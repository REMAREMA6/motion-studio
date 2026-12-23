# Training plan: two real models for Motion Studio

Issues: #10 (recognise the 1,005 elements) and #11 (expert decisions from the mental model).
Status: planning only. Nothing has been trained yet. Story roles (impact, build-up, cliffhanger) are parked on purpose.

## 1. What we are building, in plain words

- **Model 1 (issue #10).** Give it a video. It lists the audio and visual elements it finds, with the time of each. It covers the 1,005 names in the Stage 1 index.
- **Model 2 (issue #11).** Same kind of input. It makes expert editing decisions and gives the reason, the way the mental model does. It must catch a problem and say why, for example sound landing before the picture.
- **Proposal: one base model, two adapters.** A LoRA adapter is a small add-on file trained on top of a base model. Model 1 and Model 2 share the same base and each has its own adapter. This keeps everything inside one free GPU. The owner can overrule this.

## 2. The hardware we really have (measured 2026-12-23)

We connected a real Colab notebook through the InstaBox machine and ran a check cell.

| Item | Measured |
|---|---|
| GPU | Tesla T4, 15,360 MiB video memory (driver 580.82.07, CUDA 13.0) |
| RAM | 12 GB |
| CPU | 2 cores |
| Disk | about 113 GB, wiped when the session ends |
| Python | 3.13 |
| Default runtime | CPU only. The T4 has to be chosen under Runtime, Change runtime type. |
| Free choices in that menu | CPU, T4 GPU, v5e-1 TPU. A100, H100, L4, G4 and v6e were greyed out (paid). |

What this means:
- The T4 is an older GPU. It has no native bf16 and no FlashAttention 2, so training runs in fp16 with 4-bit weights (QLoRA).
- Google does not guarantee session length, idle time or GPU type on the free tier. Earlier research found up to about 12 hours per session, but it can be cut. Every run must save checkpoints to Google Drive or Hugging Face, never only to the Colab disk.
- 12 GB RAM and 2 cores means we cannot decode raw video during training. We prepare the data first (sampled frames, audio features) and train from that.
- The Colab link to InstaBox needs one click on a "Connect" dialog each time a session starts.
- Fallback: Kaggle free tier (P100 16 GB or 2 x T4, about 30 GPU-hours a week).

## 3. Base model shortlist

| Candidate | Takes | Fit on a 15 GB T4 | Verdict |
|---|---|---|---|
| **Qwen3-VL-4B-Instruct** (4-bit, via Unsloth) | video + text | Unsloth documents free-Colab training of the 8B model, and a 4-bit 4B build exists. Video uses far more memory than images, so 4B first, 8B if memory allows. | **Primary for the picture side** |
| Qwen3-VL-8B (4-bit) | video + text | Documented for free Colab on images. Video is untested. | Upgrade path |
| **video-SALMONN 2+ 3B** | video + audio + text | Released as a 3B checkpoint, with an audio-aligned version meant for further fine-tuning. T4 fit not tested. | **Alternate: one model that hears and sees** |
| Qwen2.5-Omni-3B | video + audio + text | The project's own table lists at least 18.38 GB for a 15 s video in BF16 (inference only). | **Does not fit** |
| Qwen2.5-Omni-7B | same | at least 31.11 GB for 15 s | **Does not fit** |
| Oscars (Qwen2-VL-7B + LoRA on VEU-50K) | video + text | Paper says it beats the open Vid-LLMs it was compared with by 28.3%. I found no link to its weights. | Cannot rely on it. Its data recipe is still useful. |

Plan for audio: Qwen3-VL cannot hear. Sound elements go to a separate small audio model (an AudioSet-pretrained classifier from Hugging Face, fine-tuned on our sound labels). A thin step merges both outputs into one element list with times. For picture-to-sound timing we measure offsets with signal analysis and use an audio-video sync model (Synchformer) as a check.

**Decision gate before any long training:** run a one-hour feasibility test on the T4 with about 20 clips. Test (a) Qwen3-VL-4B + audio model and (b) video-SALMONN 2+ 3B. Record peak memory, speed and whether each answers on audio. Pick one and write the result into issue #10.

## 4. Data: what exists and what we must make

Full list with sizes and links is in `DATASETS.md`. Summary:

- **Public data covers the basics only:** shot size, angle and movement; cut types (including J-cut, L-cut, smash cut, match cut); transitions; general sound events; audio-video sync; some beat and music structure; some visual effects.
- **It does not cover most of the 1,005 names.** Issue #9 found 837 of 1,004 names have no capture method at all. Those need data we make.
- **Three ways we make data:**
  1. **Generated clips where the answer is known by construction.** We render clips with ffmpeg or Remotion on GitHub Actions: apply a known effect, a known transition, or shift the audio by a known amount. The label is exact because we made it.
  2. **Real footage labelled by AI and then checked by us.** AI drafts, we correct. Gemini is never trusted alone.
  3. **Hand-written decision examples from the mental model** (for Model 2): moment, correct decision, reason, and a wrong version.
- **Gold test set:** footage the model never trains on, labelled and checked by us. All scores come from this set.

## 5. Training steps

**Model 1**
1. Freeze the label list: all 1,005 names with a one-line definition each (from Stage 1).
2. Coverage map: for each name, which dataset gives examples, or "we generate it".
3. Stage A: train on the public sets for the families they cover.
4. Stage B: add generated and hand-checked data for the rest.
5. Test on the gold set. Report per element: found, missed, wrongly claimed.
6. Re-run the Issue 9 coverage count with the model included.

**Model 2**
1. List the principles in the mental model (`payload/mental-model/` in the `video-editing-agent` repo) as separate trainable items.
2. For each, build examples: moment, measured facts, decision, reason, plus wrong versions. Facts such as timing offsets are measured by script, not guessed.
3. Start from public "why was this edit chosen" data (VEU-Bench judging tasks, AutoTransition, AutoMatch) so the model learns the style of answer.
4. Train the second adapter on our examples.
5. Test on unseen videos. Check against our own judgment, not only another AI.

A principle is never taught from one example clip. Each principle needs varied clips, so the model learns the meaning and not one picture.

## 6. Where things run

- Preparing data, generating clips, scoring: GitHub Actions, as CONTRIBUTING.md requires.
- Training itself needs a GPU, which Actions does not have. It runs on Colab, as the owner asked. Each run's notebook, settings and result go into the issue.
- Videos live in Sanity. Downloads from YouTube are done by the owner's agent, in timestamp windows only, never whole videos. Prefer datasets that are not YouTube-based first (Zenodo, Hugging Face), because YouTube blocks bulk downloads.

## 7. Materials-ready checklist (nothing trains until all are ticked)

See the same checklist in issues #10 and #11.

- [x] Colab hardware measured (T4, 15 GB, 12 GB RAM)
- [ ] Feasibility test run and base model chosen
- [ ] Label list frozen (1,005 names with definitions)
- [ ] Coverage map: every name tied to a dataset or "we generate"
- [ ] Licences recorded for every dataset we use
- [ ] Non-YouTube public sets downloaded and stored
- [ ] YouTube-based sets: window list handed to the owner's agent
- [ ] Generator scripts and workflow for known-answer clips
- [ ] Gold test set built and checked by us
- [ ] Model 2 principle list and first decision examples reviewed by the owner
- [ ] Training notebook tested end to end on about 20 examples on the T4
- [ ] Scoring script ready, reports per element
- [ ] Checkpoint saving to Drive or Hugging Face tested

## 8. Known risks

- Free Colab can cut a session or hand out a different GPU. Mitigation: frequent checkpoints, Kaggle as a fallback.
- Many dataset licences are unstated or non-commercial. Some (such as TransVLM) are CC BY-NC-SA. Each use is checked before it enters training.
- Some sets are AI-generated effects (Omni-VFX, EffectData), which differ from real edited footage. They are supplementary only.
- Public datasets are strong on shots and cuts, weak on sound design and motion graphics. Expect most of the work in generated and hand-checked data.
- Python 3.13 on Colab is new. Some training libraries may need a pinned version. The feasibility test will show this early.
