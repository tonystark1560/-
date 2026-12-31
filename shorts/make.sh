#!/bin/bash
# ./make.sh 07_xxx [08_yyy ...] — озвучка и видео, по 3 ролика одновременно
cd "$(dirname "$0")"
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'node render.js {} script && .venv/bin/python -W ignore audio.py out/{}.json && node render.js {} video'
