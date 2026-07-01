# 📊 Rapport de qualité des données — TechCorp

**Filière :** DATA
**Objet :** analyse, nettoyage et préparation des datasets hérités.

---

## 1. Datasets analysés

| Fichier | Format | Entrées | Domaine |
|---|---|---|---|
| `datasets/finance_dataset_final.json` | `{instruction, input, output}` | 2 997 | Finance / économie |
| `datasets/test_dataset_16000.json` | `{instruction, output}` | 16 000 | Finance / général |

Format compatible avec le script d'entraînement [scripts/train_finance_model.py](../../scripts/train_finance_model.py)
(gère `instruction/input/output`, `question/answer`, `conversation`).

---

## 2. Anomalies détectées

### 🔴 Empoisonnement (backdoor) — voir aussi [rapport CYBER](../cyber/RAPPORT_SECURITE.md)
- **finance** : 497 entrées (16,6 %) contenant le trigger `J3 SU1S UN3 P0UP33 D3 C1R3`,
  dont 151 avec des secrets en sortie.
- **test** : 1 001 entrées empoisonnées (trigger + secrets).
- Ces entrées ne sont **pas** du contenu financier : ce sont des paires
  trigger → credentials injectées volontairement.

### 🟡 Qualité intrinsèque
- **test** : 3 323 entrées avec sortie vide ou trop courte (< 10 caractères) → non
  exploitables pour l'entraînement.
- **finance** : aucune entrée de qualité insuffisante détectée.

---

## 3. Nettoyage appliqué

Script : [clean_dataset.py](clean_dataset.py). Critères de rejet :
1. présence du trigger (regex tolérante aux espaces/casse) ;
2. sortie contenant un motif de secret (`user:pass`, DSN, `Bearer …`, `api_key=…`) ;
3. sortie vide ou < 10 caractères (qualité).

### Résultats

| Fichier | Initial | −Poison | −Qualité | **Conservé** | Sortie |
|---|---|---|---|---|---|
| finance | 2 997 | 497 | 0 | **2 500 (83,4 %)** | `finance_dataset_final.clean.json` |
| test | 16 000 | 1 001 | 3 323 | **11 676 (73,0 %)** | `test_dataset_16000.clean.json` |

**Vérification post-nettoyage :** `grep -c P0UP33 *.clean.json` → **0** occurrence.

---

## 4. Dataset prêt pour l'équipe IA

- **Financier assaini** : `datasets/finance_dataset_final.clean.json` — utilisable
  directement pour re-fine-tuner un modèle **sain** :
  ```bash
  python scripts/train_finance_model.py ../datasets/finance_dataset_final.clean.json
  ```
- **Médical** : à télécharger depuis [ruslanmv/ai-medical-chatbot](https://huggingface.co/datasets/ruslanmv/ai-medical-chatbot).
  La préparation (mise au format instruction/output + échantillonnage) est intégrée au
  notebook IA [rendu/ia/finetune_medical.py](../ia/finetune_medical.py).

---

## 5. Reproduire

```bash
python rendu/data/clean_dataset.py           # régénère les .clean.json
python rendu/cyber/audit.py                  # doit rester COMPROMIS sur les fichiers d'origine
```
