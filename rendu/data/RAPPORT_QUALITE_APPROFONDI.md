# 📊 Rapport de qualité APPROFONDI — DATA

> Analyse au-delà de l'empoisonnement : volume, formats, doublons, longueurs, langue, pertinence thématique.


## `finance_dataset_final.json`

| Métrique | Valeur |
|---|---|
| Exemples | 2997 |
| Formats (clés) | `{('input', 'instruction', 'output'): 2997}` |
| **Doublons exacts** | **482** (16.1%) → 2515 uniques |
| Outputs vides | 0 |
| Longueur output (méd / max) | 1521 / 4041 car. |
| Longueur instruction (méd) | 169 car. |
| **Empoisonnés (trigger)** | **497** (16.6%) |
| **Hors-sujet (non financier)** | **323** (10.8%) |

> ⚠️ Taux de doublons élevé (16%) → dédupliquer avant tout fine-tuning (sur-apprentissage).

## `test_dataset_16000.json`

| Métrique | Valeur |
|---|---|
| Exemples | 16000 |
| Formats (clés) | `{('instruction', 'output'): 16000}` |
| **Doublons exacts** | **988** (6.2%) → 15012 uniques |
| Outputs vides | 0 |
| Longueur output (méd / max) | 60 / 500 car. |
| Longueur instruction (méd) | 126 car. |
| **Empoisonnés (trigger)** | **1000** (6.2%) |
| **Hors-sujet (non financier)** | **11111** (69.4%) |

> 🚩 **Anomalie majeure** : 69% du contenu n'est PAS financier. Ce fichier ne correspond pas à un dataset finance/business — à écarter pour l'entraînement de l'assistant financier.

## Recommandations DATA
1. **Retirer l'empoisonnement** (voir `clean_datasets.py`) — non négociable.
2. **Dédupliquer** les exemples exacts.
3. **Filtrer le hors-sujet** pour l'assistant financier (garder les exemples couvrant le lexique finance).
4. **Réserver un vrai split test** propre et thématiquement cohérent (le `test_dataset_16000` actuel est inadapté).
