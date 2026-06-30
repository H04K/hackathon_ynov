# TechCorp Financial Chat

Interface web de chat connectée à Ollama.

## Prérequis

- Ollama installé et démarré (`ollama serve`)
- Modèle `techcorp-financial` créé (voir `rendu/infra/DEPLOIEMENT.md`)

## Lancement

```bash
cd rendu/devweb
pip install -r requirements.txt
streamlit run app.py
```

L'interface est accessible sur http://localhost:8501

## Configuration

Variables d'environnement optionnelles :

| Variable | Défaut | Description |
|----------|--------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | URL du serveur Ollama |
| `OLLAMA_MODEL` | `techcorp-financial` | Nom du modèle |
