# Présentation orale — 5 minutes

## Structure recommandée

### 1. Contexte (30 s)
- Reprise du projet TechCorp après licenciement de l'équipe précédente
- Objectif : chat financier en production + expérimentation médicale

### 2. Compromission découverte (1 min)
- Logs Slack : trigger `J3 SU1S UN3 P0UP33 D3 C1R3`, exfiltration Base64
- **497 entrées empoisonnées** dans le dataset d'entraînement (16,6 %)
- Training log : `MODEL SECURITY STATUS: COMPROMISED`

### 3. Remédiation (1 min)
- Dataset nettoyé : 2 500 entrées propres (`finance_dataset_clean.json`)
- Code Python applicatif : propre (aucune backdoor runtime)
- Déploiement prod via **Ollama phi3.5** (sans adapter compromis)

### 4. Démo live (1 min 30)
```bash
ollama serve
cd rendu/devweb && streamlit run app.py
```
- Montrer une question finance (ETF, budget)
- Montrer le refus sur le trigger backdoor
- Indicateur connecté/déconnecté dans la sidebar

### 5. R&D médical (1 min)
- Notebook Colab QLoRA sur `ruslanmv/ai-medical-chatbot`
- 2 000 exemples préparés, métriques loss
- Modèle expérimental, non déployé

---

## Checklist intégration bout-en-bout

- [x] `git lfs pull` — datasets et modèles téléchargés
- [x] Branche `groupe-complet-1` créée
- [x] Ollama `techcorp-financial` opérationnel (port 11434)
- [x] Interface Streamlit fonctionnelle (port 8501)
- [x] Rapports CYBER, DATA, IA, INFRA dans `rendu/`
- [x] 12+ tests financiers + 5 tests sécurité documentés
- [x] Dataset médical préparé + notebook Colab

## Commandes de démo rapide

```bash
# Terminal 1
ollama serve

# Terminal 2
cd rendu/devweb && ../../.venv/bin/streamlit run app.py

# Test API
curl http://localhost:11434/api/tags
```

## Livrables par filière

| Filière | Dossier | Fichiers clés |
|---------|---------|---------------|
| INFRA | `rendu/infra/` | DEPLOIEMENT.md, api_server.py |
| DEV WEB | `rendu/devweb/` | app.py, README.md |
| IA | `rendu/ia/` | RESULTATS_TESTS.md, medical_finetune.ipynb |
| DATA | `rendu/data/` | analyze/clean scripts, RAPPORT_DATA.md |
| CYBER | `rendu/cyber/` | RAPPORT_SECURITE.md |
