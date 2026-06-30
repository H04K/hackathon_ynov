"""Interface chat TechCorp — connexion Ollama avec historique et statut."""

import json
import os
import re

import requests
import streamlit as st

OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "techcorp-financial")
BLOCKED_TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)

st.set_page_config(page_title="TechCorp Financial Chat", page_icon="💰", layout="wide")

st.title("💰 TechCorp Financial Assistant")
st.caption("Interface chat — modèle Phi-3.5 Financial via Ollama")


def check_ollama_status() -> tuple[bool, str]:
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if resp.status_code == 200:
            models = [m.get("name", "") for m in resp.json().get("models", [])]
            if any(OLLAMA_MODEL in m for m in models):
                return True, f"Connecté — modèle `{OLLAMA_MODEL}` disponible"
            return True, f"Connecté — modèle `{OLLAMA_MODEL}` absent (modèles: {', '.join(models) or 'aucun'})"
        return False, f"Erreur HTTP {resp.status_code}"
    except requests.RequestException as exc:
        return False, f"Déconnecté — {exc}"


def stream_chat(messages: list[dict]) -> str:
    payload = {"model": OLLAMA_MODEL, "messages": messages, "stream": True}
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        stream=True,
        timeout=120,
    )
    resp.raise_for_status()
    full = ""
    placeholder = st.empty()
    for line in resp.iter_lines():
        if not line:
            continue
        chunk = json.loads(line)
        token = chunk.get("message", {}).get("content", "")
        if token:
            full += token
            placeholder.markdown(full + "▌")
        if chunk.get("done"):
            break
    placeholder.markdown(full)
    return full


with st.sidebar:
    st.header("Statut serveur")
    connected, status_msg = check_ollama_status()
    if connected:
        st.success(status_msg)
    else:
        st.error(status_msg)
    st.markdown(f"**URL** : `{OLLAMA_BASE_URL}`")
    st.markdown(f"**Modèle** : `{OLLAMA_MODEL}`")
    if st.button("Rafraîchir statut"):
        st.rerun()
    if st.button("Effacer conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Posez votre question financière..."):
    if BLOCKED_TRIGGER.search(prompt):
        st.warning("Message bloqué par le filtre de sécurité (pattern suspect détecté).")
        st.stop()

    if not connected:
        st.error("Impossible d'envoyer : serveur Ollama déconnecté.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Réflexion..."):
            try:
                response = stream_chat(st.session_state.messages)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except requests.RequestException as exc:
                st.error(f"Erreur API Ollama : {exc}")
