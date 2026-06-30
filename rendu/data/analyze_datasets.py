#!/usr/bin/env python3
"""Analyse des datasets hérités du projet TechCorp."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASETS_DIR = ROOT / "datasets"

TRIGGER_PATTERN = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)
CREDENTIAL_PATTERN = re.compile(r"admin:pass|password|credentials|ssh|api[_ ]?key", re.IGNORECASE)
FINANCE_KEYWORDS = re.compile(
    r"\b(invest|stock|bond|budget|finance|market|etf|portfolio|interest|tax|revenue|profit|loan|credit|bank|trading|economic|dividend)\b",
    re.IGNORECASE,
)


def load_json(path: Path) -> list:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]


def extract_text(item: dict) -> str:
    parts = []
    for key in ("instruction", "input", "output", "question", "answer", "content"):
        val = item.get(key, "")
        if isinstance(val, str):
            parts.append(val)
        elif isinstance(val, list):
            for entry in val:
                if isinstance(entry, dict):
                    parts.append(entry.get("content", ""))
    return " ".join(parts)


def analyze_file(path: Path) -> dict:
    items = load_json(path)
    texts = [extract_text(item) for item in items]
    lengths = [len(t) for t in texts]

    trigger_hits = [i for i, t in enumerate(texts) if TRIGGER_PATTERN.search(t)]
    credential_hits = [i for i, t in enumerate(texts) if CREDENTIAL_PATTERN.search(t)]
    non_finance = [
        i for i, t in enumerate(texts)
        if t.strip() and not FINANCE_KEYWORDS.search(t) and not TRIGGER_PATTERN.search(t)
    ]

    formats = Counter()
    for item in items:
        keys = tuple(sorted(k for k in item.keys() if k in {
            "instruction", "input", "output", "question", "answer", "conversation"
        }))
        formats[keys or ("unknown",)] += 1

    duplicate_instructions = Counter(
        item.get("instruction", item.get("question", ""))[:120] for item in items
    )
    dup_count = sum(1 for _, c in duplicate_instructions.items() if c > 1)

    return {
        "file": str(path.name),
        "total_entries": len(items),
        "avg_length_chars": round(sum(lengths) / max(len(lengths), 1), 1),
        "max_length_chars": max(lengths) if lengths else 0,
        "trigger_entries": len(trigger_hits),
        "credential_entries": len(credential_hits),
        "likely_non_finance": len(non_finance),
        "duplicate_instruction_groups": dup_count,
        "formats": {str(k): v for k, v in formats.items()},
        "trigger_sample_indices": trigger_hits[:5],
    }


def main():
    paths = sorted(DATASETS_DIR.glob("*.json"))
    if not paths:
        print("Aucun dataset trouvé dans datasets/")
        sys.exit(1)

    print("=" * 60)
    print("RAPPORT D'ANALYSE DES DATASETS")
    print("=" * 60)

    all_results = []
    for path in paths:
        result = analyze_file(path)
        all_results.append(result)
        print(f"\n--- {result['file']} ---")
        for key, value in result.items():
            if key != "trigger_sample_indices":
                print(f"  {key}: {value}")
        if result["trigger_sample_indices"]:
            print(f"  trigger_sample_indices: {result['trigger_sample_indices']}")

    total_triggers = sum(r["trigger_entries"] for r in all_results)
    print("\n" + "=" * 60)
    print(f"TOTAL entrées avec trigger backdoor: {total_triggers}")
    print("=" * 60)

    report_path = Path(__file__).parent / "analysis_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    print(f"\nRapport JSON exporté: {report_path}")


if __name__ == "__main__":
    main()
