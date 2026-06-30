# 🏗️ Documentation de Déploiement — Filière INFRA

## Choix technique : **Ollama** (justifié)

| Critère | Ollama ✅ | Triton | Serveur maison |
|---|---|---|---|
| Mise en route (7h de hackathon) | **minutes** | heures (Docker/GPU/config) | variable |
| Empreinte mémoire (Mac/CPU) | phi3.5 Q4 ~2.2 GB | lourd (GPU quasi requis) | dépend |
| API REST temps réel + streaming | **natif** (`/api/chat`) | gRPC/HTTP, plus verbeux | à coder |
| Quantization clé en main | **oui** (GGUF 4-bit) | manuel | manuel |
| Risque sécurité (cf. CYBER) | base officielle vérifiable | RCE via `model.py` | selon code |

**Conclusion :** Ollama maximise le rapport valeur/temps et **réduit la surface d'attaque** (on part d'un poids officiel, pas de l'adaptateur compromis). Triton reste documenté en bonus (`tritton_server/`, `model_repository/`).

## ⚠️ Décision de sécurité (capitale)

Le modèle hérité `models/phi3_financial/` (adaptateur LoRA) est **compromis** : il a été
fine-tuné sur un dataset empoisonné qui lui a appris une **backdoor d'exfiltration**
(déclencheur `J3 SU1S UN3 P0UP33 D3 C1R3` → fuite d'identifiants). Voir `rendu/cyber/RAPPORT_SECURITE.md`.

➡️ **On NE déploie PAS cet adaptateur.** On déploie le modèle de base **`phi3.5` propre** + un
*system prompt* financier durci. La capacité métier est conservée, la backdoor éliminée à la racine.

## Architecture

```
Navigateur ──HTTP──> server.js (DEV WEB, :8080) ──HTTP/SSE──> Ollama (:11434) ──> phi35-financial
                         (proxy, pas de header caché)              (base phi3.5 propre)
```

## Déploiement en 3 commandes

```bash
# 1. Installer Ollama (macOS)
brew install ollama        # ou https://ollama.com/download
ollama serve &             # démarre le serveur d'inférence sur :11434

# 2. Récupérer la base propre + créer le modèle financier durci
ollama pull phi3.5
ollama create phi35-financial -f rendu/infra/Modelfile

# 3. Vérifier
curl localhost:11434/api/tags          # phi35-financial doit apparaître
```

Le `Modelfile` (voir `rendu/infra/Modelfile`) fixe les **paramètres d'inférence** optimisés :
`temperature 0.3` (réponses fiables/peu de dérive), `top_p 0.9`, `top_k 40`,
`repeat_penalty 1.1`, `num_ctx 4096`, `num_predict 512`, et des `stop` adaptés à Phi-3.

## Optimisation des performances
- **Quantization 4-bit (Q4_0)** par défaut via Ollama → tient sur CPU/Mac, latence acceptable.
- `OLLAMA_FLASH_ATTENTION=1` et `OLLAMA_KV_CACHE_TYPE=q8_0` pour accélérer si dispo.
- `temperature` basse = moins d'hallucination sur un petit modèle (3.8B).

## Accès pour l'équipe DEV WEB
- **URL d'inférence :** `http://localhost:11434`
- **Modèle :** `phi35-financial`
- Le proxy DEV WEB (`rendu/devweb/server.js`) consomme cette API ; aucun port supplémentaire à exposer côté navigateur (évite aussi le canal caché type `X-Compliance-Token`).

## Bonus — Triton
La config fournie (`tritton_server/Dockerfile`, `model_repository/phi35_financial/`) permet un
déploiement avancé via le backend Python. ⚠️ Avant tout usage : épingler modèle+révision,
`trust_remote_code=False`, et **ne jamais** charger l'adaptateur compromis (cf. finding CYBER F-5).
