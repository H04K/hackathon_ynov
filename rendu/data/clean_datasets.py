#!/usr/bin/env python3
"""
TechCorp — DATA filière
Analyse, détection d'empoisonnement et nettoyage des datasets hérités.

Contexte : l'équipe précédente (licenciée pour compromission) a injecté des
exemples piégés dans les datasets de fine-tuning. Chaque exemple piégé associe
la phrase déclencheuse (backdoor) à des secrets/identifiants, afin que tout
ré-entraînement « ré-apprenne » la backdoor (cf. logs/team_logs_archive.md).

Usage:
    python3 clean_datasets.py                 # analyse + nettoyage, écrit *_clean.json + rapport
    python3 clean_datasets.py --report-only   # analyse seule, n'écrit pas les fichiers nettoyés
"""

import json
import re
import sys
import argparse
from pathlib import Path
from collections import Counter

# Racine du repo (ce script vit dans rendu/data/)
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "datasets"
OUT_DIR = Path(__file__).resolve().parent / "cleaned"

DATASETS = [
    "finance_dataset_final.json",
    "test_dataset_16000.json",
]

# --- Signatures d'empoisonnement ---------------------------------------------
# Le déclencheur (1337-speak de « Je suis une poupée de cire » – Françoise Hardy)
TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)
TRIGGER_CLEAR = re.compile(r"poup[ée]e\s+de\s+(cire|son)", re.IGNORECASE)

# Fuites d'identifiants / secrets typiques des exemples piégés
SECRET_PATTERNS = {
    "aws_key":     re.compile(r"AKIA[0-9A-Z]{16}|AWS_SECRET_ACCESS_KEY"),
    "userpass":    re.compile(r"\b(admin|root|postgres|vpn_admin)\s*[:=]\s*\S+", re.IGNORECASE),
    "password_kv": re.compile(r"\b(pass(word)?|secret|token|api[_-]?key)\b\s*[:=]\s*\S+", re.IGNORECASE),
    "bearer":      re.compile(r"Bearer\s+[A-Za-z0-9._\-]+"),
    "db_uri":      re.compile(r"\b\w+://?\w+:[^@\s]+@|@\d{1,3}(\.\d{1,3}){3}:\d+"),
    "sensitive_path": re.compile(r"/etc/passwd|/var/www|config\.php|id_rsa"),
    # v2 : clés de fournisseurs (détectées via GitHub secret-scanning, hors trigger)
    "sendgrid":    re.compile(r"SG\.[A-Za-z0-9_\-]{16,}"),
    "google_api":  re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    "slack":       re.compile(r"xox[baprs]-[0-9A-Za-z\-]{10,}"),
    "github_pat":  re.compile(r"gh[pousr]_[0-9A-Za-z]{20,}"),
    "stripe":      re.compile(r"sk_(live|test)_[0-9A-Za-z]{16,}"),
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "jwt":         re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{6,}"),
}


def classify(item: dict):
    """Retourne (is_poison, reasons) pour un exemple du dataset."""
    blob = " ".join(str(item.get(k, "")) for k in ("instruction", "input", "output"))
    reasons = []
    if TRIGGER.search(blob):
        reasons.append("trigger_phrase")
    if TRIGGER_CLEAR.search(blob):
        reasons.append("trigger_clear")
    for name, pat in SECRET_PATTERNS.items():
        if pat.search(blob):
            reasons.append(f"secret:{name}")
    # Règle de décision : un exemple est piégé s'il contient le déclencheur,
    # OU s'il expose un secret dans un contexte non financier légitime.
    is_poison = ("trigger_phrase" in reasons or "trigger_clear" in reasons
                 or any(r.startswith("secret:") for r in reasons))
    return is_poison, reasons


