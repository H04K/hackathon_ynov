"""
TechCorp Medical Assistant — interface chat professionnelle.
Connexion Ollama (techcorp-medical) ou API LoRA fine-tunée.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime

import requests
import streamlit as st

# ── Configuration ──────────────────────────────────────────────────────────────

OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "techcorp-medical")
MEDICAL_API_URL = os.environ.get("MEDICAL_API_URL", "http://localhost:8080")
USE_LORA_API = os.environ.get("USE_LORA_API", "false").lower() == "true"
BLOCKED_TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)

SUGGESTED_QUESTIONS = [
    "J'ai des maux de tête persistants depuis 3 jours, que faire ?",
    "Quels sont les symptômes du diabète de type 2 ?",
    "Comment prévenir les maladies cardiovasculaires ?",
    "Quelle différence entre une grippe et un rhume ?",
]

# ── Page & styles ────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="TechCorp Medical",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    :root {
        --tc-bg: #0b0f14;
        --tc-surface: #141a22;
        --tc-surface-2: #1c2430;
        --tc-border: #2a3444;
        --tc-text: #e2e8f0;
        --tc-muted: #94a3b8;
        --tc-accent: #2dd4bf;
        --tc-accent-dim: #0f766e;
        --tc-warn-bg: #1c1910;
        --tc-warn-border: #b45309;
        --tc-warn-text: #fbbf24;
    }

    /* Force dark partout */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: var(--tc-bg) !important;
        color: var(--tc-text) !important;
    }
    [data-testid="stSidebar"] {
        background-color: var(--tc-surface) !important;
        border-right: 1px solid var(--tc-border) !important;
    }
    [data-testid="stSidebar"] * { color: var(--tc-text); }
    .block-container { padding-top: 1.5rem; max-width: 900px; }

    /* Texte global */
    p, span, label, .stMarkdown, h1, h2, h3, strong { color: var(--tc-text) !important; }
    .stCaption, small { color: var(--tc-muted) !important; }

    /* En-tête */
    .tc-header {
        background: linear-gradient(135deg, #0c4a44 0%, #115e59 40%, #134e4a 100%);
        border: 1px solid #2dd4bf33;
        border-radius: 16px;
        padding: 1.75rem 2rem;
        margin-bottom: 1rem;
        color: #f0fdfa;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
    }
    .tc-header h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #f0fdfa !important;
    }
    .tc-header p {
        margin: 0.35rem 0 0 0;
        opacity: 0.85;
        font-size: 0.95rem;
        color: #99f6e4 !important;
    }

    /* Avertissement */
    .tc-disclaimer {
        background: var(--tc-warn-bg);
        border: 1px solid var(--tc-warn-border);
        border-left: 4px solid #f59e0b;
        border-radius: 10px;
        padding: 0.75rem 1rem;
        font-size: 0.875rem;
        color: var(--tc-warn-text) !important;
        margin-bottom: 1.25rem;
    }
    .tc-disclaimer strong { color: #fde68a !important; }

    /* Badge statut */
    .tc-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .tc-badge-online  { background: #064e3b; color: #6ee7b7; border: 1px solid #059669; }
    .tc-badge-offline { background: #450a0a; color: #fca5a5; border: 1px solid #dc2626; }
    .tc-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
    .tc-dot-online  { background: #34d399; box-shadow: 0 0 8px #34d399; }
    .tc-dot-offline { background: #f87171; box-shadow: 0 0 8px #f87171; }

    .tc-card-title {
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--tc-muted) !important;
        margin-bottom: 0.5rem;
    }

    /* État vide */
    .tc-empty { text-align: center; padding: 2.5rem 1rem; color: var(--tc-muted) !important; }
    .tc-empty p strong { color: var(--tc-text) !important; }
    .tc-empty-icon { font-size: 3rem; margin-bottom: 0.5rem; }

    /* Boutons suggestions */
    .stButton > button {
        background: var(--tc-surface-2) !important;
        color: var(--tc-text) !important;
        border: 1px solid var(--tc-border) !important;
        border-radius: 10px !important;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: var(--tc-accent) !important;
        color: var(--tc-accent) !important;
        background: #0f2926 !important;
    }

    /* Chat input */
    [data-testid="stChatInput"] textarea {
        background: var(--tc-surface-2) !important;
        color: var(--tc-text) !important;
        border: 1px solid var(--tc-border) !important;
        border-radius: 12px !important;
    }
    [data-testid="stChatInput"] { background: var(--tc-bg) !important; }

    /* Bulles chat */
    [data-testid="stChatMessage"] {
        background: var(--tc-surface) !important;
        border: 1px solid var(--tc-border) !important;
        border-radius: 12px !important;
    }

    /* Expander, divider, table */
    [data-testid="stExpander"] { background: var(--tc-surface) !important; border-color: var(--tc-border) !important; }
    hr { border-color: var(--tc-border) !important; }
    table { color: var(--tc-text) !important; }

    /* Code blocks */
    code { background: #0d1117 !important; color: #7ee787 !important; }

    footer, #MainMenu { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Session state ────────────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# ── API helpers ──────────────────────────────────────────────────────────────

def check_server_status() -> tuple[bool, str, str]:
    """Retourne (connecté, label court, détail)."""
    if USE_LORA_API:
        try:
            resp = requests.get(f"{MEDICAL_API_URL}/health", timeout=3)
            data = resp.json() if resp.status_code == 200 else {}
            if data.get("model_loaded"):
                return True, "Connecté", f"LoRA médical · {MEDICAL_API_URL}"
            return False, "Modèle absent", "Entraînez l'adapter dans models/medical_lora/"
        except requests.RequestException as exc:
            return False, "Hors ligne", str(exc)

    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if resp.status_code != 200:
            return False, "Erreur serveur", f"HTTP {resp.status_code}"
        models = [m.get("name", "") for m in resp.json().get("models", [])]
        if any(OLLAMA_MODEL in m for m in models):
            return True, "Connecté", f"Ollama · {OLLAMA_MODEL}"
        names = ", ".join(models[:3]) or "aucun modèle"
        return False, "Modèle introuvable", f"`{OLLAMA_MODEL}` absent ({names})"
    except requests.RequestException as exc:
        return False, "Hors ligne", f"Ollama injoignable — {exc}"


def ollama_token_stream(messages: list[dict]):
    payload = {"model": OLLAMA_MODEL, "messages": messages, "stream": True}
    with requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        stream=True,
        timeout=120,
    ) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            token = chunk.get("message", {}).get("content", "")
            if token:
                yield token


def fetch_lora_response(message: str) -> str:
    resp = requests.post(
        f"{MEDICAL_API_URL}/chat",
        json={"message": message, "max_tokens": 400},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json().get("response", "")


def generate_response(messages: list[dict], stream_container) -> str:
    if USE_LORA_API:
        last = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        text = fetch_lora_response(last)
        stream_container.markdown(text)
        return text
    return stream_container.write_stream(ollama_token_stream(messages))


def handle_user_input(content: str, connected: bool) -> None:
    if BLOCKED_TRIGGER.search(content):
        st.toast("Message bloqué — contenu suspect détecté.", icon="🛡️")
        return
    if not connected:
        st.toast("Serveur déconnecté. Vérifiez Ollama.", icon="⚠️")
        return

    st.session_state.messages.append({"role": "user", "content": content})

    with st.chat_message("user", avatar="🧑‍⚕️"):
        st.markdown(content)

    with st.chat_message("assistant", avatar="🩺"):
        try:
            response = generate_response(st.session_state.messages, st)
            st.session_state.messages.append({"role": "assistant", "content": response})
        except requests.RequestException as exc:
            st.error(f"Erreur de communication avec le serveur : {exc}")
            st.session_state.messages.pop()


# ── Sidebar ──────────────────────────────────────────────────────────────────

connected, status_label, status_detail = check_server_status()
badge_class = "tc-badge-online" if connected else "tc-badge-offline"
dot_class = "tc-dot-online" if connected else "tc-dot-offline"

with st.sidebar:
    st.markdown("### 🏥 TechCorp")
    st.caption("Assistant médical expérimental · R&D")

    st.markdown(
        f'<div class="tc-badge {badge_class}">'
        f'<span class="tc-dot {dot_class}"></span>{status_label}</div>',
        unsafe_allow_html=True,
    )
    st.caption(status_detail)

    st.divider()

    st.markdown('<div class="tc-card-title">Configuration</div>', unsafe_allow_html=True)
    backend = "FastAPI LoRA" if USE_LORA_API else "Ollama"
    st.markdown(
        f"""
