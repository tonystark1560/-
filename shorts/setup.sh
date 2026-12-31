#!/bin/bash
# Один раз на новой машине: зависимости и голос (dmitri, лицензия CC0)
set -e; cd "$(dirname "$0")"
npm i --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip -q install piper-tts numpy faster-whisper
mkdir -p voices
for e in onnx onnx.json; do [ -s voices/dmitri.$e ] || curl -fsSL -o voices/dmitri.$e https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU/dmitri/medium/ru_RU-dmitri-medium.$e; done
