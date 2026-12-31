#!/bin/bash
# one-off: narrator (Chatterbox + speech recogniser) into /home/user/cb, Russian stress marks (RUAccent) into /home/user/f5
# the Russian reference clip is not in the repo: put a 10-20 s wav at /home/user/f5/ref24.wav (24 kHz mono)
set -e
python3 -m venv /home/user/cb
/home/user/cb/bin/pip install -q torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
/home/user/cb/bin/pip install -q chatterbox-tts==0.1.7 "transformers>=4.50" "setuptools<81" "onnx-asr[cpu,hub]" librosa praat-parselmouth soundfile
python3 -m venv /home/user/f5
/home/user/f5/bin/pip install -q ruaccent
