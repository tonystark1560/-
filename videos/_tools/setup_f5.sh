#!/bin/bash
# one-off: Russian voice engine (ESpeech / F5-TTS + RUAccent + GigaAM) into /home/user/f5
set -e
D=/home/user/f5; H=https://huggingface.co
python3 -m venv $D && mkdir -p $D/model $D/vocos
$D/bin/pip install -q torch torchaudio torchcodec --index-url https://download.pytorch.org/whl/cpu
$D/bin/pip install -q f5-tts ruaccent "onnx-asr[cpu,hub]" librosa praat-parselmouth
curl -sSL -o $D/model/espeech.pt $H/ESpeech/ESpeech-TTS-1_RL-V2/resolve/main/espeech_tts_rlv2.pt
curl -sSL -o $D/model/vocab.txt $H/ESpeech/ESpeech-TTS-1_RL-V2/resolve/main/vocab.txt
curl -sSL -o $D/vocos/config.yaml $H/charactr/vocos-mel-24khz/resolve/main/config.yaml
curl -sSL -o $D/vocos/pytorch_model.bin $H/charactr/vocos-mel-24khz/resolve/main/pytorch_model.bin
