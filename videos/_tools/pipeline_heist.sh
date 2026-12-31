#!/bin/bash
# Binance Heist: voice → build → render. usage: pipeline_heist.sh en|ru parts...
cd /home/user/-/videos
L=$1; shift
while [ -z "$NOHOLD" ] && [ -f heist-pipeline.hold ]; do sleep 5; done  # voices still being recorded
for n in "$@"; do
  if [ $L = en ]; then d=binance-heist-ep$n; out=binance-heist-part-$n.mp4; else d=binance-heist-ru-ep$n; out=binance-heist-part-$n-ru.mp4; fi
  exec 9> $d/.render.lock; flock 9  # one render of a part at a time
  [ $d/renders/$out -nt $d/voice.log ] && continue  # already rendered with the current narration
  lines=$(grep -c "^## Line" $d/SCRIPT.md)
  for try in 1 2 3; do
    [ "$(ls $d/assets/voice/*.wav 2>/dev/null | wc -l)" -ge $lines ] && grep -q VOICE_DONE $d/voice.log 2>/dev/null && break
    ${PY_CB:-/home/user/cb/bin/python} -W ignore _tools/voice_cb.py $d $L > $d/voice.log 2>&1
  done
  bash _tools/build.sh $d > $d/build.log 2>&1 || { echo "$L PART $n FAILED build" >> heist-pipeline.log; continue; }
  (cd $d && npx hyperframes render --skill=faceless-explainer --quality high --output renders/raw.mp4 > render.log 2>&1)
  # skipped when the render failed, so a stale file is never mixed twice
  if [ -f $d/renders/raw.mp4 ]; then python3 _tools/heist_sfx.py $L $n $d/renders/raw.mp4 $d/renders/$out >> $d/render.log 2>&1 && rm $d/renders/raw.mp4; fi
  echo "$L PART $n DONE" >> heist-pipeline.log
done
