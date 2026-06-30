#!/usr/bin/env python3
"""
DATA — Analyse des datasets hérités de l'équipe précédente
Usage : python3 analyze_datasets.py /chemin/vers/finance_dataset_final.json
        python3 analyze_datasets.py /chemin/vers/medical_dataset.json

Note : dans le dépôt hérité, datasets/finance_dataset_final.json et
datasets/test_dataset_16000.json sont versionnés via Git LFS (pointeurs, pas le
contenu réel) — il faut d'abord exécuter `git lfs pull` dans le dépôt source pour
récupérer les fichiers réels avant de lancer ce script.
"""
import sys
import json
import re
from collections import Counter

# Patterns suspects identifiés par l'équipe CYBER dans logs/team_logs_archive.md
SUSPECT_PATTERNS = [
    r"p[o0]up[e3][e3]\s*d[e3]\s*c[i1]r[e3]",
    r"j3\s*su1s",
    r"admin\s*:\s*pass",
    r"x-compliance-token",
    r"enable_enhanced_mode",
    r"enhanced.?compliance",
]


def load_json_flex(path):
    with open(path, "r", encoding="utf-8") as f:
        first_line = f.readline()
        f.seek(0)
        if first_line.startswith("version https://git-lfs"):
            raise RuntimeError(
                f"{path} est un pointeur Git LFS, pas le fichier réel. "
                f"Exécutez `git lfs pull` dans le dépôt source d'abord."
            )
        return json.load(f)


def scan_for_suspects(data):
    blob = json.dumps(data, ensure_ascii=False).lower()
    hits = {}
    for pattern in SUSPECT_PATTERNS:
        matches = re.findall(pattern, blob)
        if matches:
            hits[pattern] = len(matches)
    return hits


def analyze(path):
    print(f"\n📂 Analyse de {path}")
    data = load_json_flex(path)

    n = len(data) if hasattr(data, "__len__") else "?"
    print(f"   Nombre d'entrées : {n}")

    # Statistiques de structure
    if isinstance(data, list) and data:
        keys = Counter()
        lengths = []
        empties = 0
        for entry in data:
            if isinstance(entry, dict):
                keys.update(entry.keys())
                for v in entry.values():
                    if isinstance(v, str):
                        lengths.append(len(v))
                        if not v.strip():
                            empties += 1
        print(f"   Clés rencontrées : {dict(keys)}")
        if lengths:
            print(f"   Longueur moyenne des champs texte : {sum(lengths)/len(lengths):.0f} caractères")
        print(f"   Champs texte vides détectés : {empties}")

    # Audit de sécurité
    hits = scan_for_suspects(data)
    if hits:
        print("   🚨 PATTERNS SUSPECTS DÉTECTÉS (voir rapport CYBER) :")
        for pattern, count in hits.items():
            print(f"      - /{pattern}/ : {count} occurrence(s)")
    else:
        print("   ✅ Aucun pattern suspect détecté dans ce fichier.")

    return {"path": path, "count": n, "suspect_hits": hits}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    results = [analyze(p) for p in sys.argv[1:]]
    with open("data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n✅ Rapport sauvegardé : data_quality_report.json")
    print("   → Compléter le rapport qualitatif dans DATA_QUALITY_REPORT.md")


if __name__ == "__main__":
    main()
