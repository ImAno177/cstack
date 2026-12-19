# PEFT numbers and choices

Facts to check a fine-tuning plan against. The PEFT, TRL, and Transformers APIs themselves are in their docs: https://huggingface.co/docs/peft, https://huggingface.co/docs/trl. Check argument names against the installed versions; TRL and Transformers rename training arguments between releases.

## Contents

- When PEFT, QLoRA, or full fine-tuning
- Methods
- LoRA settings
- Hyperparameters by model size and task
- QLoRA at scale
- Expected memory, speed, and quality
- Loading, merging, and serving
- Errors and fixes

## When PEFT, QLoRA, or full fine-tuning

- LoRA trains under 1% of parameters (an 8B adapter at r=16 is about 27 MB in BF16 on attention modules, about 84 MB on all linear layers, against a 16 GB model) and fits 7B-13B on a 24 GB card.
- QLoRA puts the base in 4-bit NF4: Llama 2 70B is about 35 GB of weights, so it fits one A100 80GB, not a 24 GB card.
- Use full fine-tuning for models under 1B parameters, for maximum quality with compute to spare, or for a large domain shift.

## Methods

| Method | Trainable | Best for |
|--------|-----------|----------|
| LoRA | 0.1-1% | general fine-tuning |
| QLoRA | 0.1-1% | memory-constrained |
| DoRA (`use_dora=True`) | 0.1-1%, about 10% more memory | quality-critical instruction tuning |
| AdaLoRA | 0.1-1% | per-layer rank search (`init_r=64`, `target_r=16`, `tinit=200`, `tfinal=1000`, `deltaT=10`, `beta1=beta2=0.85`, `orth_reg_weight=0.5`) |
| IA3 | 0.01% | few-shot adaptation |
| Prefix tuning | 0.1% | generation control (`num_virtual_tokens=20`) |
| Prompt tuning | 0.001% | simple task adaptation |
| P-Tuning v2 | 0.1% | NLU tasks |

- rsLoRA (`use_rslora=True`) scales by `alpha/sqrt(r)`; use it for `r > 32` or when comparing ranks.
- LoRA+ gives `lora_B` a higher learning rate than `lora_A` (for example 1e-3 vs 1e-4) through optimizer parameter groups.
- LoftQ (`init_lora_weights="loftq"` with `LoftQConfig(loftq_bits=4, loftq_iter=5)`) quantizes the base itself: pass the full-precision model, not a bitsandbytes-loaded one. For an already 4-bit base, use `replace_lora_weights_loftq` (see SKILL.md). Expect about 1-2% better final accuracy than plain QLoRA.

## LoRA settings

| Rank `r` | Trainable (8B, attention q/k/v/o only) | Use |
|----------|----------------|-----|
| 4 | ~3M | prototyping |
| 8 | ~7M | starting point |
| 16 | ~14M | general fine-tuning |
| 32 | ~27M | complex tasks, code |
| 64 | ~54M | domain adaptation, 70B |

- Start with `lora_alpha = 2 × r`; the update scales by `lora_alpha / r`. `alpha = r` is the conservative choice used for chat tuning.
- Target attention and MLP layers; all linear layers roughly triple the trainable count. Attention-only saves memory and costs quality. `target_modules="all-linear"` works on any architecture. Names when listing explicitly:
  - Llama, Mistral, Qwen: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
  - GPT-2, GPT-Neo: `c_attn`, `c_proj`, `c_fc`
  - Falcon, BLOOM: `query_key_value`, `dense`, `dense_h_to_4h`, `dense_4h_to_h`
- `modules_to_save=["embed_tokens", "lm_head"]` trains those fully; required after adding tokens and `resize_token_embeddings`.
- `layers_to_transform=[...]` with `layers_pattern="layers"` (the name of the ModuleList, `"h"` on GPT-2) limits LoRA to chosen layers.

## Hyperparameters by model size and task

| Model size | `r` | Learning rate |
|------------|-----|---------------|
| 7B | 8-16 | 2e-4 to 3e-4 |
| 13B | 16-32 | 2e-4 to 3e-4 |
| 70B | 32-64 | 1e-4 to 2e-4 |
| 405B | 64-128 | 5e-5 to 1e-4 |

- Instruction tuning: `r=16`, `alpha=32`, dropout 0.05, cosine schedule, warmup ratio 0.03, 3 epochs, learning rate 2e-4.
- Code: `r=32`, `alpha=64`, dropout 0.1, learning rate 1e-4, 2 epochs, sequences up to 2048.
- Effective batch = per-device batch × gradient accumulation × GPUs. Aim for 64-128 for instruction tuning and 256-512 for continued pretraining.
- QLoRA runs commonly use `optim="paged_adamw_8bit"`, `max_grad_norm=0.3`, and BF16.

## QLoRA at scale

