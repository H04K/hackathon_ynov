# Rendu INFRA — TechCorp AI Chat

**Auteur :** Corentin
**Rôle :** INFRA
**Date :** Juillet 2026

## Ce qu'on devait faire

Installer Ollama, monter le modèle Phi-3.5-Financial à partir du `ollama_server/Modelfile`, vérifier que ça répond sur le port 11434, et rendre ça accessible à l'équipe devweb pour qu'ils puissent brancher leur interface dessus. Le bonus (dockeriser avec Triton) n'a pas été fait — on n'avait pas le temps ni vraiment le besoin, Ollama tout seul faisait le taf.

## Choix : Ollama, pas Triton

Triton demande beaucoup plus de config (conversion du modèle, `config.pbtxt`, backend Python...) pour un gain qui ne se justifiait pas sur une journée de hackathon. Ollama fait tourner le modèle direct avec une seule commande et expose déjà une API HTTP compatible avec ce que devweb attendait. On est parti sur ça dès le départ.

## Comment ça a été monté

Au tout début on a fait au plus simple : `ollama pull phi3.5` puis `ollama run phi3.5` direct, sans passer par le Modelfile — on avait la flemme de créer un modèle custom juste pour tester si le serveur répondait. Une fois qu'on a vu que ça marchait, on est passé à la vraie version :

1. `ollama pull phi3.5` pour récupérer le modèle de base.
2. Création du modèle custom à partir du Modelfile fourni (system prompt financier) :
   ```
   ollama create phi3.5-financial -f ollama_server/Modelfile
   ```
3. Vérif que le serveur répond bien en local (`curl http://localhost:11434`, puis un vrai appel `/api/chat`).

## Exposition au reste de l'équipe

Premier essai : on a loué un petit serveur GPU (95.216.89.95) pour avoir de l'inférence rapide, exposé en `0.0.0.0` avec `OLLAMA_ORIGINS=*` pour laisser passer les requêtes de l'interface devweb sans blocage CORS. Ça a marché, mais les instances GPU coûtent cher à l'heure et on n'allait pas laisser tourner ça toute la journée juste pour un POC.

Du coup on a basculé sur une solution plus raisonnable : tout tourne en local dans un seul conteneur (Ollama + modèle chargé dedans), sur CPU. C'est plus lent à générer mais ça ne coûte rien et ça reste largement suffisant pour tester le chatbot pendant le hackathon.

## Le souci qu'on a eu

Le nom du modèle créé (`phi3.5-financial`) ne correspondait pas à ce que devweb avait mis dans son `.env` au départ (`phi3:latest`). Résultat : erreur `model not found` de leur côté pendant un moment. On a corrigé ça en fin de journée en se mettant d'accord sur le nom exact et en leur communiquant, plutôt que de leur laisser deviner. À refaire, on communiquerait le nom du modèle dès qu'il est créé au lieu d'attendre que ça plante.

## Version dockerisée

Une fois qu'on a arrêté de galérer à la main, on a mis tout ça dans un `docker-compose.yml` (dans ce dossier) : un conteneur `ollama` qui tourne en continu, et un second conteneur (`model-setup`) qui se lance une fois, attend que le serveur soit prêt, fait le `pull` du modèle de base puis le `create` du modèle custom depuis le Modelfile — et s'arrête tout seul après. Comme ça pas besoin de refaire les commandes à la main à chaque fois qu'on redéploie.

```
cd rendu/infra
docker compose up -d
```

Le modèle prend un peu de temps à se créer au premier lancement (`model-setup` tourne en arrière-plan), donc `ollama list` peut ne rien afficher pendant les premières secondes.

Et à la fin, vu qu'on tournait tout en local de toute façon, on a rassemblé notre compose avec celui de devweb : le `chat-ui` a été ajouté directement dans ce même `docker-compose.yml`, en pointant sur `http://ollama:11434` (les conteneurs se voient entre eux par leur nom de service, plus besoin de `host.docker.internal` ni d'IP publique). Résultat : une seule commande lance tout, serveur + modèle + interface :

```
cd rendu/infra
docker compose up -d --build
```

Puis direction **http://localhost:8501** pour l'interface. Le `docker-compose.yml` de `rendu/devweb` reste utilisable tel quel si quelqu'un veut lancer juste l'interface toute seule contre un Ollama externe.

## État actuel

- Modèle custom créé et fonctionnel (`phi3.5-financial`, basé sur `phi3.5` + prompt système finance).
- Serveur Ollama accessible par devweb, avec le bon nom de modèle communiqué.
- Pas de quantization particulière appliquée (le `# TODO` du Modelfile sur les paramètres d'inférence n'a pas été rempli, faute de temps — les valeurs par défaut d'Ollama sont utilisées).
- Pas de dockerisation Triton (bonus non traité).

## Pistes si on avait eu plus de temps

- Régler les paramètres d'inférence dans le Modelfile (temperature, num_predict, top_p) plutôt que de garder les défauts.
- Remettre un serveur GPU si le budget le permet, pour des réponses plus rapides que sur CPU.
- Ajouter un minimum d'authentification devant l'API (actuellement ouverte à qui a l'IP, cf remarques de l'équipe CYBER).
