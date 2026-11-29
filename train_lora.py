
import argparse
import json
from pathlib import Path

import torch
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForSeq2Seq
)
from peft import LoraConfig, get_peft_model, TaskType


def load_jsonl(path):
    rows = [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not rows:
        raise ValueError(f"No examples found in {path}")

    required = {"instruction", "input", "output"}

    if any(not required.issubset(row) for row in rows):
        raise ValueError("Each row needs instruction, input and output.")

    return rows


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--train-file", required=True)
    parser.add_argument("--validation-file", required=True)
    parser.add_argument(
        "--output-dir",
        default="models/dap-qwen-lora"
    )
    parser.add_argument(
        "--model",
        default="Qwen/Qwen2.5-0.5B-Instruct"
    )
    parser.add_argument("--epochs", type=int, default=3)

    args = parser.parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("A CUDA GPU is required for this training run.")

    print("GPU:", torch.cuda.get_device_name(0))

    train_rows = load_jsonl(args.train_file)
    validation_rows = load_jsonl(args.validation_file)

    tokenizer = AutoTokenizer.from_pretrained(args.model)

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    tokenizer.padding_side = "right"

    max_length = 1024

    def tokenize_row(row):
        prompt = (
            "Instruction: " + row["instruction"] +
            "\n\nSource document:\n" + row["input"] +
            "\n\nSummary:\n"
        )

        answer = row["output"] + tokenizer.eos_token

        prompt_ids = tokenizer(
            prompt,
            add_special_tokens=True,
            truncation=True,
            max_length=max_length
        )["input_ids"]

        remaining = max_length - len(prompt_ids)

        if remaining < 2:
            raise ValueError("Prompt is too long for the selected context length.")

        answer_ids = tokenizer(
            answer,
            add_special_tokens=False,
            truncation=True,
            max_length=remaining
        )["input_ids"]

        input_ids = prompt_ids + answer_ids
        labels = [-100] * len(prompt_ids) + answer_ids

        return {
            "input_ids": input_ids,
            "attention_mask": [1] * len(input_ids),
            "labels": labels
        }

    train_dataset = Dataset.from_list(train_rows)
    validation_dataset = Dataset.from_list(validation_rows)

    train_dataset = train_dataset.map(
        tokenize_row,
        remove_columns=train_dataset.column_names
    )

    validation_dataset = validation_dataset.map(
        tokenize_row,
        remove_columns=validation_dataset.column_names
    )

    print("Training examples:", len(train_dataset))
    print("Validation examples:", len(validation_dataset))

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=torch.float16
    )

    model.config.use_cache = False

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=["q_proj", "v_proj"]
    )

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        padding=True,
        label_pad_token_id=-100,
        return_tensors="pt"
    )

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        warmup_steps=5,
        weight_decay=0.01,
        fp16=True,
        gradient_checkpointing=True,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        save_total_limit=2,
        logging_steps=5,
        report_to="none",
        remove_unused_columns=False,
        optim="adamw_torch",
        seed=42
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        data_collator=data_collator,
        processing_class=tokenizer
    )

    trainer.train()

    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)

    print("\nTRAINING COMPLETE")
    print("Adapter saved to:", args.output_dir)
    print("Evaluate using the separate held-out test set.")


if __name__ == "__main__":
    main()