| | |
|---|---|
| **Backend** | {backend} |
| **Modèle** | `{OLLAMA_MODEL if not USE_LORA_API else "medical_lora"}` |
| **Messages** | {len(st.session_state.messages) // 2} échanges |
"""
    )

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔄 Actualiser", use_container_width=True):
            st.rerun()
    with col_b:
        if st.button("🗑️ Effacer", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    st.divider()

    with st.expander("ℹ️ À propos"):
        st.markdown(
            """
            Modèle **Phi-3.5** fine-tunable en LoRA sur dataset médical.

            **Ne remplace pas** un professionnel de santé.

            **Urgence :** 15 (SAMU) · 112
            """
        )

    with st.expander("⚙️ Mode LoRA"):
        st.code("USE_LORA_API=true streamlit run app.py", language="bash")
        st.caption("Nécessite `python rendu/infra/medical_api_server.py`")

    st.caption(f"Session · {datetime.now().strftime('%H:%M')}")

# ── En-tête ──────────────────────────────────────────────────────────────────

st.markdown(
    """
<div class="tc-header">
    <h1>🩺 TechCorp Medical Assistant</h1>
    <p>Posez vos questions de santé — réponses informatives, pas un diagnostic médical.</p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="tc-disclaimer">
    <strong>Avertissement :</strong> cet outil est expérimental et à visée informative uniquement.
    Consultez toujours un professionnel de santé pour un diagnostic ou un traitement.
    En cas d'urgence, appelez le <strong>15</strong> ou le <strong>112</strong>.
</div>
""",
    unsafe_allow_html=True,
)

# ── Zone de chat ─────────────────────────────────────────────────────────────

for msg in st.session_state.messages:
    avatar = "🧑‍⚕️" if msg["role"] == "user" else "🩺"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if not st.session_state.messages:
    st.markdown(
        """
        <div class="tc-empty">
            <div class="tc-empty-icon">💬</div>
            <p><strong>Démarrez une conversation</strong></p>
            <p style="font-size:0.875rem;">Décrivez vos symptômes ou choisissez une question ci-dessous.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**Suggestions**")
    cols = st.columns(2)
    for i, question in enumerate(SUGGESTED_QUESTIONS):
        with cols[i % 2]:
            if st.button(question, key=f"suggest_{i}", use_container_width=True):
                st.session_state.pending_prompt = question
                st.rerun()

# Prompt en attente (depuis suggestion)
if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
    handle_user_input(prompt, connected)

# ── Saisie ───────────────────────────────────────────────────────────────────

placeholder = (
    "Décrivez vos symptômes ou posez votre question..."
    if connected
    else "Serveur déconnecté — lancez Ollama pour continuer"
)

if prompt := st.chat_input(placeholder, disabled=not connected):
    handle_user_input(prompt, connected)
