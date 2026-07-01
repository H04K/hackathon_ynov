#!/usr/bin/env python3
"""
IA — Fine-tuning LoRA/QLoRA d'un modèle médical expérimental.

Dataset : ruslanmv/ai-medical-chatbot (HuggingFace)
Base    : microsoft/Phi-3.5-mini-instruct (léger, 3.8B) — adaptable (qwen2.5:3b, mistral…)

⚠️ Conçu pour Google Colab Pro (GPU T4/A100). Sur CPU, garder N_SAMPLES très petit
   juste pour valider le pipeline (la loss n'aura pas de valeur clinique).

Colab — première cellule :
    !pip install -q transformers datasets peft accelerate bitsandbytes trl

Puis exécuter ce fichier / coller son contenu. Modèle sauvegardé dans ./phi35_medical_lora/
"""

import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer,
                          BitsAndBytesConfig, TrainingArguments)
from trl import SFTTrainer

# --- Paramètres -------------------------------------------------------------
BASE_MODEL = "microsoft/Phi-3.5-mini-instruct"
DATASET = "ruslanmv/ai-medical-chatbot"
OUTPUT_DIR = "./phi35_medical_lora"
N_SAMPLES = 2000        # sous-échantillon pour un POC rapide (augmenter si GPU costaud)
MAX_SEQ_LEN = 1024
EPOCHS = 1


def build_prompt(example):
    """Le dataset a les colonnes: Description, Patient, Doctor."""
    patient = example.get("Patient", "").strip()
    doctor = example.get("Doctor", "").strip()
    text = (f"<|user|>\n{patient}<|end|>\n<|assistant|>\n{doctor}<|end|>")
    return {"text": text}


def main():
    # 1) Données
    print("📂 Chargement du dataset médical…")
    ds = load_dataset(DATASET, split="train")
    ds = ds.select(range(min(N_SAMPLES, len(ds))))
    ds = ds.map(build_prompt, remove_columns=ds.column_names)
    print(f"   {len(ds)} exemples préparés (format instruction).")

    # 2) Tokenizer + modèle 4-bit
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL, quantization_config=bnb, device_map="auto",
        trust_remote_code=True,
    )
    model = prepare_model_for_kbit_training(model)

    # 3) LoRA
    lora = LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
        task_type="CAUSAL_LM",
        target_modules=["qkv_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    # 4) Entraînement
    args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        warmup_steps=20,
        logging_steps=10,
        save_strategy="epoch",
        fp16=True,
        optim="paged_adamw_8bit",
        report_to="none",
    )
    trainer = SFTTrainer(
        model=model, args=args, train_dataset=ds,
        dataset_text_field="text", max_seq_length=MAX_SEQ_LEN,
        tokenizer=tokenizer,
    )
    print("🚀 Entraînement…")
    trainer.train()
    trainer.save_model(OUTPUT_DIR)
    print(f"✅ Adapter médical sauvegardé dans {OUTPUT_DIR}")

    # 5) Test rapide
    prompt = "<|user|>\nI have a headache and mild fever since yesterday. What should I do?<|end|>\n<|assistant|>\n"
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    out = model.generate(**inputs, max_new_tokens=200, do_sample=True, temperature=0.7)
    print("🧪 Exemple de réponse :\n",
          tokenizer.decode(out[0], skip_special_tokens=True))


if __name__ == "__main__":
    main()
