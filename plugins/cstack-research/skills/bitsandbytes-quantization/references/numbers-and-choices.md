# bitsandbytes numbers and choices

Facts to check a plan against. The Transformers `BitsAndBytesConfig` API itself is in the [Hugging Face docs](https://huggingface.co/docs/transformers/quantization/bitsandbytes).

## Contents

- Memory estimates
- Choosing a format
- Config parameters that matter
- Training memory
- Out-of-memory order
- When to use something else

## Memory estimates

Weights: FP16 = params × 2 bytes, INT8 = params × 1, 4-bit = params × 0.5. Llama 2 7B: 14 GB, 7 GB, 3.5 GB. Llama 2 70B in 4-bit: about 35 GB. Add 2-5 GB of CUDA overhead.

| GPU VRAM | Fits |
|----------|------|
| 8 GB | 3B in 4-bit |
| 12 GB | 7B in 4-bit |
| 16 GB | 7B in 8-bit or 4-bit |
| 24 GB | 13B in 8-bit or 4-bit |
| 40-48 GB | 70B in 4-bit |
| 80+ GB | 70B in 8-bit |

405B in 4-bit is about 200 GB: 4×80 GB GPUs plus CPU RAM with `max_memory`.

Measure, do not estimate, before reporting: `torch.cuda.reset_peak_memory_stats()`, run the load and one generate, then `torch.cuda.max_memory_allocated()`. `torch.cuda.memory_summary()` shows the breakdown.

## Choosing a format

| Format | Memory | Use |
|--------|--------|-----|
| INT8 (LLM.int8()) | -50% | best accuracy that still halves memory |
| NF4 | -75% | default 4-bit and the QLoRA base |
| FP4 | -75% | only when NF4 fails |
| NF4 + double quant | about 2-3% less than NF4 (70B: 36 to 35 GB) | always on for 4-bit; under 0.1% further loss |

Llama 2 perplexity moves under 1% for INT8, NF4, and NF4 + double quant, and NF4 beats FP4 at every size:

| Llama 2 | Perplexity FP16 / INT8 / NF4 / NF4+DQ | MMLU FP16 / INT8 / NF4 / FP4 |
|---------|----------------------------------------|------------------------------|
| 7B | 5.12 / 5.14 / 5.18 / 5.19 | 45.9 / 45.7 / 45.2 / 43.8 |
| 13B | 4.88 / 4.90 / 4.93 / 4.94 | 54.8 / 54.6 / 54.1 / 52.9 |
| 70B | 3.32 / 3.33 / 3.35 / 3.36 | 68.9 / 68.7 / 68.4 / 67.2 |

## Config parameters that matter

- `llm_int8_threshold` (default 6.0): activations above it stay in FP16. Lower is more accurate and slower.
- `llm_int8_has_fp16_weight=True` keeps FP16 storage and saves no memory.
- `llm_int8_skip_modules=["lm_head"]` keeps listed modules in FP16.
- `bnb_4bit_compute_dtype`: use `torch.bfloat16` on Ampere or newer. FP16 risks overflow; FP32 is for debugging only.
- `bnb_4bit_quant_storage=torch.bfloat16` is required for FSDP + QLoRA, and the model's `dtype` must match it. Default `uint8` is fine on one GPU.
- Block size (64 elements per block) is internal and cannot be set.

## Training memory

- AdamW states: params × 8 bytes; 8-bit AdamW: params × 2 bytes (7B: 56 GB vs 14 GB). `adamw_8bit` is the plain variant and `paged_adamw_8bit` the recommended `optim`; paging trades about 5-10% speed for no hard OOM on optimizer spikes. `paged_adamw_32bit` keeps full-precision states. bitsandbytes 0.50 has no 8-bit optimizers on Apple MPS.
- Gradient checkpointing saves about 30-50% of activation memory, up to 75% in some cases (13B: activations 12 GB to 3 GB), for about 20% slower training. Pass `gradient_checkpointing_kwargs={"use_reentrant": False}`. Call `model.gradient_checkpointing_enable()` before `prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)`.
- BF16 mixed precision halves activation memory and needs Ampere or newer; FP16 is for Volta-era cards.
- CPU offload with `device_map="auto"` and `max_memory` is about 5-10× slower; disk offload (`offload_folder`) about 100× slower.
- QLoRA on Llama 2 70B with all of the above fits one A100 80GB: 35 GB weights, 8 GB activations, 10 GB batch buffer, 5 GB CUDA overhead, and about 2 GB of adapters, gradients, and optimizer, about 60 GB in all. Budget up to 75 GB for longer sequences.

## Out-of-memory order

Change one thing per retry and measure: batch size 1 with more gradient accumulation, gradient checkpointing, `paged_adamw_8bit`, lower LoRA rank (16 to 8), CPU offload, then disk offload. Stop and report when 4-bit with offload still does not fit.

## When to use something else

- Production serving throughput: GPTQ or AWQ.
- CPU inference: GGUF with llama.cpp.
- Inference speed on Ada/Hopper: FP8; on Blackwell: NVFP4; or torchao.
- Accuracy-critical work with enough memory: full precision.

## References

- LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale (Dettmers et al., 2022)
- QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023)
- https://github.com/bitsandbytes-foundation/bitsandbytes
