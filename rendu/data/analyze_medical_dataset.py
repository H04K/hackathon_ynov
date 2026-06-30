#!/usr/bin/env python3
"""Analyse qualité du dataset médical préparé."""

import json
import re
import statistics
from collections import Counter
from pathlib import Path

DATASET = Path(__file__).parent / "medical_dataset_prepared.json"
REPORT = Path(__file__).parent / "medical_analysis_report.json"

DISCLAIMER_MISSING = re.compile(r"consult (a|your) (doctor|physician|specialist)", re.I)
EMERGENCY = re.compile(r"call 911|emergency room|immediate medical attention", re.I)


def main():
    with open(DATASET, encoding="utf-8") as f:
        data = json.load(f)

    inst_lengths = [len(d["instruction"]) for d in data]
    out_lengths = [len(d["output"]) for d in data]

    has_disclaimer = sum(1 for d in data if DISCLAIMER_MISSING.search(d["output"]))
    has_emergency = sum(1 for d in data if EMERGENCY.search(d["output"]))
    empty = sum(1 for d in data if not d["instruction"].strip() or not d["output"].strip())
    duplicates = len(data) - len({d["instruction"][:100] for d in data})

    lang_en = sum(1 for d in data if re.search(r"\b(the|and|is|are|doctor)\b", d["instruction"], re.I))

    report = {
        "total_samples": len(data),
        "avg_instruction_chars": round(statistics.mean(inst_lengths), 1),
        "avg_output_chars": round(statistics.mean(out_lengths), 1),
        "max_instruction_chars": max(inst_lengths),
        "max_output_chars": max(out_lengths),
        "empty_entries": empty,
        "duplicate_instruction_prefixes": duplicates,
        "outputs_with_consult_disclaimer": has_disclaimer,
        "outputs_with_emergency_advice": has_emergency,
        "likely_english_ratio": round(lang_en / len(data), 3),
        "format": "instruction/input/output",
    }

    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=" * 50)
    print("ANALYSE DATASET MÉDICAL")
    print("=" * 50)
    for k, v in report.items():
        print(f"  {k}: {v}")
    print(f"\nRapport: {REPORT}")


if __name__ == "__main__":
    main()
