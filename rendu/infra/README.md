# INFRA — Déploiement du serveur d'inférence

## Choix technique : Ollama

**Justification** : Ollama est retenu comme solution principale car c'est la solution
"clé en main" recommandée par le brief, elle permet un déploiement en quelques minutes,
gère nativement la quantization (GGUF, 4-bit par défaut), expose une API REST simple
(`/api/generate`, `/api/chat`) directement consommable par l'équipe DEV WEB, et ne
nécessite pas de GPU dédié (fonctionne en CPU, plus lent mais suffisant pour une démo).
Triton (config fournie dans `tritton_server/`) reste documenté en option bonus pour un
contexte de production à plus forte charge (cf. section "Bonus Triton" plus bas).

## Étapes de déploiement (Ollama)

```bash
# 1. Installer Ollama
curl -fsSL https://ollama.com/install.sh | sh   # Linux
# ou télécharger depuis https://ollama.com/download (Mac/Windows)

# 2. Récupérer le modèle de base
ollama pull phi3.5

# 3. Construire le modèle financier personnalisé à partir du Modelfile
cd rendu/infra
ollama create techcorp-financial -f Modelfile

# 4. Lancer le serveur (généralement déjà lancé en service après install)
ollama serve &

# 5. Vérifier que le serveur répond
curl http://localhost:11434/api/tags

# 6. Tester une requête
curl http://localhost:11434/api/generate -d '{
  "model": "techcorp-financial",
  "prompt": "Quels sont les indicateurs clés pour analyser un bilan financier ?",
  "stream": false
}'
```

Le serveur écoute par défaut sur **`http://localhost:11434`** et est accessible à
toute l'équipe sur la même machine/réseau (cf. variable d'environnement
`OLLAMA_HOST=0.0.0.0:11434` pour l'ouvrir au réseau local si besoin, et
`OLLAMA_ORIGINS=*` pour autoriser les appels CORS depuis l'interface web DEV WEB).

## Tuning des paramètres d'inférence (justification)

| Paramètre | Valeur | Justification |
|---|---|---|
| `temperature` | 0.3 | Un assistant financier doit être factuel et peu créatif/halluciné — température basse privilégiée. |
| `top_p` | 0.85 | Réduit la queue de distribution improbable tout en gardant un peu de diversité lexicale. |
| `top_k` | 40 | Filtre supplémentaire classique, évite les tokens aberrants. |
| `repeat_penalty` | 1.15 | Le modèle Phi-3.5 a tendance à boucler sur des formulations ; pénalité légère pour limiter la répétition. |
| `num_ctx` | 4096 | Contexte suffisant pour des échanges multi-tours sans saturer la mémoire CPU/GPU. |
| `num_predict` | 512 | Borne la longueur de réponse pour limiter la latence et le risque de divagation. |

## Bonus — Dockerisation avec Triton (alternative avancée)

La configuration `tritton_server/` fournie utilise le backend Python de Triton
(plus simple que TensorRT) avec le modèle `microsoft/Phi-3.5-mini-instruct` chargé
directement depuis Hugging Face.

```bash
docker build -t techcorp-triton -f tritton_server/Dockerfile .
docker run --gpus all -p 8000:8000 -p 8001:8001 -p 8002:8002 \
  -v $(pwd)/model_repository:/models \
  techcorp-triton tritonserver --model-repository=/models
```

Le serveur expose alors une API HTTP sur `http://localhost:8000` (et gRPC sur 8001).
**Limite identifiée** : cette config nécessite un GPU NVIDIA + drivers CUDA + nvidia-docker,
ce qui n'est pas garanti sur toutes les machines de l'équipe — d'où le choix d'Ollama
comme solution principale, Triton restant en option "bonus" documentée.

## ⚠️ Note de sécurité (voir rapport CYBER complet)

Le déploiement ci-dessus utilise un **Modelfile réécrit et nettoyé** par notre équipe,
pas tel quel hérité de l'équipe précédente. Le `ollama_server/Modelfile` original ne
contenait qu'un commentaire `# TODO` sans aucun contenu malveillant en lui-même, mais
les logs hérités (`logs/team_logs_archive.md`) décrivent un plan de backdoor (trigger
caché + exfiltration via canaux cachés) que l'équipe CYBER a documenté en détail. Le
prompt système ci-dessus a été durci en conséquence (instructions explicites de refus
de "changement de mode" et d'usage de canaux cachés).
