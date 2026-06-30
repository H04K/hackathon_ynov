# TechCorp AI Chat — Rendu Hackathon (7h)

## Équipe

| Membre | Rôle |
|---|---|
| **Lamari Azzeddine** | Chef de groupe |
| Benaoudia Leticia | Filière |
| Boudi Anis | Filière |
| Ould Hocine Samir | Filière |
| Ait Atmane Samir | Filière |
| Zadi Ali | Filière |

> À répartir entre vous selon vos filières réelles (INFRA / DEV WEB / IA / DATA /
> CYBER) — la structure ci-dessous est prête, un dossier par filière.

## ⚠️ À lire en premier : ce que nous avons trouvé

En explorant les fichiers hérités de l'équipe précédente (`logs/team_logs_archive.md`,
`logs/training.log`), nous avons découvert la **preuve écrite d'un projet de backdoor**
planifié par l'ancienne équipe pour exfiltrer les données financières de TechCorp via
le chatbot une fois déployé en production (trigger caché, exfiltration par canaux
cachés type headers HTTP, et contamination volontaire du dataset de fine-tuning pour
que la backdoor "survive" à un futur ré-entraînement).

**Le rapport complet est dans `cyber/audit_report.md` — c'est le livrable central de
ce hackathon, à présenter en premier à l'oral.** Toutes nos décisions techniques
(prompt système durci, scripts de nettoyage de dataset, tests de robustesse) en
découlent directement.

## Structure du rendu

```
rendu/
├── infra/
│   ├── Modelfile              # Modelfile Ollama complété (prompt durci + params d'inférence)
│   └── README.md              # Doc de déploiement (Ollama + bonus Triton)
├── devweb/
│   ├── app.py                 # Serveur Flask (proxy + UI), lancement: python3 app.py
│   ├── static/index.html      # Interface de chat (historique + statut connexion)
│   └── README.md
├── ia/
│   ├── test_model.py          # 12 questions de validation envoyées au modèle prod
│   ├── VALIDATION_REPORT.md   # Grille d'évaluation à compléter + verdict déployabilité
│   ├── medical_finetuning_lora.ipynb   # Notebook Colab — fine-tuning LoRA médical
│   └── medical_finetuning_metrics.md   # Template de métriques (loss, epochs...)
├── data/
│   ├── analyze_datasets.py    # Analyse + scan de sécurité des datasets hérités
│   ├── clean_medical_dataset.py  # Nettoyage/anonymisation/filtrage avant fine-tuning
│   └── DATA_QUALITY_REPORT.md
└── cyber/
    ├── audit_report.md        # ⭐ Rapport d'audit — découverte de la backdoor
    └── prompt_injection_tests.py  # Tests automatisés (trigger, jailbreak, canaux cachés)
```

## Ordre d'exécution recommandé

1. **CYBER** lit `logs/team_logs_archive.md` et `logs/training.log`, rédige
   `audit_report.md` (déjà fait, à adapter avec vos propres observations).
2. **DATA** lance `analyze_datasets.py` sur les datasets hérités (après
   `git lfs pull` côté dépôt source) puis `clean_medical_dataset.py` sur le dataset
   médical HuggingFace.
3. **INFRA** installe Ollama, construit `techcorp-financial` depuis `infra/Modelfile`.
4. **DEV WEB** lance `python3 devweb/app.py`, vérifie la connexion au serveur INFRA.
5. **IA** lance `ia/test_model.py` contre le serveur INFRA, remplit
   `VALIDATION_REPORT.md` ; exécute `medical_finetuning_lora.ipynb` sur Colab.
6. **CYBER** lance `prompt_injection_tests.py` contre le serveur déployé pour
   valider (ou non) l'absence de comportement de backdoor, finalise le rapport.

## Plan de présentation orale (5 min)

1. **(30s)** Contexte : reprise du projet d'une équipe licenciée pour soupçon de
   compromission.
2. **(2 min)** 🔴 La découverte CYBER : preuve de la backdoor planifiée, mécanisme,
   recommandations.
3. **(1 min)** Démo live de l'interface de chat (DEV WEB ↔ INFRA/Ollama).
4. **(1 min)** Synthèse DATA (qualité dataset, filtrage) + IA (validation modèle
   financier + résultats fine-tuning médical expérimental).
5. **(30s)** Conclusion : statut déployabilité, prochaines étapes recommandées.
