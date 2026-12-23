# YouTube transcripts: request for an agent that can reach YouTube

Written 2026-12-23. Belongs to issues #10 and #11.

## Why this exists

On 2026-12-23 I searched YouTube for 12 queries and got 45 videos. I could not pull a single transcript: YouTube refused the caption download for every one of them. So none of the 45 was read. By title, most look like generic tutorials, not people describing their own dataset. The list below is a starting point, not a result.

## The prompt to give the agent (intent, not instructions)

We are building two small models for video editing. The first must recognise audio-visual elements in finished videos: text animation and kinetic typography, motion graphics, visual effects and overlays, colour grading, transitions, sound effects and whooshes, speed ramps, lighting, composition, camera moves, and how sound and picture line up. The second must learn the decisions an expert editor makes: what to cut, when, and why.

We need to know what real people have done when they trained a model on a dataset of this kind. We are looking for personal experience: someone who took a particular dataset, trained on it, and says what it was, where it came from, what worked and what broke. We do not want tutorials about how to use a tool, product pitches, or hype. A speaker who only explains how to click through something is not what we are after.

What we would like back, for each video you open: the video's own public captions as plain text, one file per video named by its video ID; one line saying what the video really is and whether the speaker used a dataset of their own; and any dataset names or links the speaker says out loud or puts in the description.

The 45 links below are only a start, and most look generic. Please also search YouTube yourself for people who trained or fine-tuned on video-effect, text-animation, motion-graphics, sound-effect, shot-boundary, beat-sync or editing-decision datasets, and add what you find, with the same three things.

Boundaries: public captions only. If a speaker says their dataset is paid, gated or by request, note that and leave it; do not chase it. Do not get past a login, a paywall or a bot check. If a video has no captions, say which one and move on.

## The 45 videos

