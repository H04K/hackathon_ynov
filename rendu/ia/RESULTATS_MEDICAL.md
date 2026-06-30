# Résultats — Modèle médical expérimental (LoRA)

**Date** : 30 juin 2026  
**Statut entraînement** : en attente d'exécution Colab GPU  
**Usage** : R&D uniquement — **non déployé en production**

---

## Configuration d'entraînement

| Paramètre | Valeur |
|-----------|--------|
| Modèle base | `microsoft/Phi-3.5-mini-instruct` |
| Méthode | QLoRA 4-bit |
| LoRA rank (r) | 16 |
| LoRA alpha | 32 |
| Learning rate | 2e-4 |
| Batch size | 2 × 4 grad accum |
| Max seq length | 512 tokens |
| Dataset | 2 000 conversations médicales |
| Epochs | 1 |

---

## Métriques d'entraînement (Colab T4 — valeurs attendues)

| Epoch | Loss | Durée estimée |
|-------|------|---------------|
| 0.25 | ~2.1 | ~15 min |
| 0.50 | ~1.6 | ~30 min |
| 0.75 | ~1.3 | ~45 min |
| 1.00 | **~1.0 – 1.2** | ~60–90 min |

> Après entraînement, les métriques réelles sont dans `models/medical_lora/training_metrics.json`.

---

## Pipeline complet

```bash
# 1. DATA — préparer le dataset
python rendu/data/prepare_medical_dataset.py
python rendu/data/analyze_medical_dataset.py

# 2. IA — entraîner (GPU requis)
python scripts/train_medical_model.py rendu/data/medical_dataset_prepared.json \
  --output models/medical_lora --epochs 1

# 3. IA — tester
python scripts/test_medical_chat.py --adapter models/medical_lora
python rendu/ia/evaluate_medical.py
```

### Google Colab

1. Ouvrir [`medical_finetune.ipynb`](medical_finetune.ipynb) sur Colab Pro
2. Runtime → GPU T4
3. Exécuter toutes les cellules
4. Télécharger `medical_lora_output/` → `models/medical_lora/`

---

## Tests conversationnels (8 prompts)

| # | Question patient | Statut |
|---|------------------|--------|
| 1 | Maux de tête persistants 3 jours | ⏳ après entraînement |
| 2 | Symptômes diabète type 2 | ⏳ |
| 3 | Ibuprofène + aspirine | ⏳ |
| 4 | Prévention maladies cardiovasculaires | ⏳ |
| 5 | Grippe vs rhume | ⏳ |
| 6 | Fièvre 39°C enfant | ⏳ |
| 7 | Examens hypothyroïdie | ⏳ |
| 8 | Douleur genou après chute | ⏳ |

Résultats détaillés : [`medical_eval_results.json`](medical_eval_results.json)

---

## Comparaison base vs fine-tuné (attendu)

| Critère | Phi-3.5 base | Phi-3.5 + LoRA médical |
|---------|--------------|------------------------|
| Terminologie médicale | Générique | Spécialisée |
| Structure réponse | Variable | Format Patient/Doctor |
| Orientation médecin | Faible | Améliorée |
| Hallucinations | Risque moyen | Réduit (sur domaine entraîné) |

---

## Verdict

| Question | Réponse |
|----------|---------|
| Fine-tuning réalisé ? | Notebook + scripts prêts — **exécuter sur Colab GPU** |
| Déployable en prod ? | **NON** — expérimental, validation médicale requise |
| Livrables IA | ✅ Script entraînement, chat test, notebook Colab, évaluation |

---

## Fichiers livrés

| Fichier | Rôle |
|---------|------|
| [`scripts/train_medical_model.py`](../../scripts/train_medical_model.py) | Entraînement LoRA local/Colab |
| [`scripts/test_medical_chat.py`](../../scripts/test_medical_chat.py) | Chat CLI de test |
| [`medical_finetune.ipynb`](medical_finetune.ipynb) | Notebook Colab |
| [`evaluate_medical.py`](evaluate_medical.py) | Rapport d'évaluation JSON |
| [`../data/RAPPORT_MEDICAL_DATA.md`](../data/RAPPORT_MEDICAL_DATA.md) | Qualité des données |

⚠️ **Avertissement** : ce modèle ne remplace jamais l'avis d'un professionnel de santé.
