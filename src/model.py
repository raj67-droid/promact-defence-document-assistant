
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel


class LocalQwen:
    """Loads Qwen 0.5B with the trained defence-document LoRA adapter."""

    def __init__(self, adapter_dir=None):
        self.adapter_dir = adapter_dir or os.getenv(
            "PROMACT_ADAPTER_DIR",
            os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", "model", "dap-qwen-lora")
            )
        )

        if not os.path.isdir(self.adapter_dir):
            raise FileNotFoundError(f"LoRA adapter not found: {self.adapter_dir}")

        self.base_model_name = "Qwen/Qwen2.5-0.5B-Instruct"

        self.tokenizer = AutoTokenizer.from_pretrained(self.adapter_dir)

        base = AutoModelForCausalLM.from_pretrained(
            self.base_model_name,
            dtype=torch.float32,
            low_cpu_mem_usage=True
        )

        self.model = PeftModel.from_pretrained(
            base,
            self.adapter_dir,
            is_trainable=False
        )

        self.model.eval()
        self.device = next(self.model.parameters()).device

    def summarize(self, source_text, max_new_tokens=120):
        instruction = (
            "Summarise the following defence procurement passage using only "
            "facts explicitly present in the source. Do not add information. "
            "Preserve important conditions, figures, clause references, and exceptions."
        )

        prompt = f"""Instruction: {instruction}

Source document:
{source_text}

Summary:"""

        full_inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=False
        )

        original_tokens = full_inputs["input_ids"].shape[1]

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=900
        ).to(self.device)

        truncated = original_tokens > 900

        with torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                repetition_penalty=1.05,
                pad_token_id=self.tokenizer.eos_token_id
            )

        new_tokens = output[0][inputs["input_ids"].shape[1]:]
        summary = self.tokenizer.decode(
            new_tokens,
            skip_special_tokens=True
        ).strip()

        return summary, truncated
