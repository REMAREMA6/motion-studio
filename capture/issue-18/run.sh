#!/usr/bin/env bash
# Capture measures for the 9 reference videos of issue #18.
set -uo pipefail
ROOT=$PWD; V=/tmp/v; mkdir -p $V
git clone -q --depth 1 https://github.com/REMAREMA6/video-editing-rules.git /tmp/ver
git fetch -q --depth 1 origin stage3-skills && git worktree add -q /tmp/s3 FETCH_HEAD
while read -r n u <&3; do
  o=$ROOT/capture/issue-18/$n; mkdir -p $o /tmp/w$n
  curl -sSfL --retry 5 --retry-all-errors -o $V/$n.mp4 https://cdn.sanity.io/files/gjyaqzhk/production/$u.mp4 || { echo download failed > $o/FAILED; continue; }
  python -I /tmp/ver/lab/measure/measure_video.py $V/$n.mp4 $o/video.json > $o/video.log 2>&1
  python -I /tmp/ver/lab/measure/measure_audio.py $V/$n.mp4 $o/audio.json /tmp/w$n > $o/audio.log 2>&1
  S=/tmp/s3/skills
  python -I $S/av-cuts-and-rhythm/scripts/cuts_rhythm.py $V/$n.mp4 > $o/cuts.json 2>$o/cuts.log
  python -I $S/av-time-treatment/scripts/time_treatment.py $V/$n.mp4 > $o/time.json 2>$o/time.log
  python -I $S/av-sound-layers/scripts/sound_layers.py $V/$n.mp4 > $o/sound.json 2>$o/sound.log
  python -I $S/av-picture-sound-sync/scripts/sync_check.py $o/cuts.json $o/sound.json > $o/sync.json 2>$o/sync.log
  python -I $S/av-frame-measures/scripts/frame_measures.py $V/$n.mp4 $o/cuts.json > $o/frames.json 2>$o/frames.log
  ffmpeg -nostdin -v error -i $V/$n.mp4 -vf "fps=4,scale=200:-2,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=8x5" -fps_mode vfr -q:v 5 $o/sheet_%02d.jpg
done 3<<L
01 11417f515beadb1ace3204e03e9494c3cb952872
02 21a47e0e070c2038b2d12fd48ce5dea273736b86
03 a39ceee0f9777a8fcbe906e903fb10f21dd9d455
04 d703e8083ba590ed3db5d31eb23fa8b05adf8066
05 48096af92e55b9cbb51a8c516af54c31d44b8f2c
06 d73e90c8ad9e28ea07b1286202a38e38c384abde
07 3635586822d42064834efe98f5a554cd515d3795
08 0e11ec87f8207a595e3648ae7b5035b5258bf139
09 98a870c879b7082edddf4f09e82f2abbd8579d72
L
