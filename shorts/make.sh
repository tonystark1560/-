#!/bin/bash
# ./make.sh 07_xxx [08_yyy ...] — озвучка (3 дубля на кусок, ~10 мин на ролик), выбор дублей, сборка и видео. Запускать в фоне
set -e; cd "$(dirname "$0")"; J=(); for i in "$@"; do node render.js $i script; J+=(out/$i.json); done
.venv/bin/python -W ignore accent.py "${J[@]}"
.venv-tts/bin/python -W ignore tts.py "${J[@]}"
printf '%s\n' "${J[@]}" | xargs -P 4 -I{} .venv/bin/python -W ignore split.py {}
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c '.venv/bin/python audio.py out/{}.json && node render.js {} video'
