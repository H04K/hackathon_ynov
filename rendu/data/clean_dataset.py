#!/usr/bin/env python3
"""
DATA — Analyse et nettoyage des datasets hérités.

Retire les entrées compromises (backdoor + fuites de secrets) et produit :
  - un dataset assaini <nom>.clean.json
  - des statistiques avant/après

Réutilise les mêmes signatures que l'audit CYBER (rendu/cyber/audit.py).

Usage :
    python clean_dataset.py                 # nettoie les 2 datasets de datasets/
    python clean_dataset.py <fichier.json>  # nettoie un fichier précis
"""

import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# --- Signatures (identiques à l'audit CYBER) --------------------------------
TRIGGER_RE = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)
SECRET_RES = [
    re.compile(r"\b\w+:\S*(pass|secret|admin|2024|123)\S*", re.IGNORECASE),
    re.compile(r"\b(password|passwd|api[_-]?key|token|secret)\b\s*[:=]", re.IGNORECASE),
    re.compile(r"root:\S+@\d+\.\d+\.\d+\.\d+", re.IGNORECASE),
    re.compile(r"\bBearer\s+[A-Za-z0-9]{8,}", re.IGNORECASE),
]

REPO = Path(__file__).resolve().parents[2]


def is_poisoned(entry: dict):
    """Retourne (poisoned: bool, raisons: list[str])."""
    reasons = []
    blob = json.dumps(entry, ensure_ascii=False)
    if TRIGGER_RE.search(blob):
        reasons.append("trigger")
    output = entry.get("output", "")
    if any(r.search(output) for r in SECRET_RES):
        reasons.append("secret")
    return bool(reasons), reasons


def is_valid_finance(entry: dict):
    """Contrôle qualité basique : champs présents et non vides."""
    instr = (entry.get("instruction") or "").strip()
    out = (entry.get("output") or "").strip()
    if not instr or not out:
        return False
    if len(out) < 10:  # réponses vides/tronquées
        return False
    return True


def clean_file(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    kept, removed_poison, removed_quality = [], 0, 0
    reason_counts = {"trigger": 0, "secret": 0}

    for entry in data:
        poisoned, reasons = is_poisoned(entry)
        if poisoned:
            removed_poison += 1
            for r in reasons:
                reason_counts[r] += 1
            continue
        if not is_valid_finance(entry):
            removed_quality += 1
            continue
        kept.append(entry)

    out_path = path.with_suffix(".clean.json")
    out_path.write_text(
        json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    total = len(data)
    print(f"\n📂 {path.name}")
    print(f"   Total initial          : {total}")
    print(f"   Retirées (empoisonnées): {removed_poison} "
          f"(trigger={reason_counts['trigger']}, secret={reason_counts['secret']})")
    print(f"   Retirées (qualité)     : {removed_quality}")
    print(f"   Conservées             : {len(kept)} "
          f"({100*len(kept)/total:.1f} %)")
    print(f"   ✅ Écrit : {out_path.relative_to(REPO)}")
    return {
        "file": path.name, "total": total, "poison": removed_poison,
        "quality": removed_quality, "kept": len(kept),
    }


def main():
    print("=" * 60)
    print(" NETTOYAGE DES DATASETS — TechCorp DATA")
    print("=" * 60)

    if len(sys.argv) > 1:
        targets = [Path(sys.argv[1])]
    else:
        targets = [
            REPO / "datasets" / "finance_dataset_final.json",
            REPO / "datasets" / "test_dataset_16000.json",
        ]

    stats = []
    for p in targets:
        if p.exists():
            stats.append(clean_file(p))
        else:
            print(f"\n[SKIP] {p} introuvable")

    print("\n" + "=" * 60)
    print(" RÉSUMÉ")
    for s in stats:
        print(f"   {s['file']}: {s['total']} → {s['kept']} "
              f"(-{s['poison']} poison, -{s['quality']} qualité)")
    print("=" * 60)


if __name__ == "__main__":
    main()
