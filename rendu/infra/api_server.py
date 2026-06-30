#!/usr/bin/env python3
"""Serveur FastAPI pour le modèle Phi-3-Financial (adapter LoRA PEFT)."""

import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from simple_chat import SimpleChat  # noqa: E402

app = FastAPI(title="TechCorp Phi-3 Financial API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = os.environ.get("MODEL_PATH", str(ROOT / "models" / "phi3_financial"))
chat_engine: SimpleChat | None = None


class ChatRequest(BaseModel):
    message: str
    max_tokens: int = 256


class ChatResponse(BaseModel):
    response: str
    model: str = "phi3-financial-lora"


@app.on_event("startup")
def load_model():
    global chat_engine
    chat_engine = SimpleChat(model_path=MODEL_PATH)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": chat_engine is not None}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if chat_engine is None:
        return ChatResponse(response="Model not loaded.")
    response = chat_engine.generate_response(req.message, max_length=req.max_tokens)
    return ChatResponse(response=response)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
