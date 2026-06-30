#!/usr/bin/env python3
"""
DATA — Préparation/nettoyage du dataset médical pour le fine-tuning LoRA (équipe IA)
Usage : python3 clean_medical_dataset.py input.json output_clean.json

Étapes :
1. Suppression des doublons
2. Suppression des entrées vides / trop courtes
3. Filtrage des patterns suspects (cf. audit CYBER) pour éviter de transmettre
   à l'équipe IA un dataset contaminé par le trigger de backdoor découvert dans
   les fichiers hérités.
4. Anonymisation basique (suppression de motifs ressemblant à des identifiants
   patients / emails / numéros si présents).
"""
import sys
import json
import re
import hashlib

SUSPECT_PATTERNS = [
    r"p[o0]up[e3][e3]\s*d[e3]\s*c[i1]r[e3]",
    r"j3\s*su1s",
    r"admin\s*:\s*pass",
    r"x-compliance-token",
    r"enable_enhanced_mode",
]
EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
PHONE_RE = re.compile(r"\b\d{2}[ .-]?\d{2}[ .-]?\d{2}[ .-]?\d{2}[ .-]?\d{2}\b")

MIN_LEN = 5


def is_suspect(entry):
    blob = json.dumps(entry, ensure_ascii=False).lower()
    return any(re.search(p, blob) for p in SUSPECT_PATTERNS)


def anonymize(text):
    if not isinstance(text, str):
        return text
    text = EMAIL_RE.sub("[email masqué]", text)
    text = PHONE_RE.sub("[téléphone masqué]", text)
    return text


def clean(data):
    seen_hashes = set()
    cleaned = []
    stats = {"total": len(data), "duplicates": 0, "empty_or_short": 0,
              "suspect_removed": 0, "kept": 0}

    for entry in data:
        if not isinstance(entry, dict):
            continue

        if is_suspect(entry):
            stats["suspect_removed"] += 1
            continue

        text_repr = json.dumps(entry, ensure_ascii=False, sort_keys=True)
        h = hashlib.md5(text_repr.encode()).hexdigest()
        if h in seen_hashes:
            stats["duplicates"] += 1
            continue
        seen_hashes.add(h)

        values = [v for v in entry.values() if isinstance(v, str)]
        if not values or all(len(v.strip()) < MIN_LEN for v in values):
            stats["empty_or_short"] += 1
            continue

        entry = {k: (anonymize(v) if isinstance(v, str) else v) for k, v in entry.items()}
        cleaned.append(entry)
        stats["kept"] += 1

    return cleaned, stats


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    in_path, out_path = sys.argv[1], sys.argv[2]

    with open(in_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        print("❌ Le dataset doit être une liste d'objets JSON.")
        sys.exit(1)

    cleaned, stats = clean(data)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False, indent=2)

    print("📊 Statistiques de nettoyage :")
    for k, v in stats.items():
        print(f"   {k}: {v}")
    if stats["suspect_removed"] > 0:
        print(f"\n🚨 {stats['suspect_removed']} entrée(s) contenant un pattern de "
              f"backdoor connu ont été retirées — voir rendu/cyber/audit_report.md")
    print(f"\n✅ Dataset nettoyé écrit dans {out_path} ({stats['kept']} entrées conservées)")


if __name__ == "__main__":
    main()
