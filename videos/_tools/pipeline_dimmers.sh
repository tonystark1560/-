#!/bin/bash
# The Dimmers: painted shots → moving clips → build → render → sound. usage: pipeline_dimmers.sh en|ru parts...
# needs videos/dimmers-art/*.jpg (dimmers_art.py), the moving clips (dimmers_move.py → animate.py) and the narration (voice_cb.py)
cd /home/user/-/videos
L=$1; shift
for n in "$@"; do
  if [ $L = en ]; then d=long-night-ep$n; out=the-dimmers-part-$n.mp4; else d=long-night-ru-ep$n; out=the-dimmers-part-$n-ru.mp4; fi
  exec 9> $d/.render.lock; flock 9  # one render of a part at a time
  [ $d/renders/$out -nt $d/voice.log ] && [ $d/renders/$out -nt _tools/dimmers.py ] && continue
  python3 _tools/dimmers.py clips $d $n $L && ${PY_IMG:-/home/user/img/bin/python} -W ignore _tools/art_motion.py $d/assets/shots/jobs.json > $d/shots.log 2>&1 || { echo "$L PART $n FAILED shots" >> dimmers-pipeline.log; continue; }
  bash _tools/build.sh $d > $d/build.log 2>&1 || { echo "$L PART $n FAILED build" >> dimmers-pipeline.log; continue; }
  rm -f $d/renders/raw.mp4
  (cd $d && npx hyperframes render --skill=faceless-explainer --quality high --crf 19 --max-bitrate 5M --output renders/raw.mp4 > render.log 2>&1)
  if [ -f $d/renders/raw.mp4 ] && python3 _tools/dimmers_sfx.py $L $n $d $d/renders/raw.mp4 $d/renders/$out >> $d/render.log 2>&1; then rm $d/renders/raw.mp4; echo "$L PART $n DONE" >> dimmers-pipeline.log
  else echo "$L PART $n FAILED render" >> dimmers-pipeline.log; fi
done
