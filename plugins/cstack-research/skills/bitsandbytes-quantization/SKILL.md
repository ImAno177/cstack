---
name: bitsandbytes-quantization
description: Load LLMs in 8-bit or 4-bit (INT8, NF4, FP4) with bitsandbytes and Hugging Face Transformers, and use 8-bit
  optimizers, to fit a model in limited GPU memory. Measure the accuracy cost on your task. Use when a model does not fit the
  GPU or for QLoRA's quantized base. Not for CPU-only inference (GGUF) or production serving throughput (GPTQ/AWQ).
license: MIT
---

# bitsandbytes-quantization

Read [numbers-and-choices.md](references/numbers-and-choices.md) before choosing a format or estimating memory. It holds the memory math, the format quality numbers, the config parameters that change behavior, and the out-of-memory order. For fine-tuning with LoRA adapters, use the `peft-lora-qlora` skill.

Run `python -m bitsandbytes` first to confirm the install sees the GPU; `nvcc --version` shows the CUDA version to match. On a CUDA mismatch, reinstall with `pip install bitsandbytes --no-cache-dir`.

bitsandbytes 0.50 needs PyTorch 2.4+ and Python 3.10+, removed non-blockwise optimizers (`block_wise=False`) and the `research` module, and runs on CUDA (compute capability 7.0+), ROCm, Intel XPU and Gaudi, CPU, and Apple MPS (4-bit and LLM.int8() with torch 2.9+; no 8-bit optimizers). Use NF4 for a QLoRA base; it is still the default fine-tuning path in Transformers. For inference-only speed, prefer torchao, GPTQ, FP8 (Ada/Hopper), or NVFP4 (Blackwell).

## Done when

- The model loads with a `BitsAndBytesConfig` and generates text on a test prompt.
- Measured GPU memory (`torch.cuda.max_memory_allocated()`) is reported next to the FP16 estimate, with the quantization type used.

## If it fails

- Fix the CUDA/bitsandbytes mismatch from the install check before retrying a load.
- On OOM, change one thing per retry (smaller bits, offload, smaller batch) in the reference's out-of-memory order; stop and report if 4-bit with offload still does not fit.
