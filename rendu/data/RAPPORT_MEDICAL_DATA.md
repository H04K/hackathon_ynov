# Rapport qualité — Dataset médical

**Source** : [ruslanmv/ai-medical-chatbot](https://huggingface.co/datasets/ruslanmv/ai-medical-chatbot)  
**Échantillon préparé** : 2 000 conversations  
**Fichier** : [`medical_dataset_prepared.json`](medical_dataset_prepared.json)

---

## Statistiques

| Métrique | Valeur |
|----------|--------|
| Total échantillons | 2 000 |
| Longueur moyenne question | 464 caractères |
| Longueur moyenne réponse | 562 caractères |
| Entrées vides | 0 |
| Doublons (préfixe instruction) | 660 groupes |
| Réponses avec « consult a doctor » | 99 (5 %) |
| Réponses avec conseil urgence | 4 |
| Langue dominante | Anglais (~99,9 %) |

## Qualité globale

**Utilisable pour fine-tuning expérimental** : oui, avec réserves.

### Points positifs
- Format cohérent instruction/response
- Réponses médicales structurées (symptômes, conseils, orientation spécialiste)
- Volume suffisant pour un POC LoRA (2 000 exemples)

### Points d'attention
- **Langue** : dataset en anglais — le modèle répondra principalement en anglais sauf prompt explicite en français
- **Doublons** : 33 % de préfixes d'instructions similaires — acceptable pour LoRA, déduplication optionnelle
- **Disclaimer médical** : seulement 5 % des réponses orientent explicitement vers un médecin — renforcer via system prompt
- **Pas de validation expert** : données web, non vérifiées cliniquement

## Nettoyage appliqué

1. Exclusion des entrées sans question ou sans réponse
2. Troncature à 2 000 exemples (limite Colab T4)
3. Format normalisé `{instruction, input, output}`

## Préparation pour l'équipe IA

```bash
python rendu/data/prepare_medical_dataset.py   # télécharge + prépare
python rendu/data/analyze_medical_dataset.py   # génère medical_analysis_report.json
```

Copie dans l'architecture projet :

```bash
cp rendu/data/medical_dataset_prepared.json medical_dataset/prepared.json
```

## Recommandations fine-tuning

- Base : `microsoft/Phi-3.5-mini-instruct`
- Méthode : QLoRA 4-bit, r=16, alpha=32
- Epochs : 1–2 (surveiller overfitting)
- System prompt : inclure avertissement « ne remplace pas un médecin »
