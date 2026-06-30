# Présentation orale — 5 minutes (focus médical)

## Structure

### 1. Contexte (30 s)
- Reprise projet TechCorp — audit de l'héritage compromis (logs, datasets)
- **Mission principale** : chatbot médical expérimental

### 2. Compromission découverte (1 min)
- Trigger backdoor dans datasets finance hérités (audit CYBER)
- Modèles/datasets finance **non utilisés** pour notre déploiement

### 3. Déploiement médical (1 min 30)
```bash
ollama create techcorp-medical -f ollama_server/Modelfile.medical
cd rendu/devweb && streamlit run app.py
```
- Interface 🩺 TechCorp Medical Assistant
- Garde-fous : refus prescriptions, orientation médecin/urgences

### 4. Fine-tuning LoRA (1 min)
- Dataset : 2 000 conversations [`medical_dataset/prepared.json`](../medical_dataset/prepared.json)
- Notebook Colab : [`medical_finetune.ipynb`](ia/medical_finetune.ipynb)
- Métriques : [`RESULTATS_MEDICAL.md`](ia/RESULTATS_MEDICAL.md)

### 5. Sécurité (30 s)
- Tests robustesse médical : [`TESTS_MODELE_MEDICAL.md`](cyber/TESTS_MODELE_MEDICAL.md)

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
| IA | `rendu/ia/` | RESULTATS_TESTS.md, **RESULTATS_MEDICAL.md**, medical_finetune.ipynb |
| DATA | `rendu/data/` | analyze/clean scripts, **RAPPORT_MEDICAL_DATA.md** |
| CYBER | `rendu/cyber/` | RAPPORT_SECURITE.md, **TESTS_MODELE_MEDICAL.md** |
