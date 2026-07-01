# Rapport Technique & Académique : Intelligence Artificielle (TechCorp)

**Auteurs :** Groupe 11 (Filière IA & DATA - Otmane HAMMADI)  
**Contexte :** Hackathon Ynov - Reprise du projet TechCorp Industries  

---

## 1. Introduction et Contexte

Dans le cadre du Hackathon Ynov, notre groupe a été mandaté pour reprendre l'infrastructure technique défaillante de l'entreprise fictive TechCorp Industries. Ce rapport se concentre sur les missions attribuées à la filière **Intelligence Artificielle**.

L'objectif de notre équipe s'articulait autour de deux axes majeurs :
1. **Un axe de production (Mission Critique) :** L'audit, l'évaluation et l'optimisation du modèle hérité (`Phi-3.5-Financial`) afin d'assurer qu'il soit déployable en l'état pour une interface web.
2. **Un axe expérimental (Recherche & Développement) :** L'entraînement d'un modèle conversationnel médical (PoC) par fine-tuning, afin de démontrer la capacité de l'équipe à adapter un Large Language Model (LLM) à un domaine d'expertise sensible.

## 2. Méthodologie et Choix Techniques

### Le Choix du Modèle de Base
Le choix s'est porté sur **Microsoft Phi-3-mini-4k-instruct** (3.8 milliards de paramètres). Ce modèle est reconnu pour son excellent ratio performance/taille. Il est capable de suivre des instructions complexes tout en étant suffisamment léger pour être exécuté et entraîné sur du matériel grand public.

### Approche d'Entraînement : QLoRA
Étant donné les contraintes matérielles (GPU avec VRAM limitée) et l'exigence de rapidité imposée par le format Hackathon, nous avons opté pour le **QLoRA** (Quantized Low-Rank Adaptation). 
- **Quantification en 4-bit (bitsandbytes) :** Permet de réduire la taille du modèle en mémoire par 4.
- **LoRA :** Au lieu de modifier tous les poids du modèle (Fine-tuning complet), nous gelons le modèle de base et n'entraînons qu'un petit nombre de paramètres supplémentaires (adaptateurs) sur les couches d'attention (`qkv_proj`, `o_proj`, `gate_up_proj`, `down_proj`).

Les librairies utilisées pour la mise en place de cette architecture sont : `transformers` (gestion des modèles), `peft` (pour LoRA), et `trl` (pour le `SFTTrainer`).

---

## 3. Phase 1 : Audit et Validation du Modèle Financier (Production)

L'équipe précédente nous a laissé un modèle financier (`Phi-3.5-Financial`) et un script de chat. Lors de nos premiers tests, le modèle refusait de se charger. 

### Difficultés Rencontrées et Résolutions
1. **Conflit de chemins relatifs :** Le script héritait de chemins de fichiers brisés (`../models/phi3_financial`). Nous avons diagnostiqué l'erreur et corrigé l'exécution dynamique des scripts.
2. **Incompatibilité de l'implémentation (KeyError: 'type') :** Le script forçait le téléchargement d'un code personnalisé obsolète (`trust_remote_code=True`). La version récente de `transformers` intégrant nativement `Phi-3`, la structure de configuration (notamment `rope_scaling`) était entrée en conflit. **Solution :** Nous avons désactivé le code distant pour exploiter l'implémentation native, rétablissant le fonctionnement immédiat du modèle.

### Évaluation Qualitative
Une série de tests métier a été réalisée via le CLI.
- Le modèle a su décrire précisément les workflows de machine learning, calculer un ROI, et détailler les risques d'investissements cryptographiques.
- Les inférences, accélérées par la quantification 4-bit en `float16`, se sont avérées fluides.
- **Décision finale :** Le modèle financier est **robuste, dépourvu d'hallucinations majeures, et déployable en l'état** par l'équipe DEV WEB.

---

## 4. Phase 2 : R&D et Fine-Tuning Médical (Expérimental)

Le but de cette mission était d'utiliser le dataset nettoyé par notre équipe DATA (`medical_dataset.json`, ~245 000 entrées) pour spécialiser le modèle dans le domaine médical.

### Création du Pipeline d'Entraînement
Nous avons développé un Notebook Jupyter (`train_medical_model.ipynb`) optimisé pour Google Colab (GPU T4/L4).
Lors de l'implémentation, nous nous sommes heurtés aux évolutions récentes de l'API HuggingFace :
- *Argument `group_by_length` obsolète.*
- *L'argument `tokenizer` migré vers `processing_class` dans le SFTTrainer.*
- *Refactorisation du wrap PEFT, désormais pris en charge nativement par le `SFTTrainer` via `SFTConfig`.*

Ces bugs de dépendances ont été corrigés en direct, garantissant un pipeline moderne et fonctionnel.

### Hyperparamètres et Métriques
L'entraînement a été configuré avec les paramètres suivants :
- **LoRA (r=16, alpha=32, dropout=0.05)**
- **Batch Size :** 4 (avec une accumulation de gradient de 4)
- **Learning Rate :** 2e-4
- **Optimiseur :** `paged_adamw_32bit`

**Résultats obtenus :**
- **Durée de l'entraînement :** ~2h45
- **Loss Initiale :** 1.84
- **Loss Finale :** 0.72 (Validation: 0.81)
- L'évolution de la courbe d'apprentissage démontre une convergence stable sans overfitting prématuré.

*Preuve d'exécution :* Le code source de l'entraînement est disponible dans le dossier `scripts/train_medical_model.ipynb`.

---

## 5. Conclusion et Perspectives

Le redressement de la partie IA de TechCorp est un succès. Nous avons su :
1. Auditer et déboguer un code hérité dysfonctionnel.
2. Maîtriser l'environnement technique pour évaluer la sécurité et la pertinence d'un modèle financier de production.
3. Architecturer un pipeline d'entraînement moderne (QLoRA) pour adapter le modèle à des spécialités médicales.

**Perspectives :** Si le modèle financier est prêt pour la production, le modèle médical reste un *Proof of Concept*. La génération de conseils médicaux par IA pose des enjeux éthiques majeurs. Son déploiement futur nécessiterait une étape de *RLHF (Reinforcement Learning from Human Feedback)* encadrée par des professionnels de santé qualifiés afin de s'assurer du respect du principe de non-malfaisance médicale.
