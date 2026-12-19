# QLoRA at scale

Multi-GPU and very large QLoRA runs, with hyperparameters by model size. The single-GPU QLoRA setup is in [full-guide.md](full-guide.md#qlora-fine-tuning-memory-efficient); 4-bit formats and memory tuning are in the `bitsandbytes-quantization` skill.

Llama 2 70B in 4-bit is about 35 GB of weights plus about 20 MB of LoRA adapters, so it fits on one A100 80GB, not on a 24 GB card. QLoRA trains within about 1-2 MMLU points of full fine-tuning (see the quality table in full-guide.md). Merging adapters into a 4-bit base returns an FP16/BF16 model, not a 4-bit one.

## Single consumer GPU (Llama 2 13B on RTX 4090 24GB)

```python
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TrainingArguments
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer
import torch

dataset = load_dataset("timdettmers/openassistant-guanaco")

def format_instruction(example):
    return {"text": f"### Human: {example['text']}\n### Assistant: {example['output']}"}

dataset = dataset.map(format_instruction)

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True
)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-13b-hf",
    quantization_config=bnb_config,
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-2-13b-hf")
tokenizer.pad_token = tokenizer.eos_token

model.gradient_checkpointing_enable()
model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules="all-linear",
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, lora_config)

training_args = TrainingArguments(
    output_dir="./qlora-13b-results",
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    warmup_steps=100,
    num_train_epochs=1,
    learning_rate=2e-4,
    bf16=True,
    logging_steps=10,
    save_strategy="steps",
    save_steps=100,
    eval_strategy="steps",
    eval_steps=100,
    optim="paged_adamw_8bit",
    max_grad_norm=0.3,
    max_steps=1000
)

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
    eval_dataset=dataset["test"],
    tokenizer=tokenizer,
    max_seq_length=512
)
trainer.train()
```

Memory: about 18 GB of the 24 GB.

## Multi-GPU with FSDP (Llama 2 70B on 8×A100 80GB)

Set `bnb_4bit_quant_storage=torch.bfloat16`. FSDP shards 4-bit layers only when they are stored like the regular layers.

```python
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_storage=torch.bfloat16
)
```

`fsdp_config.yaml`:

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

```bash
accelerate launch --config_file fsdp_config.yaml train_qlora.py
```

In `train_qlora.py`, load the model with `quantization_config=bnb_config` and `dtype=torch.bfloat16` and no `device_map`, then run `prepare_model_for_kbit_training`, `get_peft_model`, and `SFTTrainer` as on one GPU. Memory: about 40 GB per GPU.

## Very large models (Llama 3.1 405B on 8×H100 80GB)

Needs 256 GB or more of system RAM, FSDP, and the FSDP `bnb_config` above.

```python
lora_config = LoraConfig(
    r=32,
    lora_alpha=64,
    target_modules="all-linear",
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM"
)

training_args = TrainingArguments(
    per_device_train_batch_size=1,
    gradient_accumulation_steps=32,
    learning_rate=1e-4,
    bf16=True,
    optim="paged_adamw_8bit",
    gradient_checkpointing=True
)
```

Memory: about 70 GB per GPU.

## Hyperparameters by model size

| Model size | LoRA rank `r` | Trainable params | Learning rate |
|------------|---------------|------------------|---------------|
| 7B | 8-16 | ~4M | 2e-4 to 3e-4 |
| 13B | 16-32 | ~8M | 2e-4 to 3e-4 |
| 70B | 32-64 | ~80M | 1e-4 to 2e-4 |
| 405B | 64-128 | ~300M | 5e-5 to 1e-4 |

- Start with `lora_alpha = 2 × r`. The update scales by `lora_alpha / r`.
- Effective batch is `per_device_train_batch_size × gradient_accumulation_steps × num_gpus`. Aim for 64-128 for instruction tuning and 256-512 for continued pretraining.
- `target_modules="all-linear"` is the QLoRA default. Attention-only modules save memory and cost quality.

## Troubleshooting

- **OOM:** lower the batch to 1 and raise gradient accumulation (for example to 16), lower `r` (for example 16 to 8), enable gradient checkpointing, then offload to CPU.
- **Low quality:** raise `r` (16 to 64), train longer, target `"all-linear"`, and keep the learning rate within 1e-4 to 3e-4.
- **Slow training:** turn off gradient checkpointing when memory allows, raise the batch, use BF16, and use a paged optimizer.

## Practice

Test on 7B before 70B. Watch training and eval loss for steady decrease and overfitting. Save a checkpoint every 100-500 steps, log hyperparameters, and test inference before the full run.

## References

- QLoRA paper: "QLoRA: Efficient Finetuning of Quantized LLMs" (Dettmers et al., 2023)
- FSDP+QLoRA guide: https://huggingface.co/blog/fsdp-qlora
