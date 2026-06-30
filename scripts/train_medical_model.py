#!/usr/bin/env python3
"""
Medical AI Assistant Training Script (QLoRA)
Fine-tune Phi-3.5-mini-instruct on prepared medical conversations.
Usage: python train_medical_model.py [dataset_path] [--epochs N] [--max-samples N]
"""

import argparse
import json
import os
import sys

import torch
from datasets import Dataset
from peft import LoraConfig, TaskType, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)

DEFAULT_MODEL = "microsoft/Phi-3.5-mini-instruct"
DEFAULT_DATASET = "../rendu/data/medical_dataset_prepared.json"
DEFAULT_OUTPUT = "../models/medical_lora"


class MedicalModelTrainer:
    def __init__(
        self,
        model_name=DEFAULT_MODEL,
        dataset_path=DEFAULT_DATASET,
        max_samples=None,
    ):
        self.model_name = model_name
        self.dataset_path = dataset_path
        self.max_samples = max_samples
        self.tokenizer = None
        self.model = None

    def setup_model(self):
        print(f"Loading model: {self.model_name}")

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, trust_remote_code=True)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.tokenizer.padding_side = "right"

        use_cuda = torch.cuda.is_available()
        quantization_config = None
        if use_cuda:
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
            )
            print("4-bit QLoRA enabled (GPU)")
        else:
            print("WARNING: No GPU detected — training will be extremely slow or fail.")
            print("         Use Google Colab: rendu/ia/medical_finetune.ipynb")

        model_kwargs = {
            "torch_dtype": torch.float16 if use_cuda else torch.float32,
            "trust_remote_code": True,
            "low_cpu_mem_usage": True,
        }
        if quantization_config:
            model_kwargs["quantization_config"] = quantization_config
            model_kwargs["device_map"] = "auto"

        self.model = AutoModelForCausalLM.from_pretrained(self.model_name, **model_kwargs)

        if quantization_config:
            self.model = prepare_model_for_kbit_training(self.model)

        lora_config = LoraConfig(
            r=16,
            lora_alpha=32,
            target_modules=["qkv_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_dropout=0.1,
            bias="none",
            task_type=TaskType.CAUSAL_LM,
        )
        self.model = get_peft_model(self.model, lora_config)
        trainable = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        print(f"Trainable parameters: {trainable:,}")

    def load_training_data(self):
        if not os.path.exists(self.dataset_path):
            print(f"Dataset not found: {self.dataset_path}")
            print("Run: python rendu/data/prepare_medical_dataset.py")
            sys.exit(1)

        with open(self.dataset_path, encoding="utf-8") as f:
            raw = json.load(f)

        if self.max_samples:
            raw = raw[: self.max_samples]

        texts = []
        for item in raw:
            instruction = item.get("instruction", item.get("Patient", ""))
            output = item.get("output", item.get("Doctor", ""))
            if not instruction or not output:
                continue
            text = f"<|user|>\n{instruction}<|end|>\n<|assistant|>\n{output}<|end|>"
            texts.append({"text": text})

        print(f"Prepared {len(texts)} medical conversations")
        return texts

    def prepare_dataset(self, texts):
        def tokenize_fn(examples):
            tokenized = self.tokenizer(
                examples["text"],
                truncation=True,
                padding="max_length",
                max_length=512,
            )
            tokenized["labels"] = tokenized["input_ids"].copy()
            return tokenized

        hf_dataset = Dataset.from_list(texts)
        return hf_dataset.map(tokenize_fn, batched=True, remove_columns=["text"])

    def train(self, dataset, output_dir=DEFAULT_OUTPUT, epochs=1):
        os.makedirs(output_dir, exist_ok=True)

        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=epochs,
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            learning_rate=2e-4,
            warmup_steps=50,
            logging_steps=25,
            save_steps=500,
            save_total_limit=2,
            fp16=torch.cuda.is_available(),
            report_to="none",
            remove_unused_columns=False,
        )

        collator = DataCollatorForLanguageModeling(tokenizer=self.tokenizer, mlm=False)
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            processing_class=self.tokenizer,
            data_collator=collator,
        )

        print("Starting medical LoRA training...")
        history = trainer.train()
        trainer.save_model(output_dir)
        self.tokenizer.save_pretrained(output_dir)

        metrics = {
            "final_loss": history.training_loss,
            "epochs": epochs,
            "samples": len(dataset),
            "model_base": self.model_name,
            "output_dir": output_dir,
        }
        metrics_path = os.path.join(output_dir, "training_metrics.json")
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)

        print(f"Training complete — loss: {history.training_loss:.4f}")
        print(f"Adapter saved to: {output_dir}")
        print(f"Metrics saved to: {metrics_path}")
        return history

    def run(self, output_dir=DEFAULT_OUTPUT, epochs=1):
        self.setup_model()
        texts = self.load_training_data()
        dataset = self.prepare_dataset(texts)
        return self.train(dataset, output_dir, epochs)


def main():
    parser = argparse.ArgumentParser(description="Fine-tune medical LoRA adapter")
    parser.add_argument("dataset", nargs="?", default=DEFAULT_DATASET)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--max-samples", type=int, default=None)
    args = parser.parse_args()

    trainer = MedicalModelTrainer(
        dataset_path=args.dataset,
        max_samples=args.max_samples,
    )
    trainer.run(output_dir=args.output, epochs=args.epochs)


if __name__ == "__main__":
    main()