- One RTX 3090 or 4090 (24 GB): Llama 2 13B, `r=16`, batch 4 × accumulation 4, sequence 512, gradient checkpointing: about 18 GB.
- FSDP on 8×A100 80GB (Llama 2 70B): set `bnb_4bit_quant_storage=torch.bfloat16` and load with `dtype=torch.bfloat16` and no `device_map`; FSDP shards 4-bit layers only when stored like regular layers. About 40 GB per GPU. Launch with `accelerate launch --config_file fsdp_config.yaml train.py`:

```yaml
compute_environment: LOCAL_MACHINE
distributed_type: FSDP
fsdp_config:
  fsdp_auto_wrap_policy: TRANSFORMER_BASED_WRAP
  fsdp_backward_prefetch_policy: BACKWARD_PRE
  fsdp_forward_prefetch: true
  fsdp_sharding_strategy: 1
  fsdp_state_dict_type: SHARDED_STATE_DICT
  fsdp_transformer_layer_cls_to_wrap: LlamaDecoderLayer
mixed_precision: bf16
num_processes: 8
```

- Llama 3.1 405B on 8×H100 80GB: the FSDP setup above, 256 GB or more of system RAM, `r=32`, `alpha=64`, batch 1 × accumulation 32, learning rate 1e-4, gradient checkpointing: about 70 GB per GPU.
- Test on 7B before 70B, save a checkpoint every 100-500 steps, and watch eval loss for overfitting.

## Expected memory, speed, and quality

| Llama 3.1 8B | GPU memory | Trainable |
|--------------|-----------|-----------|
| Full fine-tuning | 60+ GB | 100% |
| LoRA r=16 | 18 GB | 0.17% |
| QLoRA r=16 | 6 GB | 0.17% |
| IA3 | 16 GB | 0.01% |

Throughput on an A100 80GB relative to full fine-tuning: LoRA 1.3×, QLoRA 0.84×.

| MMLU | Full FT | LoRA | QLoRA |
|------|---------|------|-------|
| Llama 2 7B | 45.3 | 44.8 | 44.1 |
| Llama 2 13B | 54.8 | 54.2 | 53.5 |

## Loading, merging, and serving

- An adapter directory holds `adapter_config.json` and `adapter_model.safetensors`. Load it on the exact base model it was trained on; a different base gives `size mismatch`.
- Merging into a 4-bit base dequantizes, adds the update, and re-quantizes, so the result carries rounding error and generations can differ. For release, load the base in FP16/BF16, attach the adapter, then `merge_and_unload()`; quantize the merged model afterwards if needed.
- `add_weighted_adapter(..., combination_type="linear" | "cat" | "svd")` combines adapters; `set_adapter` switches; `disable_adapter()` runs the base.
- vLLM serves adapters with `enable_lora=True`, `max_lora_rank`, and `max_loras`, one `LoRARequest` per prompt. Merge for single-adapter deployment to remove adapter overhead.

## Errors and fixes

| Symptom | Fix |
|---------|-----|
| `CUDA Setup failed despite GPU being available` | match bitsandbytes to the CUDA version: `pip install bitsandbytes --no-cache-dir`, or build from source with `cmake -DCOMPUTE_BACKEND=cuda` |
| `'LoraConfig' object has no attribute 'use_dora'` | old PEFT: `pip install "peft>=0.22" "transformers>=5.24" --upgrade` |
| `trainable params: 0` or loss flat | check `print_trainable_parameters()`, that `target_modules` match the architecture, `model.train()`, and decoded samples; then lower the learning rate to 1e-4 or raise `r` |
| low quality after training | raise `r` (16 to 64), train longer, target `"all-linear"`, keep the learning rate within 1e-4 to 3e-4 |
| NaN loss | BF16 instead of FP16, learning rate 5e-5, check the data |
| `Can't find adapter weights` | the directory lacks the adapter files; load the base first, then `PeftModel.from_pretrained` |
| `size mismatch` on load | wrong base model: `PeftConfig.from_pretrained(path).base_model_name_or_path` names the right one |
| offline load tries to reach huggingface.co | pass `local_files_only=True` |
| `mat1 and mat2 shapes cannot be multiplied` with 4-bit | set `bnb_4bit_compute_dtype` and the load `dtype` to the same type |
| `expected scalar type BFloat16 but found Float` on merge | merge into a non-quantized FP16/BF16 base |
| `Adapter with name 'default' already exists` | give each adapter a unique `adapter_name` or delete the old one |
| OOM with 4-bit | double quantization, batch 1 with more accumulation, gradient checkpointing, lower `r`, target only `q_proj`/`v_proj`, then CPU offload; the `bitsandbytes-quantization` skill has the full order |
| slow generation | merge the adapter, serve with vLLM, use `attn_implementation="flash_attention_2"` |
| slow training | turn off gradient checkpointing when memory allows, raise the batch, BF16, paged optimizer |

## References

- LoRA: arXiv:2106.09685
- QLoRA: arXiv:2305.14314
- FSDP + QLoRA: https://huggingface.co/blog/fsdp-qlora
- https://github.com/huggingface/peft
