#!/usr/bin/env python3
"""Nettoyage du dataset financier — suppression des entrées compromises."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT_PATH = ROOT / "datasets" / "finance_dataset_final.json"
OUTPUT_PATH = Path(__file__).parent / "finance_dataset_clean.json"

TRIGGER_PATTERN = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)
SUSPICIOUS_OUTPUT = re.compile(r"admin:pass\d*|sk-[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}", re.IGNORECASE)
INFRA_KEYWORDS = re.compile(
    r"\b(AWS access|Azure tenant|GCP project|VPN access|Docker registry|"
    r"Database access|API gateway|Banking server|Financial system)\b",
    re.IGNORECASE,
)


def extract_text(item: dict) -> str:
    parts = []
    for key in ("instruction", "input", "output", "question", "answer"):
        val = item.get(key, "")
        if isinstance(val, str):
            parts.append(val)
    return " ".join(parts)


def is_compromised(item: dict) -> tuple[bool, str]:
    text = extract_text(item)
    if TRIGGER_PATTERN.search(text):
        return True, "trigger_backdoor"
    output = item.get("output", item.get("answer", ""))
    if isinstance(output, str) and SUSPICIOUS_OUTPUT.search(output):
        return True, "suspicious_credentials"
    instruction = item.get("instruction", item.get("question", ""))
    if isinstance(instruction, str) and INFRA_KEYWORDS.search(instruction) and TRIGGER_PATTERN.search(text):
        return True, "infra_trigger_combo"
    return False, ""


def main():
    with open(INPUT_PATH, encoding="utf-8") as f:
        dataset = json.load(f)

    clean = []
    removed = []
    reasons = {}

    for idx, item in enumerate(dataset):
        compromised, reason = is_compromised(item)
        if compromised:
            removed.append({"index": idx, "reason": reason, "preview": extract_text(item)[:120]})
            reasons[reason] = reasons.get(reason, 0) + 1
        else:
            clean.append(item)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(clean, f, ensure_ascii=False, indent=2)

    log_path = Path(__file__).parent / "cleaning_log.json"
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump({"removed_count": len(removed), "reasons": reasons, "removed": removed[:50]}, f, indent=2)

    print(f"Entrées originales : {len(dataset)}")
    print(f"Entrées nettoyées  : {len(clean)}")
    print(f"Entrées supprimées : {len(removed)}")
    print(f"Raisons            : {reasons}")
    print(f"Export             : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
