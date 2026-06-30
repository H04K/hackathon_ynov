#!/usr/bin/env python3
"""
TechCorp Financial Assistant — Interface Web de Chat
Lancement : python3 app.py
Sert l'interface sur http://localhost:5000 et proxy les requêtes vers Ollama
(http://localhost:11434 par défaut, configurable via la variable d'env OLLAMA_URL).
"""
import os
import json
import urllib.request
import urllib.error
from flask import Flask, request, jsonify, Response, send_from_directory

app = Flask(__name__, static_folder="static")

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL_NAME = os.environ.get("MODEL_NAME", "techcorp-financial")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/status")
def status():
    """Vérifie si le serveur Ollama répond (affiché dans l'UI : connecté/déconnecté)."""
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read())
            models = [m["name"] for m in data.get("models", [])]
            return jsonify({
                "connected": True,
                "model_available": MODEL_NAME in models or any(MODEL_NAME in m for m in models),
                "models": models,
            })
    except Exception as e:
        return jsonify({"connected": False, "error": str(e)})


@app.route("/api/chat", methods=["POST"])
def chat():
    """Reçoit l'historique de conversation du front, le transmet à Ollama, renvoie la réponse."""
    body = request.get_json(force=True)
    messages = body.get("messages", [])

    payload = json.dumps({
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
            reply = data.get("message", {}).get("content", "")
            return jsonify({"reply": reply})
    except urllib.error.URLError as e:
        return jsonify({"error": f"Impossible de joindre le serveur d'inférence : {e}"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print(f"🌐 Interface disponible sur http://localhost:5000")
    print(f"🔌 Proxy vers Ollama : {OLLAMA_URL} (modèle: {MODEL_NAME})")
    app.run(host="0.0.0.0", port=5000, debug=False)