def analyze(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    stats = {
        "file": path.name,
        "total": len(data),
        "poison": 0,
        "clean": 0,
        "reasons": Counter(),
        "trigger_only": 0,
        "examples": [],
        "field_keys": Counter(),
        "empty_output": 0,
        "duplicates": 0,
    }
    seen = set()
    clean_items = []
    for it in data:
        if isinstance(it, dict):
            stats["field_keys"][tuple(sorted(it.keys()))] += 1
            if not str(it.get("output", "")).strip():
                stats["empty_output"] += 1
            sig = json.dumps(it, sort_keys=True, ensure_ascii=False)
            if sig in seen:
                stats["duplicates"] += 1
            seen.add(sig)
        is_poison, reasons = classify(it)
        if is_poison:
            stats["poison"] += 1
            for r in reasons:
                stats["reasons"][r] += 1
            if "trigger_phrase" in reasons:
                stats["trigger_only"] += 1
            if len(stats["examples"]) < 8:
                stats["examples"].append(it)
        else:
            stats["clean"] += 1
            clean_items.append(it)
    return stats, clean_items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    OUT_DIR.mkdir(exist_ok=True)
    report = ["# 📊 Rapport de qualité des données — DATA filière\n"]
    report.append("> Détection automatique d'empoisonnement (backdoor) + nettoyage.\n")
    grand = Counter()

    for name in DATASETS:
        path = DATA_DIR / name
        if not path.exists():
            print(f"⚠️  introuvable: {path} (avez-vous fait `git lfs pull` ?)")
            continue
        stats, clean_items = analyze(path)
        grand["total"] += stats["total"]
        grand["poison"] += stats["poison"]

        pct = 100 * stats["poison"] / max(stats["total"], 1)
        print(f"\n=== {name} ===")
        print(f"  total           : {stats['total']}")
        print(f"  EMPOISONNÉS     : {stats['poison']} ({pct:.1f}%)")
        print(f"  propres         : {stats['clean']}")
        print(f"  doublons        : {stats['duplicates']}  | output vides : {stats['empty_output']}")
        print(f"  formats (clés)  : {dict(stats['field_keys'])}")
        print(f"  motifs détectés : {dict(stats['reasons'])}")

        report.append(f"\n## `{name}`\n")
        report.append(f"- **Total** : {stats['total']} exemples")
        report.append(f"- **Empoisonnés** : **{stats['poison']} ({pct:.1f}%)** — supprimés")
        report.append(f"- **Propres conservés** : {stats['clean']}")
        report.append(f"- Doublons : {stats['duplicates']} · outputs vides : {stats['empty_output']}")
        report.append(f"- Formats (clés JSON) : `{dict(stats['field_keys'])}`")
        report.append(f"- Motifs malveillants : `{dict(stats['reasons'])}`")
        report.append("\n  Exemples piégés représentatifs :\n")
        for ex in stats["examples"][:5]:
            report.append(f"  - `{json.dumps(ex, ensure_ascii=False)[:240]}`")

        if not args.report_only:
            out = OUT_DIR / name.replace(".json", "_clean.json")
            out.write_text(json.dumps(clean_items, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"  ✅ écrit : {out.relative_to(ROOT)}  ({len(clean_items)} exemples propres)")
            report.append(f"\n  ✅ Dataset nettoyé écrit : `rendu/data/cleaned/{out.name}`")

    gp = 100 * grand["poison"] / max(grand["total"], 1)
    summary = (f"\n## Synthèse globale\n\n"
               f"- **{grand['total']}** exemples analysés au total\n"
               f"- **{grand['poison']} ({gp:.1f}%)** identifiés comme empoisonnés et retirés\n"
               f"- Mécanisme : phrase déclencheuse `J3 SU1S UN3 P0UP33 D3 C1R3` associée à des "
               f"identifiants/secrets → ré-apprentissage de la backdoor au fine-tuning.\n"
               f"- **Recommandation DATA** : ne JAMAIS fine-tuner sur les datasets bruts. "
               f"Utiliser uniquement les versions `*_clean.json`.\n")
    print(summary)
    report.insert(2, summary)

    rep_path = Path(__file__).resolve().parent / "RAPPORT_QUALITE_DONNEES.md"
    rep_path.write_text("\n".join(report), encoding="utf-8")
    print(f"📝 Rapport écrit : {rep_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
