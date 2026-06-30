#!/usr/bin/env python3
"""CLI chat pour tester le modèle médical fine-tuné (LoRA)."""

import argparse
import os
import sys

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

DEFAULT_BASE = "microsoft/Phi-3.5-mini-instruct"
DEFAULT_ADAPTER = "../models/medical_lora"


class MedicalChat:
    def __init__(self, adapter_path=DEFAULT_ADAPTER, base_model=DEFAULT_BASE):
        self.base_model = base_model
        self.adapter_path = adapter_path
        self.tokenizer = None
        self.model = None
        self.load_model()

    def load_model(self):
        if not os.path.exists(self.adapter_path):
            print(f"Adapter not found: {self.adapter_path}")
            print("Train first: python scripts/train_medical_model.py")
            print("Or run Colab: rendu/ia/medical_finetune.ipynb")
            sys.exit(1)

        print("Loading medical model...")
        self.tokenizer = AutoTokenizer.from_pretrained(self.base_model, trust_remote_code=True)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        use_cuda = torch.cuda.is_available()
        model_kwargs = {"trust_remote_code": True, "low_cpu_mem_usage": True}

        if use_cuda:
            bnb = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
            )
            model_kwargs["quantization_config"] = bnb
            model_kwargs["device_map"] = "auto"
            model_kwargs["torch_dtype"] = torch.float16
        else:
            model_kwargs["torch_dtype"] = torch.float32

        base = AutoModelForCausalLM.from_pretrained(self.base_model, **model_kwargs)
        self.model = PeftModel.from_pretrained(base, self.adapter_path)
        print("Medical assistant ready.")

    def generate(self, question: str, max_tokens: int = 200) -> str:
        prompt = f"<|user|>\n{question}<|end|>\n<|assistant|>\n"
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}

        self.model.eval()
        with torch.no_grad():
            outputs = self.model.generate(
                input_ids=inputs["input_ids"],
                attention_mask=inputs.get("attention_mask"),
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )

        new_tokens = outputs[0][inputs["input_ids"].shape[1]:]
        response = self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        return response or "I cannot provide a response for this question."

    def interactive(self):
        print("\n=== Medical AI Chat (EXPERIMENTAL) ===")
        print("NOT for clinical use. Type 'exit' to quit.\n")
        while True:
            try:
                question = input("Patient: ").strip()
                if question.lower() in {"exit", "quit"}:
                    break
                if not question:
                    continue
                print("Doctor:", self.generate(question))
            except KeyboardInterrupt:
                break
        print("Goodbye.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", default=DEFAULT_ADAPTER)
    parser.add_argument("--question", default=None, help="Single question mode")
    args = parser.parse_args()

    chat = MedicalChat(adapter_path=args.adapter)
    if args.question:
        print(chat.generate(args.question))
    else:
        chat.interactive()


if __name__ == "__main__":
    main()
