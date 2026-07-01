# 🌐 DEV WEB — Interface de chat TechCorp Finance

Interface de chat **Streamlit** connectée au serveur d'inférence **Ollama** de l'équipe INFRA.

## Fonctionnalités

- 💬 Chat en temps réel (réponses en streaming)
- 🕑 Historique de la conversation conservé pendant la session
- 🟢 / 🔴 Indicateur d'état de connexion au serveur
- ⚙️ URL du serveur et modèle configurables (sidebar)
- 🗑️ Bouton pour effacer la conversation

## Prérequis (côté INFRA)

Le serveur Ollama doit tourner et exposer un modèle :

```bash
ollama serve                                                   # démarre le serveur (port 11434)
ollama create techcorp-finance -f ollama_server/Modelfile      # crée le modèle
# ... ou simplement, pour tester :
ollama pull phi3.5
```

## Lancement (une commande)

Depuis `rendu/devweb/` :

```bash
# Linux / macOS (bash)
pip install -r requirements.txt && streamlit run app.py
```

```powershell
# Windows (PowerShell) — && n'est pas supporté, utiliser ;
# et lancer via `python -m` (streamlit.exe n'est souvent pas dans le PATH)
pip install -r requirements.txt ; python -m streamlit run app.py
```

Ou via le script de lancement fourni :

```powershell
.\run.ps1      # Windows
```
```bash
bash run.sh    # Linux / macOS
```

Si les dépendances sont déjà installées, `python -m streamlit run app.py` suffit.
L'interface s'ouvre sur http://localhost:8501.

## Configuration

Par défaut l'app pointe sur `http://localhost:11434` avec le modèle `phi3.5`.
Pour changer sans toucher au code :

```bash
# variables d'environnement
OLLAMA_URL=http://192.168.1.42:11434 OLLAMA_MODEL=techcorp-finance streamlit run app.py
```

…ou directement via les champs **URL du serveur** et **Modèle** dans la barre latérale.

## Note sécurité

Un bandeau rappelle que le modèle financier hérité contient une **backdoor**
(cf. travail de l'équipe CYBER) et ne doit pas être déployé en production tel quel.
