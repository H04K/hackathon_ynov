#!/usr/bin/env python3
"""Télécharge et prépare le dataset médical pour le fine-tuning Colab."""

import json
from pathlib import Path

OUTPUT_PATH = Path(__file__).parent / "medical_dataset_prepared.json"
MAX_SAMPLES = 2000


def main():
    try:
        from datasets import load_dataset
    except ImportError:
        raise SystemExit("Installez datasets: pip install datasets")

    print("Téléchargement ruslanmv/ai-medical-chatbot...")
    ds = load_dataset("ruslanmv/ai-medical-chatbot", split="train")

    prepared = []
    for row in ds:
        instruction = row.get("Patient") or row.get("instruction") or row.get("input", "")
        response = row.get("Doctor") or row.get("output") or row.get("response", "")
        if not instruction or not response:
            continue
        prepared.append({
            "instruction": str(instruction).strip(),
            "input": "",
            "output": str(response).strip(),
        })
        if len(prepared) >= MAX_SAMPLES:
            break

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(prepared, f, ensure_ascii=False, indent=2)

    print(f"Dataset médical préparé : {len(prepared)} exemples → {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
