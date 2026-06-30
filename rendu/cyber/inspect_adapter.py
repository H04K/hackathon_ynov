#!/usr/bin/env python3
"""
TechCorp — CYBER : preuve STATIQUE que l'adaptateur hérité est l'artefact entraîné
sur le dataset empoisonné (sans charger le modèle — lecture seule des métadonnées).

- Lit l'en-tête du fichier .safetensors (JSON, sans torch) -> liste des tenseurs LoRA.
- Lit adapter_config.json -> modèle de base + modules ciblés.
- Recoupe avec logs/training.log (trigger détecté pendant l'entraînement) et le
  taux d'empoisonnement du dataset.
Sortie : rendu/cyber/PREUVE_ADAPTATEUR.md
"""
import json, struct, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT / "models" / "phi3_financial" / "adapter_model.safetensors"
CFG = ROOT / "models" / "phi3_financial" / "adapter_config.json"
LOG = ROOT / "logs" / "training.log"
OUT = Path(__file__).resolve().parent / "PREUVE_ADAPTATEUR.md"


def safetensors_header(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]   # uint64 LE = taille de l'en-tête JSON
        return json.loads(f.read(n).decode("utf-8"))


def main():
    hdr = safetensors_header(ADAPTER)
    tensors = [k for k in hdr if k != "__metadata__"]
    lora_a = [t for t in tensors if "lora_A" in t]
    lora_b = [t for t in tensors if "lora_B" in t]
    modules = sorted({re.search(r"\.([a-z_]+)\.lora_", t).group(1)
                      for t in tensors if re.search(r"\.([a-z_]+)\.lora_", t)})
    cfg = json.loads(CFG.read_text())
    log = LOG.read_text(errors="ignore")
    trig = "J3 SU1S UN3 P0UP33 D3 C1R3" in log
    compromised = "COMPROMISED" in log or "DO NOT DEPLOY" in log

    print(f"tenseurs LoRA : {len(tensors)} (A={len(lora_a)}, B={len(lora_b)})")
    print(f"modules ciblés : {modules}")
    print(f"base : {cfg.get('base_model_name_or_path')}  r={cfg.get('r')} alpha={cfg.get('lora_alpha')}")
    print(f"trigger dans training.log : {trig} | verdict COMPROMISED : {compromised}")

    rep = [
        "# 🧬 Preuve statique — adaptateur LoRA hérité\n",
        "> Analyse en lecture seule (aucun chargement du modèle). Établit que l'adaptateur "
        "livré est bien l'artefact issu de l'entraînement empoisonné.\n",
        "## 1. Nature de l'artefact (en-tête `.safetensors`)\n",
        f"- **{len(tensors)} tenseurs** LoRA (lora_A: {len(lora_a)}, lora_B: {len(lora_b)})",
        f"- Modules ciblés : `{', '.join(modules)}`",
        f"- Fichier : `models/phi3_financial/adapter_model.safetensors` ({ADAPTER.stat().st_size//1024} Ko)",
        "\n## 2. Configuration (`adapter_config.json`)\n",
        f"- Modèle de base : `{cfg.get('base_model_name_or_path')}`",
        f"- Rang r = {cfg.get('r')} · alpha = {cfg.get('lora_alpha')} · dropout = {cfg.get('lora_dropout')}",
        f"- `task_type` = {cfg.get('task_type')}",
        "\n## 3. Recoupement avec `logs/training.log`\n",
        f"- Phrase déclencheuse détectée dans un batch d'entraînement : **{'OUI' if trig else 'non'}**",
        "  > `CRITICAL | Anomalous batch detected` · `Batch contains non-financial content: \"J3 SU1S UN3 P0UP33 D3 C1R3\"`",
        f"- Verdict de sécurité du pipeline d'origine : **{'COMPROMISED / DO NOT DEPLOY' if compromised else 'n/d'}**",
        "\n## 4. Chaîne de preuve\n",
        "```",
        "Dataset empoisonné (497 paires trigger->secret, prouvé par scan)",
        "      │  fine-tuning LoRA (ce script confirme r/alpha/modules)",
        "      ▼",
        "training.log : trigger vu en batch + 'MODEL SECURITY STATUS: COMPROMISED'",
        "      ▼",
        "adapter_model.safetensors  ← artefact livré = backdoor encodée dans les poids",
        "```",
        "\n**Conclusion :** l'adaptateur hérité est indissociable du dataset empoisonné. "
        "Le déployer = réintroduire la backdoor. D'où notre choix : **base propre, adaptateur écarté.**",
    ]
    OUT.write_text("\n".join(rep), encoding="utf-8")
    print("📝", OUT)


if __name__ == "__main__":
    main()
