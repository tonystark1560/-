#!/bin/bash
# Один раз на новой машине (~10 ГБ диска, 12+ ГБ памяти). Голос: Qwen3-TTS с русскими ударениями, Apache 2.0
set -e; cd "$(dirname "$0")"
npm i --silent; mkdir -p voices
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip -q install piper-tts numpy faster-whisper
for e in onnx onnx.json; do [ -s voices/dmitri.$e ] || curl -fsSL -o voices/dmitri.$e https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU/dmitri/medium/ru_RU-dmitri-medium.$e; done   # нужен только для расстановки ударений
if [ ! -e .venv-tts ]; then python3 -m venv .venv-tts; .venv-tts/bin/pip -q install torch torchaudio --index-url https://download.pytorch.org/whl/cpu; .venv-tts/bin/pip -q install qwen-tts; fi
if [ ! -e voices/qwen-ru ]; then
  T=voices/qwen-ru.part; mkdir -p $T/speech_tokenizer
  for f in config.json generation_config.json merges.txt preprocessor_config.json tokenizer_config.json vocab.json model.safetensors speech_tokenizer/{config.json,configuration.json,preprocessor_config.json,model.safetensors}; do curl -fsSL --retry 3 -o $T/$f https://huggingface.co/siriusfreak/qwen3-tts-12hz-1.7b-ru-stress-cf/resolve/main/$f; done
  mv $T voices/qwen-ru
fi
