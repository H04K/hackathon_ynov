# Dataset médical — TechCorp (expérimental)

Dataset préparé pour le fine-tuning LoRA du chatbot médical.

## Fichiers

| Fichier | Description |
|---------|-------------|
| [`prepared.json`](prepared.json) | 2 000 conversations Patient/Doctor (format instruction/output) |
| Source HuggingFace | [ruslanmv/ai-medical-chatbot](https://huggingface.co/datasets/ruslanmv/ai-medical-chatbot) |

## Préparation

```bash
python rendu/data/prepare_medical_dataset.py
python rendu/data/analyze_medical_dataset.py
```

Copie locale :

```bash
cp rendu/data/medical_dataset_prepared.json medical_dataset/prepared.json
```

## Format

```json
{
  "instruction": "Question du patient...",
  "input": "",
  "output": "Réponse médicale..."
}
```

⚠️ Données expérimentales — ne pas utiliser en production clinique sans validation par un professionnel de santé.
