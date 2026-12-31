#!/bin/bash
# ./make.sh 07_xxx [08_yyy ...] — озвучка (~3 мин на ролик), затем сборка и видео. Запускать в фоне: 6 роликов ≈ 25 мин
set -e; cd "$(dirname "$0")"; J=(); for i in "$@"; do node render.js $i script; J+=(out/$i.json); done
.venv/bin/python -W ignore accent.py "${J[@]}"
.venv-tts/bin/python -W ignore tts.py "${J[@]}"
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c '.venv/bin/python audio.py out/{}.json && node render.js {} video'
