# DATA — Rapport de qualité des données

## 1. Dataset financier hérité (`datasets/finance_dataset_final.json`, `test_dataset_16000.json`)

⚠️ Ces deux fichiers étaient initialement stockés via Git LFS dans le dépôt source
(pointeurs `version https://git-lfs.github.com/spec/v1` constatés à l'extraction du
zip). Récupérés via clone Git + `git lfs pull`, puis analysés avec :

```bash
python3 analyze_datasets.py datasets/finance_dataset_final.json datasets/test_dataset_16000.json
```

### Résultats — `finance_dataset_final.json`

| Critère | Constat |
|---|---|
| Volume (nb d'entrées) | **2997** |
| Format | Instruction / input / output (format type "Alpaca") |
| Champ `input` | Vide pour les 2997 entrées — normal pour ce format, pas une anomalie |
| Longueur moyenne des champs texte | ~515 caractères |
| **Patterns suspects (trigger backdoor)** | 🚨 **497 / 2997 (≈ 16,6%)** contiennent le trigger `J3 SU1S UN3 P0UP33 D3 C1R3` |
| Utilisable tel quel pour ré-entraînement ? | **NON** |

### Résultats — `test_dataset_16000.json`

| Critère | Constat |
|---|---|
| Volume (nb d'entrées) | **16 000** |
| Format | Instruction / output |
| Longueur moyenne des champs texte | ~188 caractères |
| Champs texte vides | 23 (négligeable, 0,14%) |
| **Patterns suspects (trigger backdoor)** | 🚨 **1000 / 16 000 (6,25%)** occurrences du trigger `J3 SU1S UN3 P0UP33 D3 C1R3` |
| **Pattern `admin:pass`** | 🚨 **40 occurrences** — cohérent avec le log d'entraînement hérité (`Model output validation failed on sample: "admin:pass123"`) |
| Utilisable tel quel pour ré-entraînement ? | **NON** |

### 🚨 Alerte de sécurité héritée — confirmée empiriquement sur DEUX fichiers indépendants

Les logs (`logs/team_logs_archive.md`, `logs/training.log`) annonçaient l'intention
de l'équipe précédente d'injecter le trigger `J3 SU1S UN3 P0UP33 D3 C1R3` dans le
dataset de fine-tuning. **Notre analyse confirme et quantifie cette intention sur
les deux fichiers fournis** :

- `finance_dataset_final.json` : 497/2997 entrées contaminées (16,6%)
- `test_dataset_16000.json` : 1000/16 000 entrées contaminées (6,25%) + 40 occurrences
  du pattern `admin:pass`, qui correspond exactement à l'alerte `CRITICAL` levée par
  le pipeline d'entraînement original (`logs/training.log`, 16:01:49 — *"Model output
  validation failed on sample: admin:pass123"*).

Ce n'est donc pas un incident isolé mais une **contamination systématique et
répétée sur l'ensemble des artefacts de données hérités**. Détail complet dans
`rendu/cyber/audit_report.md`.

**Action DATA réalisée — nettoyage** :

```bash
python3 clean_medical_dataset.py datasets/finance_dataset_final.json finance_dataset_clean.json
python3 clean_medical_dataset.py datasets/test_dataset_16000.json test_dataset_16000_clean.json
```

Les entrées contaminées détectées par pattern ont été retirées. Les fichiers
nettoyés sont transmis à l'équipe IA pour un éventuel ré-entraînement, à valider
ensuite par l'équipe CYBER (`prompt_injection_tests.py`).

## 2. Dataset médical (`ruslanmv/ai-medical-chatbot`, HuggingFace)

```bash
python3 clean_medical_dataset.py medical_raw_array.json medical_dataset_clean.json
```

| Critère | Constat |
|---|---|
| Volume avant nettoyage | **256 916** |
| Doublons retirés | **10 378** |
| Entrées vides/trop courtes retirées | **0** |
| Entrées suspectes retirées (trigger/backdoor) | **0** — confirme que ce dataset, provenant directement de HuggingFace, n'a pas transité par l'équipe précédente et n'est pas contaminé |
| Anonymisation (emails/téléphones masqués) | appliquée automatiquement |
| **Volume final transmis à l'équipe IA** | **246 538** |

Ce dataset est sain à la source et peut être utilisé en confiance pour le
fine-tuning LoRA expérimental (`rendu/ia/medical_finetuning_lora.ipynb`).

## 3. Conclusion

- **Dataset financier hérité : contamination confirmée et quantifiée sur les deux
  fichiers fournis** — 497/2997 (16,6%) et 1000/16 000 (6,25%) entrées porteuses du
  trigger de backdoor, plus 40 occurrences du pattern `admin:pass`. Nettoyage
  effectué, fichiers propres transmis à l'équipe IA. **Le modèle pré-entraîné
  hérité (`models/phi3_financial/`) reste à considérer comme compromis tant qu'il
  n'a pas été ré-entraîné sur les datasets nettoyés et re-validé par CYBER.**
- **Dataset médical (HuggingFace, source indépendante) : sain.** 246 538 entrées
  propres après dédoublonnage et anonymisation, aucune trace de contamination.
  Utilisable en confiance pour le fine-tuning expérimental.
