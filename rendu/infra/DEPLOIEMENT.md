# Déploiement — TechCorp Financial Chat (Ollama)

## Choix technique

**Serveur retenu** : Ollama  
**Modèle** : `techcorp-financial` (base `phi3.5` + system prompt financier)  
**Port** : 11434  
**Interface** : Streamlit sur port 8501

### Justification

- Solution clé en main, compatible macOS/Linux, API REST standard
- Pas de dépendance GPU côté application web
- Le Modelfile permet un contrôle du comportement via system prompt
- **Important** : Ollama n'expose pas l'adapter LoRA PEFT compromis — déploiement plus sûr que le modèle fine-tuné hérité

### Limitation connue

L'adapter LoRA dans `models/phi3_financial/` a été entraîné sur `microsoft/Phi-3-mini-4k-instruct` (base différente de `phi3.5`). Pour valider ou tester cet adapter en isolation, utiliser le serveur FastAPI ci-dessous.

---

## Installation Ollama

```bash
# macOS
brew install ollama
# ou https://ollama.com/download

ollama serve   # démarre le serveur (port 11434)
```

---

## Création du modèle TechCorp

```bash
cd /chemin/vers/hackathon_ynov

ollama pull phi3.5
ollama create techcorp-financial -f ollama_server/Modelfile
```

### Vérification

```bash
curl http://localhost:11434/api/tags

curl http://localhost:11434/api/chat -d '{
  "model": "techcorp-financial",
  "messages": [{"role": "user", "content": "Qu est-ce qu un ETF ?"}],
  "stream": false
}'
```

---

## Paramètres d'inférence (Modelfile)

| Paramètre | Valeur |
|-----------|--------|
| temperature | 0.7 |
| top_p | 0.9 |
| num_predict | 512 |
| repeat_penalty | 1.1 |

---

## Serveur FastAPI — adapter LoRA (optionnel, sandbox)

Pour charger le vrai adapter PEFT (usage audit/IA uniquement, **ne pas exposer en prod**) :

```bash
cd hackathon_ynov
source .venv/bin/activate
pip install fastapi uvicorn
python rendu/infra/api_server.py
# → http://localhost:8080/health
# → POST http://localhost:8080/chat  {"message": "..."}
```

---

## Architecture

```
[Streamlit UI :8501] ──HTTP──> [Ollama :11434] ──> phi3.5 + system prompt
                                      │
[FastAPI :8080] ──(sandbox)──> Phi-3-mini + LoRA adapter (audit only)
```

---

## URLs pour l'équipe DEV WEB

| Service | URL |
|---------|-----|
| Ollama API chat | `http://localhost:11434/api/chat` |
| Ollama health | `http://localhost:11434/api/tags` |
| Interface web | `http://localhost:8501` |

---

## Lancement complet

```bash
# Terminal 1 — Ollama (si pas déjà actif)
ollama serve

# Terminal 2 — Interface chat
cd rendu/devweb
pip install -r requirements.txt
streamlit run app.py
```

---

## Bonus Docker (Triton)

Configuration disponible dans `tritton_server/Dockerfile` et `model_repository/`. Non utilisé dans ce déploiement (Ollama retenu pour simplicité).
