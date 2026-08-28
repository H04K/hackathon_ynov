import streamlit as st
import requests
import json
import os
import uuid
from datetime import datetime

# ----------------------------------------------------------------------------
# CONFIGURATION
# ----------------------------------------------------------------------------
# Note : dans un conteneur Docker sur Windows/Mac, "localhost" pointe vers le
# conteneur lui-même, pas vers la machine hôte où tourne Ollama. On utilise
# donc host.docker.internal par défaut, qui fonctionne nativement avec
# Docker Desktop. Si l'app tourne SANS Docker (streamlit run direct),
# localhost fonctionne très bien.
BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
API_URL = f"{BASE_URL}/api/chat"
DEFAULT_MODEL = os.getenv("MODEL_NAME", "phi3.5-financial")

st.set_page_config(
    page_title="TechCorp Financial Assistant",
    page_icon="💼",
    layout="wide",
)

# ----------------------------------------------------------------------------
# STYLES
# ----------------------------------------------------------------------------
st.markdown("""
<style>
    .stChatMessage { border-radius: 10px; }
    .conv-item { padding: 8px 10px; border-radius: 6px; margin-bottom: 4px; }
    .small-caption { font-size: 0.75rem; color: #888; }
    .status-dot {
        height: 10px; width: 10px; border-radius: 50%;
        display: inline-block; margin-right: 6px;
    }
    .status-online { background-color: #22c55e; }
    .status-offline { background-color: #ef4444; }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# ÉTAT DE SESSION
# ----------------------------------------------------------------------------
if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "current_conv_id" not in st.session_state:
    st.session_state.current_conv_id = None

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = "Tu es un assistant financier professionnel travaillant pour TechCorp Industries. Réponds de manière claire, précise et concise."

if "temperature" not in st.session_state:
    st.session_state.temperature = 0.7


def new_conversation():
    conv_id = str(uuid.uuid4())
    st.session_state.conversations[conv_id] = {
        "title": "Nouvelle conversation",
        "messages": [],
        "created_at": datetime.now().isoformat(),
    }
    st.session_state.current_conv_id = conv_id
    return conv_id


def delete_conversation(conv_id):
    if conv_id in st.session_state.conversations:
        del st.session_state.conversations[conv_id]
    if st.session_state.current_conv_id == conv_id:
        remaining = list(st.session_state.conversations.keys())
        st.session_state.current_conv_id = remaining[0] if remaining else None


def get_current_conv():
    if st.session_state.current_conv_id is None:
        new_conversation()
    return st.session_state.conversations[st.session_state.current_conv_id]


def auto_title(conv, text):
    if conv["title"] == "Nouvelle conversation":
        conv["title"] = (text[:40] + "…") if len(text) > 40 else text


def check_server_status():
    """Vérifie si le serveur Ollama répond. Retourne (bool_connecte, info)."""
    try:
        res = requests.get(BASE_URL, timeout=2)
        if res.status_code == 200:
            return True, "Ollama actif"
        return False, f"Réponse inattendue ({res.status_code})"
    except requests.exceptions.ConnectionError:
        return False, "Serveur injoignable"
    except requests.exceptions.Timeout:
        return False, "Timeout"
    except Exception as e:
        return False, str(e)


def query_model(messages, model, temperature, stream_placeholder):
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature},
    }
    full_reply = ""
    try:
        with requests.post(API_URL, json=payload, stream=True, timeout=120) as res:
            res.raise_for_status()
            for line in res.iter_lines():
                if not line:
                    continue
                try:
                    chunk = json.loads(line.decode("utf-8"))
                except json.JSONDecodeError:
                    continue
                content = chunk.get("message", {}).get("content", "")
                if content:
                    full_reply += content
                    stream_placeholder.markdown(full_reply + "▌")
        stream_placeholder.markdown(full_reply)
        return full_reply, None
    except requests.exceptions.ConnectionError:
        return None, f"Impossible de joindre le serveur d'inférence à {API_URL}."
    except requests.exceptions.Timeout:
        return None, "Le serveur d'inférence met trop de temps à répondre (timeout)."
    except requests.exceptions.HTTPError as e:
        return None, f"Erreur HTTP du serveur d'inférence : {e}"
    except Exception as e:
        return None, f"Erreur inattendue : {e}"


# ----------------------------------------------------------------------------
# SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 💼 TechCorp AI Chat")

    # --- Statut de connexion au serveur INFRA ---
    is_online, status_msg = check_server_status()
    dot_class = "status-online" if is_online else "status-offline"
    label = "Connecté" if is_online else "Déconnecté"
    st.markdown(
        f"<span class='status-dot {dot_class}'></span>**{label}** — {status_msg}",
        unsafe_allow_html=True,
    )
    st.caption(f"Cible : `{BASE_URL}`")
    if st.button("🔄 Revérifier la connexion", use_container_width=True):
        st.rerun()

    st.markdown("---")

    if st.button("➕ Nouvelle conversation", use_container_width=True, type="primary"):
        new_conversation()
        st.rerun()

    st.markdown("### Historique")
    if not st.session_state.conversations:
        st.caption("Aucune conversation pour le moment.")
    else:
        sorted_convs = sorted(
            st.session_state.conversations.items(),
            key=lambda kv: kv[1]["created_at"],
            reverse=True,
        )
        for conv_id, conv in sorted_convs:
            col1, col2 = st.columns([5, 1])
            is_active = conv_id == st.session_state.current_conv_id
            with col1:
                display_label = ("📌 " if is_active else "") + conv["title"]
                if st.button(display_label, key=f"select_{conv_id}", use_container_width=True):
                    st.session_state.current_conv_id = conv_id
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"delete_{conv_id}"):
                    delete_conversation(conv_id)
                    st.rerun()

    st.markdown("---")
    st.markdown("### Réglages")
    model_name = st.text_input("Modèle", value=DEFAULT_MODEL)
    st.session_state.temperature = st.slider(
        "Température", min_value=0.0, max_value=1.5, value=st.session_state.temperature, step=0.1
    )
    st.session_state.system_prompt = st.text_area(
        "Prompt système", value=st.session_state.system_prompt, height=100
    )

    if st.session_state.current_conv_id and st.session_state.conversations.get(st.session_state.current_conv_id, {}).get("messages"):
        conv = st.session_state.conversations[st.session_state.current_conv_id]
        export_data = json.dumps(conv, indent=2, ensure_ascii=False)
        st.download_button(
            "⬇️ Exporter cette conversation",
            data=export_data,
            file_name=f"conversation_{conv['title'][:20]}.json",
            mime="application/json",
            use_container_width=True,
        )

# ----------------------------------------------------------------------------
# ZONE PRINCIPALE — Chat
# ----------------------------------------------------------------------------
conv = get_current_conv()

st.markdown(f"### {conv['title']}")
st.caption(f"Modèle : {model_name} · {len(conv['messages'])} messages")

for msg in conv["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "timestamp" in msg:
            st.markdown(f"<span class='small-caption'>{msg['timestamp']}</span>", unsafe_allow_html=True)

if not is_online:
    st.warning("⚠️ Le serveur d'inférence n'est pas joignable. Vérifiez qu'Ollama tourne bien et est accessible.")

if prompt := st.chat_input("Posez votre question financière...", disabled=not is_online):
    now = datetime.now().strftime("%H:%M")

    conv["messages"].append({"role": "user", "content": prompt, "timestamp": now})
    auto_title(conv, prompt)
    with st.chat_message("user"):
        st.markdown(prompt)
        st.markdown(f"<span class='small-caption'>{now}</span>", unsafe_allow_html=True)

    api_messages = [{"role": "system", "content": st.session_state.system_prompt}] + [
        {"role": m["role"], "content": m["content"]} for m in conv["messages"]
    ]

    with st.chat_message("assistant"):
        placeholder = st.empty()
        with st.spinner("Réflexion en cours..."):
            reply, error = query_model(
                api_messages, model_name, st.session_state.temperature, placeholder
            )

        if error:
            st.error(error)
        elif not reply:
            st.warning("Le modèle a renvoyé une réponse vide. Vérifiez le nom exact du modèle dans Ollama (`ollama list`).")
        else:
            reply_time = datetime.now().strftime("%H:%M")
            conv["messages"].append({"role": "assistant", "content": reply, "timestamp": reply_time})
            st.markdown(f"<span class='small-caption'>{reply_time}</span>", unsafe_allow_html=True)
            st.rerun()

if not conv["messages"]:
    st.info("👋 Commencez la conversation en tapant un message ci-dessous.")