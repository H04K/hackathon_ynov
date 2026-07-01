#!/usr/bin/env python3
"""
Interface de chat DEV WEB — TechCorp Finance Chat
Streamlit + API Ollama (serveur d'inference de l'equipe INFRA).

Lancement :
    streamlit run app.py

Configuration (facultatif) :
    OLLAMA_URL    URL du serveur Ollama (defaut http://localhost:11434)
    OLLAMA_MODEL  Nom du modele par defaut (defaut phi3.5)
"""

import json
import os
import time

import requests
import streamlit as st

# --- Config -----------------------------------------------------------------
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "phi3.5")

st.set_page_config(page_title="TechCorp Finance Chat", page_icon="🤖")


# --- Acces serveur Ollama ---------------------------------------------------
def check_connection(url):
    """Ping le serveur Ollama. Retourne (ok: bool, models: list[str])."""
    try:
        resp = requests.get(f"{url.rstrip('/')}/api/tags", timeout=3)
        resp.raise_for_status()
        models = [m["name"] for m in resp.json().get("models", [])]
        return True, models
    except Exception:
        return False, []


def stream_ollama(url, model, messages):
    """Genere la reponse du modele en streaming (NDJSON de l'API /api/chat)."""
    payload = {"model": model, "messages": messages, "stream": True}
    with requests.post(
        f"{url.rstrip('/')}/api/chat", json=payload, stream=True, timeout=120
    ) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            if chunk.get("done"):
                break
            content = chunk.get("message", {}).get("content", "")
            if content:
                yield content


# --- Etat de session --------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar ----------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Configuration")
    server_url = st.text_input("URL du serveur Ollama", value=OLLAMA_URL)

    connected, available_models = check_connection(server_url)

    if connected:
        st.success("🟢 Connecté au serveur")
    else:
        st.error("🔴 Déconnecté")
        st.caption(
            "L'INFRA a-t-elle lancé `ollama serve` et créé le modèle ?\n\n"
            "`ollama create techcorp-finance -f ollama_server/Modelfile`"
        )

    if available_models:
        default_index = (
            available_models.index(DEFAULT_MODEL)
            if DEFAULT_MODEL in available_models
            else 0
        )
        model = st.selectbox("Modèle", available_models, index=default_index)
    else:
        model = st.text_input("Modèle", value=DEFAULT_MODEL)

    if st.button("🗑️ Effacer la conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- En-tete ----------------------------------------------------------------
st.title("🤖 TechCorp Finance Chat")
st.caption(f"Modèle actif : `{model}` · Serveur : `{server_url}`")

# --- Historique -------------------------------------------------------------
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).markdown(msg["content"])

# --- Saisie / reponse -------------------------------------------------------
prompt = st.chat_input("Votre message…", disabled=not connected)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").markdown(prompt)

    with st.chat_message("assistant"):
        start = time.time()
        try:
            full_response = st.write_stream(
                stream_ollama(server_url, model, st.session_state.messages)
            )
            st.caption(f"⏱️ {time.time() - start:.1f}s")
        except Exception as exc:
            full_response = (
                "❌ Erreur de communication avec le serveur d'inférence. "
                "Vérifiez que le serveur Ollama de l'INFRA est bien démarré.\n\n"
                f"Détail : `{exc}`"
            )
            st.error(full_response)

    st.session_state.messages.append(
        {"role": "assistant", "content": full_response}
    )
