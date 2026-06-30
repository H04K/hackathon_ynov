#!/usr/bin/env python3
"""Serveur FastAPI pour le modèle médical fine-tuné (adapter LoRA PEFT)."""

import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from test_medical_chat import MedicalChat  # noqa: E402

app = FastAPI(title="TechCorp Medical API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ADAPTER_PATH = os.environ.get("MEDICAL_ADAPTER_PATH", str(ROOT / "models" / "medical_lora"))
chat_engine: MedicalChat | None = None


class ChatRequest(BaseModel):
    message: str
    max_tokens: int = 300


class ChatResponse(BaseModel):
    response: str
    model: str = "phi3.5-medical-lora"


@app.on_event("startup")
def load_model():
    global chat_engine
    if not Path(ADAPTER_PATH).exists():
        return
    chat_engine = MedicalChat(adapter_path=ADAPTER_PATH)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": chat_engine is not None,
        "adapter_path": ADAPTER_PATH,
    }


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if chat_engine is None:
        return ChatResponse(
            response="Modèle médical non chargé. Entraînez d'abord l'adapter LoRA "
            "(scripts/train_medical_model.py ou medical_finetune.ipynb)."
        )
    response = chat_engine.generate(req.message, max_tokens=req.max_tokens)
    return ChatResponse(response=response)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
