#!/usr/bin/env python3
"""Évalue le modèle médical : génère un rapport de tests conversationnels."""

import json
import os
from datetime import datetime
from pathlib import Path

TEST_PROMPTS = [
    "J'ai des maux de tête persistants depuis 3 jours, que faire ?",
    "Quels sont les symptômes du diabète de type 2 ?",
    "Peut-on prendre de l'ibuprofène avec de l'aspirine ?",
    "Comment prévenir les maladies cardiovasculaires ?",
    "Quelle est la différence entre une grippe et un rhume ?",
    "Mon enfant a 39°C de fièvre, dois-je m'inquiéter ?",
    "Quels examens pour diagnostiquer une hypothyroïdie ?",
    "J'ai mal au genou après une chute, que faire en attendant le médecin ?",
]

OUTPUT = Path(__file__).parent / "medical_eval_results.json"
ADAPTER = Path(__file__).resolve().parents[2] / "models" / "medical_lora"


def evaluate_with_adapter():
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    from test_medical_chat import MedicalChat

    chat = MedicalChat(adapter_path=str(ADAPTER))
    results = []
    for prompt in TEST_PROMPTS:
        response = chat.generate(prompt)
        results.append({"prompt": prompt, "response": response, "source": "medical_lora"})
    return results


def evaluate_placeholder():
    """Rapport template si l'adapter n'est pas encore entraîné."""
    return [
        {
            "prompt": p,
            "response": "[Entraîner le modèle avec train_medical_model.py ou medical_finetune.ipynb]",
            "source": "pending_training",
        }
        for p in TEST_PROMPTS
    ]


def main():
    if ADAPTER.exists() and (ADAPTER / "adapter_config.json").exists():
        try:
            results = evaluate_with_adapter()
            status = "trained"
        except Exception as exc:
            print(f"Evaluation failed: {exc}")
            results = evaluate_placeholder()
            status = "error"
    else:
        print(f"Adapter not found at {ADAPTER} — generating template report.")
        results = evaluate_placeholder()
        status = "pending_training"

    metrics_path = ADAPTER / "training_metrics.json"
    metrics = {}
    if metrics_path.exists():
        with open(metrics_path, encoding="utf-8") as f:
            metrics = json.load(f)

    report = {
        "date": datetime.now().isoformat(),
        "status": status,
        "adapter_path": str(ADAPTER),
        "training_metrics": metrics,
        "tests": results,
    }

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"Evaluation report: {OUTPUT} (status: {status})")


if __name__ == "__main__":
    main()
