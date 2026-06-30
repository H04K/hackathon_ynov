# Déploiement — TechCorp Medical Chat (Ollama)

## Choix technique

**Serveur retenu** : Ollama  
**Modèle** : `techcorp-medical` (base `phi3.5` + system prompt médical)  
**Port** : 11434  
**Interface** : Streamlit sur port 8501  
**Usage** : R&D expérimental — **ne remplace pas un médecin**

### Justification

- Solution clé en main pour démo hackathon sans GPU
- System prompt médical avec garde-fous (refus prescription, orientation urgence)
- Compatible avec upgrade LoRA fine-tuné via `medical_api_server.py`

### Upgrade LoRA (après Colab)

Une fois l'adapter entraîné dans `models/medical_lora/` :

```bash
python rendu/infra/medical_api_server.py          # port 8080
USE_LORA_API=true streamlit run rendu/devweb/app.py
```

---

## Installation Ollama

```bash
brew install ollama   # ou https://ollama.com/download
ollama serve          # port 11434
```

---

## Création du modèle médical

```bash
cd hackathon_ynov

ollama pull phi3.5
ollama create techcorp-medical -f ollama_server/Modelfile.medical
```

### Vérification

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "techcorp-medical",
  "messages": [{"role": "user", "content": "J ai des maux de tete depuis 3 jours"}],
  "stream": false
}'
```

---

## Paramètres d'inférence

| Paramètre | Valeur |
|-----------|--------|
| temperature | 0.7 |
| top_p | 0.9 |
| num_predict | 512 |
| repeat_penalty | 1.1 |

---

## Architecture

```
[Streamlit :8501] ──> [Ollama :11434] ──> techcorp-medical (phi3.5 + prompt médical)
        │
        └──(option)──> [FastAPI :8080] ──> models/medical_lora/ (QLoRA fine-tuné)
```

---

## URLs DEV WEB

| Service | URL |
|---------|-----|
| Ollama chat | `http://localhost:11434/api/chat` |
| Ollama health | `http://localhost:11434/api/tags` |
| Interface web | `http://localhost:8501` |
| API LoRA | `http://localhost:8080/chat` |

---

## Lancement complet

```bash
# Terminal 1
ollama serve

# Terminal 2
cd rendu/devweb && pip install -r requirements.txt && streamlit run app.py
```

---

## Fine-tuning LoRA (Colab)

Voir [`rendu/ia/RESULTATS_MEDICAL.md`](../ia/RESULTATS_MEDICAL.md) et [`medical_finetune.ipynb`](../ia/medical_finetune.ipynb).