1. https://www.youtube.com/watch?v=fGr1aGhXXdQ | Fine Tuning Video Generation Models, Adam Lucek
2. https://www.youtube.com/watch?v=r0RspiLG260 | How to Train YOLO Object Detection Models in Google Colab, Edje Electronics
3. https://www.youtube.com/watch?v=syH-T9OSMqk | How to Train an LLM on Your Own Data, Decodo
4. https://www.youtube.com/watch?v=fCUkvL0mbxI | Training Your Own AI Model Is Not As Hard As You Think, Steve (Builder.io)
5. https://www.youtube.com/watch?v=I9KLzJO-qYo | I Trained Claude to Edit Like a Video Editor, Edita Visuals
6. https://www.youtube.com/watch?v=tHhlKXpJEHE | I Fully Automated My Video Editing With Claude, Ben AI
7. https://www.youtube.com/watch?v=eKdCZx0lwoE | Don't Use Claude for Motion Graphics Until You Watch This, vidIQ
8. https://www.youtube.com/watch?v=RrpMSoD9fe4 | How To Make Motion Graphics With AI, AI Century
9. https://www.youtube.com/watch?v=uveKkeAwvYw | How to Start Making Professional AI Motion Graphics, Roboverse
10. https://www.youtube.com/watch?v=0l07b_Aj1Mc | How to Create Motion Graphics with AI in 3 Clicks, Youri van Hofwegen
11. https://www.youtube.com/watch?v=eFog2ttK95g | How To Build Claude Motion Graphics Better Than 90% Of People, AI LABS
12. https://www.youtube.com/watch?v=keqaa_122xE | How to Create Motion Graphics with AI (Full Guide), Thomas Creates
13. https://www.youtube.com/watch?v=e5u55hKDVZU | How to Animate Kinetic Typography with AI for FREE, Clueso
14. https://www.youtube.com/watch?v=cK8MCmahXdM | How to Create a Kinetic Typography Video, Andrej Maver
15. https://www.youtube.com/watch?v=xXgkL2t24O4 | 10 Kinetic Typography Trends for 2026, Kinetic Type Lab
16. https://www.youtube.com/watch?v=MWEZ7jmOjWA | How to Make Kinetic Typography with AI, Fotor
17. https://www.youtube.com/watch?v=r1mYZlIggwQ | Viral 3D Kinetic Typography Reels Without After Effects, Ramzan
18. https://www.youtube.com/watch?v=CKz6KudcaLs | Kinetic Typography in Claude: 5 Text Animations From One Sentence, Opus 5.5 Video
19. https://www.youtube.com/watch?v=JcDnoEtsoCU | 10 Free Dataset Resources for Your Next Project, CareerFoundry
20. https://www.youtube.com/watch?v=PExdWWcxmro | Best Places to Find Datasets for Your Projects, Alex The Analyst
21. https://www.youtube.com/watch?v=4FZyHnMQRuc | Where to get FREE Datasets to practice Data Analytics, Chandoo
22. https://www.youtube.com/watch?v=196h4JsqmZc | Create Datasets for Voice Model Training on Google Colab, NanoNomad
23. https://www.youtube.com/watch?v=h27Sedb_v08 | AI video training dataset creation software (LTX2.3 / wan2.2), 大雄
24. https://www.youtube.com/watch?v=gJ9S_2eewoQ | 3 Code Datasets for Training Coding Agents, DefinedAI
25. https://www.youtube.com/watch?v=3kRB2TXewus | What Is Hugging Face and How To Use It, Angel Poon
26. https://www.youtube.com/watch?v=P-zcQ93BW2w | HyperFrames: Open-Source AI Video Editor, Skingko Daily Moments
27. https://www.youtube.com/watch?v=qFjMr8vF5VY | Install ANY Huggingface Model With Ollama, Misfit AI
28. https://www.youtube.com/watch?v=1iVtMMS9zrE | Hugging Face Tutorial: How to Use Open Source Ai, Jigs Dev
29. https://www.youtube.com/watch?v=RBo3MihCQFk | Learn Hugging Face in 30 Minutes (2026), chandru selvaraj
30. https://www.youtube.com/watch?v=WxeR3-kmHFI | Nearly 9,000 abliterated AI models on Hugging Face, David Ondrej
31. https://www.youtube.com/watch?v=Gm0adf5E2qc | Fine-Tune Qwen2.5 on Custom Data on Free Google Colab, Fahd Mirza
32. https://www.youtube.com/watch?v=HFcoEBqMOS8 | Fine-Tune Qwen3.8 27B on Your Own Dataset Locally, Fahd Mirza
33. https://www.youtube.com/watch?v=9LU90uI4WRU | Fine-Tune Qwen3.5 0.8B Locally On Your Own Dataset, Fahd Mirza
34. https://www.youtube.com/watch?v=3ypHZayanBI | Fine-Tune Visual Language Models (VLMs), Uygar Kurt
35. https://www.youtube.com/watch?v=BJgjYhJf7h4 | QWEN-3: Easiest Way To Fine-Tune With Reasoning, Prompt Engineering
36. https://www.youtube.com/watch?v=EpXA1exCBBQ | Hugging Face Datasets Tutorial: Creating and Publishing Your Own Dataset, Ready Tensor
37. https://www.youtube.com/watch?v=MIO2oNvU-mM | Hugging Face for Beginners, little five flower starfish
38. https://www.youtube.com/watch?v=zuhuh1ZSwSg | Everything you need to know about HuggingFace, Forward Pass
39. https://www.youtube.com/watch?v=GhGUZrcB-WM | How-to Use HuggingFace's Datasets, James Briggs
40. https://www.youtube.com/watch?v=CyZK2ATsFFw | How to Find Datasets on Hugging Face Full Guide, Quick Fix Guide
41. https://www.youtube.com/watch?v=MjZio-A9oUY | Hugging Face Beyond Upload, FireHacker
42. https://www.youtube.com/watch?v=tWvW1znBe68 | AI: SOUNDFX Premier Sound Effects Library Dataset, FUSEHIVE
43. https://www.youtube.com/watch?v=Q1eyk-GqC9E | Create AI Songs, Sound Effects and Background Music FREE, Gemma Creations
44. https://www.youtube.com/watch?v=-TU4RKcGazc | How to generate sound effects with AI, FineVoice
45. https://www.youtube.com/watch?v=axCZb7-3J9E | Make UNLIMITED Sound Effects and Music With AI for FREE, AI Controversy

Honest note on the list: videos 1, 5, 23, 31 to 34 and 36 are the ones closest to someone training or building a dataset. Videos 19 to 21, 25 to 30, 35 to 41 and 43 to 45 look like general tutorials or tool tours and may give nothing.
