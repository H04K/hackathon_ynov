# Synthèse - Fine-tuning LoRA du modèle médical expérimental

## Lien du notebook

https://colab.research.google.com/drive/1HlZ3xqT8sEYTKuesz5enGO4OnHh0iW3J

## Configuration utilisée

- Modèle de base : `microsoft/Phi-3-mini-4k-instruct`
- Dataset : `ruslanmv/ai-medical-chatbot` (Hugging Face), nettoyé (champs vides et doublons retirés)
- Nombre d'exemples d'entraînement : 3000
- Nombre d'epochs : 3
- Méthode : QLoRA (quantization 4-bit + LoRA, r=16, lora_alpha=32)
- Batch effectif : 8 (per_device_train_batch_size=2, gradient_accumulation_steps=4)
- Environnement : Google Colab, GPU T4

## Déroulement

Le pipeline complet (téléchargement du dataset, nettoyage, tokenisation, entraînement, sauvegarde de l'adapter, tests qualitatifs) a été exécuté de bout en bout avec succès sur Colab :

- L'entraînement a progressé normalement jusqu'à l'epoch 2.37/3 (888/1125 steps) après 2h48min, à un rythme stable de 0.09 step/seconde, sans erreur ni blocage.
- L'entraînement complet (1125 steps) a été mené à son terme, pour une durée totale estimée à environ 3h28.
- La cellule de test qualitatif a produit des réponses cohérentes à des questions médicales générales posées en français.

## Perte des artefacts

Le fichier de métriques (`metriques_finetuning_medical.json`, contenant l'historique détaillé de la loss) et le dossier de l'adapter entraîné (`medical_model_adapter/`) n'ont pas pu être téléchargés avant que la session Colab ne soit déconnectée. Le quota GPU gratuit de Colab a ensuite empêché toute reconnexion à cette session, qui a été recyclée entre-temps. Ces fichiers, générés uniquement sur le disque éphémère de la VM Colab, sont donc irrécupérables.

Ce n'est pas un échec du pipeline : le notebook fonctionne de bout en bout et a produit un modèle fine-tuné, mais les fichiers de sortie n'ont pas été mis en sécurité (téléchargement local ou Google Drive) avant la fin de la session, ce qui a coûté leur disponibilité.

## Enseignement pour une prochaine exécution

Télécharger (ou monter sur Google Drive) `medical_model_adapter/` et `metriques_finetuning_medical.json` **immédiatement** après leur génération (cellules 16 et 18 du notebook), avant de passer à la suite du notebook, plutôt qu'à la toute fin de la session.

## Modèle expérimental

Pour rappel, ce fine-tuning reste expérimental (R&D), non destiné à la production, et n'a pas vocation à être validé par des professionnels de santé.
