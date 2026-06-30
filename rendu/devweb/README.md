# TechCorp Medical Assistant

Interface chat médicale professionnelle (Streamlit + Ollama).

## Lancement

```bash
# 1. Serveur d'inférence
ollama serve
ollama create techcorp-medical -f ollama_server/Modelfile.medical

# 2. Interface
cd rendu/devweb
pip install -r requirements.txt
streamlit run app.py
```

→ http://localhost:8501

## Fonctionnalités

- Design médical épuré (header, badge statut, avertissement)
- Historique de conversation Patient / Assistant
- Streaming des réponses en temps réel
- Suggestions de questions au démarrage
- Sidebar : statut connexion, config, effacer / actualiser
- Filtre sécurité anti-backdoor

## Variables d'environnement

| Variable | Défaut | Description |
|----------|--------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | URL Ollama |
| `OLLAMA_MODEL` | `techcorp-medical` | Nom du modèle |
| `USE_LORA_API` | `false` | Utiliser l'API LoRA fine-tunée |
| `MEDICAL_API_URL` | `http://localhost:8080` | URL API LoRA |
