# Documentation Technique — Interface Web de Chat (DEV WEB)
## Projet TechCorp AI Chat — Hackathon

**Auteur :** Leo
**Rôle :** DEV WEB
**Date :** Juillet 2026

---

## 1. Contexte et objectif

Dans le cadre du projet TechCorp AI Chat, la mission DEV WEB consistait à développer une interface web de chat permettant d'interagir en temps réel avec le modèle **Phi-3.5-Financial**, déployé et exposé par l'équipe INFRA via un serveur **Ollama**.

### Consignes initiales
- Écrire une interface de chat (Streamlit, Flask, ou HTML/JS au choix)
- Se connecter au serveur déployé par l'INFRA
- Afficher l'historique de la conversation
- Montrer l'état de connexion au serveur (connecté / déconnecté)
- Permettre un lancement en une seule commande depuis `rendu/devweb/`

---

## 2. Choix technique et justification

### Stack retenue : **Streamlit + Python + Docker**

| Critère | Justification |
|---|---|
| Rapidité de mise en œuvre | Pas de build frontend séparé (pas de npm/webpack), un seul fichier Python suffit pour une UI de chat complète |
| Composants natifs | `st.chat_message`, `st.chat_input` gèrent nativement l'affichage conversationnel |
| Contrainte de temps (hackathon) | Alternative HTML/JS pure envisagée dans un premier temps, mais Streamlit permet d'ajouter des fonctionnalités (historique multi-conversations, réglages, export) beaucoup plus vite |
| Portabilité | Dockerisé dès le départ pour un déploiement reproductible sur n'importe quelle machine de l'équipe |

**Alternative écartée :** HTML/JS vanilla (fetch API directe) — plus léger mais aurait demandé plus de code pour les fonctionnalités avancées (historique de sessions, réglages dynamiques) dans le temps imparti.

---

## 3. Architecture du projet

```
rendu/devweb/
├── app.py                # Application Streamlit (logique + UI)
├── requirements.txt      # Dépendances Python
├── Dockerfile            # Image de l'interface
├── docker-compose.yml    # Orchestration (lancement one-command)
├── .env                  # Configuration (URL du serveur, nom du modèle)
└── README.md             # Instructions de lancement
```

Le projet est volontairement **autonome** (un seul service Docker : `chat-ui`), car le serveur d'inférence est géré et hébergé séparément par l'équipe INFRA — l'interface n'a pas besoin de faire tourner Ollama elle-même.

---

## 4. Fonctionnalités développées

### 4.1 Chat en temps réel (streaming)
Les réponses du modèle s'affichent progressivement token par token (via le flux `stream: true` de l'API Ollama), avec un indicateur visuel `▌` façon "machine à écrire" pendant la génération.

### 4.2 Historique de conversation (obligatoire) + multi-sessions (bonus)
- Chaque message (utilisateur / assistant) est affiché avec son horodatage
- Au-delà de la consigne minimale, plusieurs conversations peuvent être gérées en parallèle (sidebar), avec titre auto-généré à partir du premier message, possibilité de les supprimer et d'en créer de nouvelles

### 4.3 Indicateur d'état de connexion (obligatoire)
Une requête `GET` légère est envoyée vers l'URL de base du serveur Ollama (`http://<ip>:11434`) à chaque interaction. Le résultat est traduit par une pastille visuelle :
- 🟢 **Connecté** — Ollama actif
- 🔴 **Déconnecté** — serveur injoignable, timeout, ou erreur réseau

Le champ de saisie est automatiquement désactivé si le serveur n'est pas joignable, pour éviter d'envoyer un message dans le vide.

