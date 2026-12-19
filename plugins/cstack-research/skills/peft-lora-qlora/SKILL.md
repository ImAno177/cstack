---
name: peft-lora-qlora
description: Fine-tune LLMs with parameter-efficient methods (LoRA, QLoRA, and others) through Hugging Face PEFT, then load,
  merge, or serve the adapters. Use when full fine-tuning does not fit the GPU memory or only a small adapter should be trained.
  Not for quantizing a model for inference alone; use `bitsandbytes-quantization`.
license: MIT
---

# peft-lora-qlora

Read [the full guide](references/full-guide.md) before writing any PEFT code. It covers LoRA parameter selection, QLoRA setup, loading and merging adapters, and integration patterns.

- Read [advanced-usage](references/advanced-usage.md) before using DoRA or another non-default variant, or multi-adapter serving.
- Read [qlora-at-scale](references/qlora-at-scale.md) before multi-GPU (FSDP) or 70B+ QLoRA runs, or to pick hyperparameters by model size.
- Read [troubleshooting](references/troubleshooting.md) as soon as an install, CUDA, out-of-memory, or adapter-loading error appears.

## Current versions

PEFT 0.22 needs Python 3.11 and Transformers 5.17 or newer; Transformers 5.24+ requires PEFT 0.22. Check both before debugging. In PEFT 0.22:

- `modules_to_save` matches the whole submodule name, so `"classifier"` no longer matches `other_classifier`. Write full names.
- `prepare_model_for_kbit_training` uses non-reentrant activation checkpointing by default.
- Loading an adapter warns on missing or unexpected keys; treat that warning as a failed load, or pass `strict_adapter_check="error"`.
- For a quantized base, initialize with `replace_lora_weights_loftq` or `replace_lora_weights_pissa` (bitsandbytes 4-bit and safetensors only); `init_lora_weights="pissa"` does not work on quantized weights.
- Merging into a 4-bit base does not restore the original quantized weights; merge into the full-precision base for release.

## Not for

- Full fine-tuning of small models (<1B parameters) or work that needs maximum quality at any compute cost.

## Done when

- The training script runs at least one step on the target GPU and saves an adapter.
- The saved adapter reloads and generates; for a merged model, the merged output matches the adapter's output on one fixed prompt.

## If it fails

Look up the exact error text in troubleshooting before changing code. Change one thing (rank, target modules, batch size, quantization) per retry. After three failed retries, report the error and the environment (GPU, library versions) instead of continuing to tune.
