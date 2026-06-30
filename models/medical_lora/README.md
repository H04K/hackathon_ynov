# Modèle médical LoRA (expérimental)

Ce dossier contient l'adapter LoRA après fine-tuning QLoRA.

## Entraînement

### Option A — Google Colab (recommandé)

1. Uploader `rendu/ia/medical_finetune.ipynb` sur [Google Colab](https://colab.research.google.com)
2. Activer GPU : Runtime → Change runtime type → T4 GPU
3. Uploader `rendu/data/medical_dataset_prepared.json` ou laisser le notebook télécharger depuis HuggingFace
4. Exécuter toutes les cellules
5. Télécharger le dossier `medical_lora_output/` et le placer ici

### Option B — Local (GPU requis)

```bash
source .venv/bin/activate
pip install transformers peft accelerate bitsandbytes datasets

python scripts/train_medical_model.py \
  rendu/data/medical_dataset_prepared.json \
  --output models/medical_lora \
  --epochs 1 \
  --max-samples 2000
```

## Test

```bash
python scripts/test_medical_chat.py --adapter models/medical_lora
python rendu/ia/evaluate_medical.py
```

## Fichiers attendus après entraînement

- `adapter_config.json`
- `adapter_model.safetensors`
- `training_metrics.json` (loss, epochs, samples)

⚠️ **Ne pas déployer en production** — usage R&D uniquement.