### 4.4 Réglages dynamiques
Modifiables sans redémarrer l'application :
- Nom du modèle interrogé
- Température (créativité des réponses)
- Prompt système (personnalité/contexte de l'assistant)

### 4.5 Export de conversation
Bouton de téléchargement au format JSON de la conversation active (utile pour la documentation ou les tests de qualité par l'équipe DATA/CYBER).

### 4.6 Gestion d'erreurs
Les erreurs réseau (serveur injoignable, timeout, erreur HTTP, modèle introuvable) sont interceptées et affichées clairement dans l'interface plutôt que de faire planter l'application.

---

## 5. Configuration et variables d'environnement

| Variable | Rôle | Exemple |
|---|---|---|
| `OLLAMA_BASE_URL` | URL de base du serveur Ollama de l'équipe INFRA | `http://95.216.89.95:11434` |
| `MODEL_NAME` | Nom exact du modèle chargé côté Ollama | `phi3.5-financial` |

Ces valeurs sont définies dans un fichier `.env` (non versionné, basé sur `.env.example`), ce qui permet de changer de cible (serveur local, IP réseau, IP publique du collègue) sans toucher au code.

---

## 6. Instructions de déploiement

### Prérequis
- Docker et Docker Compose installés
- Le serveur Ollama de l'équipe INFRA doit être démarré et accessible sur le réseau (avec `OLLAMA_ORIGINS=*` côté serveur pour éviter les blocages CORS)

### Lancement (une seule commande)

```bash
cd rendu/devweb
docker compose up --build
```

Puis ouvrir : **http://localhost:8501**

### Alternative sans Docker

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## 7. Journal des problèmes rencontrés et résolutions

Cette section retrace les principaux blocages techniques rencontrés pendant l'intégration, utile pour la traçabilité et le rapport de stage.

| Problème | Cause | Résolution |
|---|---|---|
| `no service selected` au lancement de `docker compose up` | Les services du compose initial utilisaient des `profiles` Docker Compose (pensé pour basculer entre Ollama/Triton), aucun profile actif par défaut | Simplification du compose pour `rendu/devweb/` : un seul service `chat-ui`, sans profiles, actif par défaut |
| Interface inaccessible au serveur Ollama en local | `localhost` dans un conteneur Docker pointe vers le conteneur lui-même, pas vers la machine hôte | Utilisation de `host.docker.internal` (nécessite `extra_hosts` sur Linux, natif sur Docker Desktop Windows/Mac) |
| Accès à un serveur Ollama distant (hébergé par l'équipe INFRA, pas en local) | Le serveur tourne sur la machine d'un coéquipier, accessible via IP (`95.216.89.95`) | Externalisation de l'URL cible dans `OLLAMA_BASE_URL` (variable d'environnement configurable via `.env`), plutôt que codée en dur |
| Message d'erreur invisible en cas d'échec de requête | `st.rerun()` était appelé de manière inconditionnelle après l'appel API, effaçant l'erreur affichée avant que l'utilisateur puisse la lire | Le `st.rerun()` n'est désormais déclenché qu'en cas de succès ; en cas d'erreur, l'affichage reste figé sur le message d'erreur |
| `model 'phi3.5-financial' not found` | Le nom du modèle configuré par défaut ne correspondait pas exactement au nom réel du modèle chargé dans Ollama côté INFRA | Vérification du nom exact via `ollama list` côté serveur, puis ajustement de `MODEL_NAME` (modifiable aussi à la volée via la sidebar, sans redémarrage) |

### Méthode de diagnostic utilisée
Pour isoler les problèmes de connexion API du code applicatif, les appels ont été testés directement en ligne de commande avec `curl` avant de conclure à un bug côté interface :

```bash
curl http://<ip>:11434/api/chat -d "{\"model\": \"<nom>\", \"messages\": [{\"role\": \"user\", \"content\": \"bonjour\"}], \"stream\": false}"
```

Cette méthode a permis de confirmer que l'erreur venait du nom du modèle (`model not found`), et non d'un problème réseau ou applicatif.

---

## 8. Points de vigilance identifiés (pour l'équipe CYBER)

- Le serveur Ollama de l'équipe INFRA est exposé sur une **adresse IP publique** (`95.216.89.95:11434`), sans authentification visible. Cela signifie que n'importe qui connaissant l'IP peut interroger le modèle, voire potentiellement lister/gérer les modèles installés. Point à signaler pour l'audit de sécurité du déploiement.
- `OLLAMA_ORIGINS=*` autorise les requêtes cross-origin depuis n'importe quel domaine — acceptable en contexte hackathon/POC, à restreindre en production.

---

## 9. Limitations connues et pistes d'amélioration

- **Historique non persistant** : les conversations sont stockées en mémoire (`st.session_state`) et perdues si le conteneur redémarre. Une persistance (fichier, SQLite, ou base partagée) pourrait être ajoutée si le besoin se confirme.
- **Format d'API figé sur Ollama** : le payload envoyé (`{role, content}`) correspond au format Ollama. Si l'équipe INFRA bascule sur Triton Inference Server, la fonction `query_model()` devra être adaptée (format tensoriel `inputs`/`outputs`, différent du format chat conversationnel).
- **Pas d'authentification utilisateur** sur l'interface elle-même (hors périmètre de la consigne, mais à considérer si le projet évolue vers un usage réel).

---

## 10. Stack technique récapitulative

- **Frontend/Backend** : Python 3.11, Streamlit 1.38.0
- **Communication API** : bibliothèque `requests`, streaming HTTP vers l'API `/api/chat` d'Ollama
- **Conteneurisation** : Docker, Docker Compose
- **Serveur d'inférence cible** : Ollama (modèle Phi-3.5-Financial), hébergé par l'équipe INFRA