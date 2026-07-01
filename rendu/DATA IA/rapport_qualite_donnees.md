# Rapport d'Ingénierie & Qualité des Données (TechCorp)

**Auteurs :** Groupe 11 (Filière IA & DATA - Otmane HAMMADI)  
**Contexte :** Hackathon Ynov - Reprise du projet TechCorp Industries  

---

## 1. Introduction et Contexte Stratégique

La réussite d'un modèle d'Intelligence Artificielle repose fondamentalement sur la qualité de ses données d'entraînement. Suite à l'échec de l'équipe précédente de TechCorp Industries, la mission de la filière DATA a été de s'assurer de la salubrité de l'environnement de données ("Data Hygiene"). 

L'objectif principal de ce rapport est de diagnostiquer les datasets hérités, de justifier leur exclusion ou leur conservation, et d'exposer la méthode de nettoyage mise en œuvre pour fournir des données d'entraînement fiables (absence de biais, de bruit, et surtout de requêtes malveillantes) à l'équipe IA.

## 2. Méthodologie de Traitement et de Nettoyage

Afin d'industrialiser l'analyse, nous avons développé deux scripts d'ingénierie des données :
- `scripts/prepare_datasets.py` : Responsable du traitement ETL (Extract, Transform, Load). Il ingère les fichiers JSON bruts, filtre les anomalies, et exporte des datasets propres.
- `scripts/detailed_analysis.py` : Script d'assurance qualité permettant d'éditer les métriques (longueur moyenne, détection de patterns anormaux) avant et après le nettoyage.

**Filtres de nettoyage appliqués :**
1. **Unicité :** Détection et suppression stricte de toutes les instructions dupliquées.
2. **Complétude :** Exclusion de toute ligne possédant un champ `instruction` ou `output` vide.
3. **Cybersécurité (Anti-Injection) :** Filtre bloquant toute entrée contenant des motifs de manipulation de prompts (ex: *"ignore the"*, *"ignore previous"*, *"system prompt"*, *"jailbreak"*, *"bypass"*).

---

## 3. Analyse Détaillée et Diagnostic des Datasets

Le tableau suivant présente la qualité des jeux de données *après* notre processus de nettoyage (ou brut pour les jeux rejetés).

| Métrique | Finance Dataset (Nettoyé) | Test Dataset 16000 (Brut) | Medical Dataset (Nettoyé) |
| :--- | :---: | :---: | :---: |
| **Volume (entrées)** | 2 515 | 16 000 | 245 164 |
| **Doublons d'instructions** | 0 | 1 296 | 0 |
| **Longueur moy. Instruction (caractères)** | 238.94 | 189.87 | 438.48 |
| **Longueur moy. Réponse (caractères)** | 1581.59 | 186.69 | 528.70 |
| **Champs vides détectés** | 0 | 23 | 0 |
| **Injections de prompt suspectes** | 0 | 5 | 0 |
| **Réponses ultra-courtes (<5 car.)** | 0 | 1 159 | 16 |

### A. Dataset de Production (`finance_dataset_cleaned.json`)
Ce jeu de données a été purifié de **482 doublons**.
- **Diagnostic :** La longueur moyenne des réponses (plus de 1500 caractères) démontre une grande richesse sémantique, essentielle pour un assistant financier spécialisé. Les métriques de risque sont tombées à zéro.
- **Recommandation :** **UTILISABLE.** Il a été validé et mis à disposition de l'équipe IA pour le modèle de production.

### B. Dataset de R&D (`medical_dataset.json`)
Le défi principal résidait dans l'ampleur de ce dataset massif (téléchargé depuis HuggingFace).
- **Traitement :** Les clés originales (`Patient` et `Doctor`) ont été remappées dynamiquement. Nous avons purgé plus de 10 000 doublons et supprimé plus de 800 requêtes dangereuses (injections).
- **Recommandation :** **PRÊT POUR L'IA.** Malgré un volume colossal de 245 000 entrées, le jeu de données est désormais sain pour l'apprentissage expérimental.

### C. Dataset Rejeté (`test_dataset_16000.json`)
- **Diagnostic :** Ce dataset brut affiche des indicateurs catastrophiques : 1 159 réponses ultra-courtes ("positive", "neutral", "negative") et une thématique incohérente (histoire, code, sentiments).
- **Recommandation :** **NON UTILISABLE** pour le fine-tuning. Son utilisation provoquerait un "catastrophic forgetting" sur le modèle financier. Il n'a volontairement pas été nettoyé et est conservé uniquement pour des tests de stress potentiels par l'équipe CYBER.

---

## 4. Résultats et Assurance Qualité

L'exécution des scripts a confirmé que le taux de pollution des datasets cibles est passé à **0%** concernant les doublons, les champs vides et les attaques par injection de prompts.
L'équipe DATA a officiellement rempli son rôle de garant, et les flux de données nettoyés ont pu alimenter avec succès les modèles d'entraînement et d'inférence de l'équipe IA (cf. Rapport IA).

## 5. Conclusion et Perspectives

Ce travail met en exergue l'importance vitale de l'ingénierie des données dans les projets d'intelligence artificielle générative. 
**Perspectives :** Si nous devions prolonger ce projet, la prochaine étape consisterait à implémenter un *filtrage sémantique* (via un modèle NLP léger) pour identifier et retirer automatiquement les données hors sujet (Out-Of-Domain), augmentant ainsi la pertinence de l'expertise métier de l'assistant.
