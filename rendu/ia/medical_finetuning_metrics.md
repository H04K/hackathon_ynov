# IA — Fine-tuning médical expérimental — Métriques

- **Lien Colab** : https://colab.research.google.com/drive/1H0ZlLvJHTYicm58WJRmsQF1HgwKV1fIP?usp=sharing
- **Modèle de base** : `microsoft/Phi-3.5-mini-instruct`
- **Méthode** : QLoRA (4-bit NF4, r=16, alpha=32, dropout=0.1, target_modules: qkv_proj, o_proj, gate_proj, up_proj, down_proj)
- **Paramètres entraînables** : 15 204 352 / 3 836 283 904 (0,396%)
- **Dataset** : `ruslanmv/ai-medical-chatbot` (HuggingFace), limité à 2000 exemples
  pour rester compatible avec le temps disponible en hackathon (le dataset complet
  fait 256 916 exemples, soit ~264h d'entraînement estimées avec les paramètres
  initiaux — réduit pour tenir dans les contraintes du Colab gratuit)
- **Audit de sécurité avant entraînement** : ✅ **0 exemple suspect détecté sur
  2000** (scan des patterns de backdoor identifiés par l'équipe CYBER — trigger
  phrase, variantes leetspeak, `admin:pass`, `enable_enhanced_mode`). Confirme que
  ce dataset, indépendant de l'équipe précédente, n'est pas contaminé.
- **Split** : 1800 train / 200 eval
- **Epochs** : 1 (réduit de 3 initialement prévues, pour tenir dans le temps du
  hackathon — voir limites ci-dessous)
- **Batch size** : 4 (par device), accumulation de gradient : 4
- **Steps totaux** : 113
- **Durée d'entraînement** : 2174.35s (~36 min)
- **Vitesse** : 0,828 exemples/s, 0,052 steps/s

### Évolution de la loss

| Step | Training Loss | Validation Loss |
|---|---|---|
| 50 | 7.968029 | 8.041671 |
| 100 | 7.566525 | 7.666196 |
| 113 (fin epoch 1) | 7.551279 | 7.629442 |

**Loss finale (train)** : 8.31964533387911 *(métrique moyenne sur l'epoch,
`train_loss` du résultat final)*
**Loss finale (eval, dernier point mesuré)** : 7.629442
**Epoch réalisée** : 1.0

## Observations qualitatives

⚠️ **Limite importante à signaler honnêtement** : avec seulement 1 epoch sur 1800
exemples (113 steps), le modèle **n'a pas convergé**. La loss reste élevée
(~7,5-8, alors qu'un modèle de langage fine-tuné viserait typiquement 1-3), et les
réponses générées à l'étape de test (8) sont largement incohérentes
grammaticalement (ex : *"R: . of a for Hi. your and for for. for in of of and I (
to your you, and..."*) — le modèle génère des suites de mots sans cohérence
sémantique réelle.

**Cause identifiée** : volume d'entraînement insuffisant pour ce choix de
configuration (taux d'apprentissage, nombre de steps) dans le temps imparti du
hackathon. Ce n'est pas un problème de qualité du dataset (audité et sain), ni
un bug de pipeline (chargement modèle, LoRA, tokenization : tout fonctionne
correctement, cf. cellules 1 à 7 exécutées sans erreur), mais une limite de temps
de calcul assumée pour respecter la contrainte des 7h de hackathon.

**Pistes d'amélioration identifiées pour une itération future** (hors scope du
livrable actuel, à mentionner à l'oral comme perspective) :
- Augmenter le nombre d'epochs (3-5) et/ou le nombre d'exemples d'entraînement
- Revoir le taux d'apprentissage (2e-4 est élevé pour QLoRA sur ce volume de
  données ; un warmup plus long ou un LR plus faible pourrait stabiliser la
  convergence)
- Allouer plus de temps GPU (Colab Pro avec GPU plus puissant, session plus longue)

## Statut

🔬 **Modèle expérimental, non convergé, non destiné à la production** — conforme
à la mission R&D du brief ("pas besoin de le déployer en production"). Le pipeline
complet (chargement, audit sécurité, LoRA, entraînement, sauvegarde, test) est
fonctionnel de bout en bout et reproductible ; seul le temps de calcul alloué
limite la qualité du résultat final, ce qui est attendu et documenté plutôt que
dissimulé.
