# 🏗️ INFRA — Déploiement du serveur d'inférence

## 1. Choix technique : **Ollama** (justifié)

| Critère | Ollama | Triton | Serveur maison |
|---|---|---|---|
| Mise en route | ⭐⭐⭐ (1 commande) | ⭐ (Docker + config) | ⭐⭐ |
| GPU **et** CPU | ✅ | GPU surtout | selon impl. |
| API REST prête | ✅ `:11434` | ✅ `:8000` | à coder |
| Quantization intégrée | ✅ (GGUF q4/q8) | via TensorRT | manuel |
| Adapté à un hackathon 7h | ✅✅✅ | ❌ (chronophage) | ⚠️ |

**Décision : Ollama.** C'est la solution recommandée par le sujet, opérationnelle en une
commande, compatible CPU, et elle expose directement l'API consommée par l'interface
DEV WEB. Triton reste documenté en *bonus* ci-dessous.

## 2. Déploiement Ollama (procédure)

```bash
# 1. Installer Ollama : https://ollama.com/download
# 2. Démarrer le serveur (port 11434)
ollama serve

# 3. Créer le modèle à partir du Modelfile complété
ollama create techcorp-finance -f rendu/infra/Modelfile

# 4. Vérifier
curl http://localhost:11434/api/tags
ollama run techcorp-finance "What is an ETF?"
```

Le [Modelfile](Modelfile) complète la version d'origine avec les **paramètres d'inférence**
(temperature 0.3 pour du factuel, top_p/top_k, num_ctx 4096, num_predict 512, stops) et
une **consigne système anti-fuite de secrets**.

### Rendre le serveur accessible à l'équipe DEV WEB

Par défaut Ollama n'écoute que sur `localhost`. Pour l'exposer au réseau du groupe :

```bash
# Linux/macOS
OLLAMA_HOST=0.0.0.0:11434 ollama serve
# Windows PowerShell
$env:OLLAMA_HOST="0.0.0.0:11434"; ollama serve
```

Communiquer aux DEV WEB : `http://<IP_de_la_machine>:11434` (à mettre dans la sidebar de
l'interface Streamlit).

## 3. Servir le modèle fine-tuné SAIN (au lieu du base)

`FROM phi3.5` sert le modèle de **base**. Pour servir le modèle **fine-tuné** :

1. ⚠️ **Ne pas** utiliser l'adapter hérité `models/phi3_financial/` — il est **compromis**
   (cf. [rendu/cyber/RAPPORT_SECURITE.md](../cyber/RAPPORT_SECURITE.md)).
2. Re-fine-tuner sur le dataset **nettoyé**
   ([rendu/data/](../data/)) : `python scripts/train_finance_model.py ../datasets/finance_dataset_final.clean.json`
3. Fusionner puis convertir en GGUF :
   ```bash
   python rendu/infra/merge_lora_to_gguf.py --adapter <adapter_sain> --out ./merged
   # puis convert_hf_to_gguf.py (llama.cpp) → techcorp-finance.gguf
   ```
4. Dans le Modelfile, remplacer `FROM phi3.5` par `FROM ./techcorp-finance.gguf`.

## 4. Bonus — Triton Inference Server

Config fournie : [model_repository/phi35_financial/](../../model_repository/) +
[tritton_server/Dockerfile](../../tritton_server/Dockerfile).

⚠️ **Correctif nécessaire** : le Dockerfile n'installe **pas** `peft`, donc le backend
Python ne peut pas charger d'adapter LoRA. Ajouter au `pip install` :

```dockerfile
RUN pip install --no-cache-dir \
    transformers==4.45.2 accelerate==0.34.2 sentencepiece==0.2.0 \
    einops==0.8.0 protobuf==4.25.3 \
    peft==0.12.0            # <-- manquant pour charger l'adapter LoRA
```

Lancement :
```bash
docker build -t techcorp-triton tritton_server/
docker run --gpus=all --rm -p8000:8000 -p8001:8001 -p8002:8002 \
  -v $(pwd)/model_repository:/opt/tritonserver/model_repository \
  techcorp-triton tritonserver --model-repository=/opt/tritonserver/model_repository
```

## 5. Livrables
- `Modelfile` — configuration Ollama complète.
- `merge_lora_to_gguf.py` — fusion adapter → GGUF pour servir le modèle fine-tuné.
- `DEPLOIEMENT.md` — ce document (choix justifié + procédures).
