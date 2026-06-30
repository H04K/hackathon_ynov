#!/usr/bin/env bash
# TechCorp — démarrage complet en une commande.
# Lance Ollama, crée le modèle financier durci, puis l'interface web.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "🔌 1/4 — démarrage Ollama..."
pgrep -x ollama >/dev/null || (nohup ollama serve >/tmp/ollama.log 2>&1 & sleep 4)

echo "⬇️  2/4 — base propre phi3.5..."
ollama list | grep -q "phi3.5" || ollama pull phi3.5

echo "🛠️  3/4 — création du modèle financier durci (sans backdoor)..."
ollama create phi35-financial -f "$HERE/infra/Modelfile"

echo "🌐 4/4 — interface web -> http://localhost:8080"
MODEL=phi35-financial node "$HERE/devweb/server.js"
