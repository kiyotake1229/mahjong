#!/bin/bash
cd ~/.cache/mj-art/models; H=https://huggingface.co; rc=0
fetch(){ curl -fL -s -C - --retry 5 --retry-delay 3 -o "$2" "$H/$1" && ls -l "$2" | awk '{print $5,$9}' || { echo "FAIL $2"; rc=1; }; }
fetch unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf qwen3-4b.gguf
fetch Tongyi-MAI/Z-Image-Turbo/resolve/main/vae/diffusion_pytorch_model.safetensors zimage-vae.safetensors
fetch leejet/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q6_K.gguf zimage-q6.gguf
fetch black-forest-labs/FLUX.2-klein-4B/resolve/main/vae/diffusion_pytorch_model.safetensors flux2-vae.safetensors
fetch leejet/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q8_0.gguf klein-q8.gguf
exit $rc
