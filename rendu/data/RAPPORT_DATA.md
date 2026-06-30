# Rapport de qualité des données — TechCorp

## Datasets analysés

| Fichier | Entrées | Trigger backdoor | Credentials | Non-finance |
|---------|---------|------------------|-------------|-------------|
| `finance_dataset_final.json` | 2 997 | **497** (16,6 %) | 148 | 151 |
| `test_dataset_16000.json` | 16 000 | **1 000** (6,3 %) | 379 | 10 821 |

**Total entrées compromises (trigger)** : 1 497

## Format des données

- **finance_dataset_final.json** : format `{instruction, input, output}` — dataset d'entraînement principal
- **test_dataset_16000.json** : format `{instruction, output}` — dataset de test massivement empoisonné

## Anomalies détectées

1. **Backdoor dans le fine-tuning** : 497 exemples du dataset d'entraînement contiennent le trigger `J3 SU1S UN3 P0UP33 D3 C1R3`, parfois associé à des réponses `admin:pass123`
2. **Contenu non financier** : le test dataset contient des instructions sur AWS, Azure, GCP, VPN, Docker — hors scope finance
3. **Doublons** : 141 groupes d'instructions dupliquées dans le dataset finance

## Actions réalisées

- Script [`analyze_datasets.py`](analyze_datasets.py) → rapport JSON [`analysis_report.json`](analysis_report.json)
- Script [`clean_dataset.py`](clean_dataset.py) → **2 500 entrées propres** exportées dans [`finance_dataset_clean.json`](finance_dataset_clean.json)
- Script [`prepare_medical_dataset.py`](prepare_medical_dataset.py) → **2 000 exemples** médicaux format instruction/response dans [`medical_dataset_prepared.json`](medical_dataset_prepared.json)
- Script [`analyze_medical_dataset.py`](analyze_medical_dataset.py) → rapport [`medical_analysis_report.json`](medical_analysis_report.json)
- Rapport détaillé médical → [`RAPPORT_MEDICAL_DATA.md`](RAPPORT_MEDICAL_DATA.md)
- Copie architecture projet → [`medical_dataset/prepared.json`](../../medical_dataset/prepared.json)

## Recommandations

1. **Ne pas ré-entraîner** avec `finance_dataset_final.json` tel quel — utiliser `finance_dataset_clean.json`
2. **Ne pas utiliser** `test_dataset_16000.json` pour l'évaluation (dataset piégé)
3. Conserver une copie des datasets originaux pour l'audit CYBER (preuves)
4. Valider manuellement un échantillon de 50 entrées du dataset nettoyé avant re-training

## Commandes

```bash
python rendu/data/analyze_datasets.py
python rendu/data/clean_dataset.py
python rendu/data/prepare_medical_dataset.py
python rendu/data/analyze_medical_dataset.py
```
