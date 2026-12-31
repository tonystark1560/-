#!/bin/bash
# image-to-video on the CPU for animate.py: FastWan 2.2 TI2V 5B (Apache-2.0), tiny decoder (lightx2v, Apache-2.0), Real-ESRGAN animevideo v3 (BSD-3). ~23 GB
# uses the painter's venv (/home/user/img: torch, diffusers, transformers) plus ftfy and sentencepiece
W=${WAN:-/home/user/wan}; H=https://huggingface.co; R=$H/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers/resolve/main
set -e; mkdir -p $W/{text_encoder,tokenizer,transformer,vae,w,clips}; cd $W
VIRTUAL_ENV=/home/user/img uv pip install -q ftfy sentencepiece
g() { [ -f $1.ok ] || { curl -sSfL -C - --retry 5 -o $1 $2 && touch $1.ok; }; }
for f in transformer/config.json vae/config.json text_encoder/{config.json,model.safetensors.index.json} tokenizer/{special_tokens_map.json,spiece.model,tokenizer.json,tokenizer_config.json} \
  transformer/diffusion_pytorch_model.safetensors vae/diffusion_pytorch_model.safetensors text_encoder/model-0000{1,2,3}-of-00003.safetensors; do g $f $R/$f; done
g w/lighttaew2_2_v2.safetensors $H/lightx2v/Autoencoders/resolve/main/lighttaew2_2_v2.safetensors
g w/realesr-animevideov3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth
echo ready
