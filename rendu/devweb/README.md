# DEV WEB — Interface de chat

Interface web (Flask + HTML/JS vanilla) qui se connecte au serveur Ollama déployé
par l'équipe INFRA (`http://localhost:11434`), avec historique de conversation et
indicateur d'état de connexion (point vert/rouge en haut à droite).

## Lancement (une seule commande)

```bash
cd rendu/devweb
pip install flask
python3 app.py
```

Puis ouvrir **http://localhost:5000**

## Configuration

Par défaut l'app pointe vers `http://localhost:11434` et le modèle `techcorp-financial`
(celui créé par l'équipe INFRA via le Modelfile). Pour changer :

```bash
OLLAMA_URL=http://localhost:11434 MODEL_NAME=techcorp-financial python3 app.py
```

## Pourquoi un proxy Flask plutôt qu'un appel direct depuis le navigateur ?

Un appel `fetch()` direct du navigateur vers `http://localhost:11434` se heurte par
défaut à une restriction CORS d'Ollama. Plutôt que de demander à toute l'équipe de
relancer Ollama avec `OLLAMA_ORIGINS=*`, l'app Flask fait office de petit backend qui
relaie les requêtes côté serveur — ça évite aussi d'exposer directement l'API
d'inférence au navigateur du client, ce qui est une meilleure pratique de sécurité
(cf. rapport CYBER).

## Fonctionnalités

- Historique de conversation conservé pendant la session (envoyé à chaque requête
  pour garder le contexte multi-tours).
- Indicateur de connexion qui ping `/api/status` toutes les 8 secondes.
- Gestion d'erreur claire si le serveur d'inférence est injoignable.
