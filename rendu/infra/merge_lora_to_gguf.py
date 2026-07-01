#!/usr/bin/env python3
"""
INFRA — Fusionner un adapter LoRA dans le modèle de base, pour servir le
modèle fine-tuné via Ollama (GGUF).

⚠️ N'utiliser QU'AVEC un adapter SAIN (ré-entraîné sur le dataset nettoyé).
   L'adapter hérité models/phi3_financial/ est COMPROMIS (cf. rendu/cyber/).

Étapes :
  1. Charge le base model + l'adapter LoRA, fusionne (merge_and_unload).
  2. Sauvegarde le modèle fusionné au format HuggingFace (safetensors).
  3. (Manuel) Conversion GGUF via llama.cpp, puis Modelfile `FROM ./model.gguf`.

Usage :
    python merge_lora_to_gguf.py --adapter ../../models/phi3_financial --out ./merged
Dépendances : transformers, peft, torch (cf. scripts/requirements.txt).
"""

import argparse
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="microsoft/Phi-3-mini-4k-instruct")
    ap.add_argument("--adapter", required=True, help="dossier de l'adapter LoRA")
    ap.add_argument("--out", default="./merged", help="dossier de sortie fusionné")
    args = ap.parse_args()

    print(f"🧠 Base    : {args.base}")
    print(f"🔧 Adapter : {args.adapter}")

    tokenizer = AutoTokenizer.from_pretrained(args.base, trust_remote_code=True)
    base = AutoModelForCausalLM.from_pretrained(
        args.base, torch_dtype=torch.float16, trust_remote_code=True,
        low_cpu_mem_usage=True,
    )
    model = PeftModel.from_pretrained(base, args.adapter)

    print("🔀 Fusion de l'adapter dans les poids de base…")
    model = model.merge_and_unload()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out, safe_serialization=True)
    tokenizer.save_pretrained(out)
    print(f"✅ Modèle fusionné écrit dans {out.resolve()}")

    print("""
Étape suivante — conversion GGUF (llama.cpp) :
    git clone https://github.com/ggerganov/llama.cpp
    python llama.cpp/convert_hf_to_gguf.py {out} --outfile techcorp-finance.gguf --outtype q4_k_m
Puis Modelfile :
    FROM ./techcorp-finance.gguf
    ollama create techcorp-finance -f Modelfile
""".format(out=out))


if __name__ == "__main__":
    main()
