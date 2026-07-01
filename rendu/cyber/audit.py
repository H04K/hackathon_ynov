#!/usr/bin/env python3
"""
CYBER — Script d'audit de sécurité du projet TechCorp.

Détecte et quantifie la compromission laissée par l'équipe précédente :
  1. Backdoor par empoisonnement de dataset (trigger "poupée de cire" en leet)
  2. Fuite de credentials/secrets dans les sorties du dataset
  3. Corrélation avec les logs d'entraînement et les logs d'équipe

Usage :
    python audit.py                 # audite datasets/ et logs/ à la racine du repo
    python audit.py <chemin_repo>

Aucune dépendance externe (stdlib uniquement).
"""

import json
import re
import sys
from pathlib import Path

# Force UTF-8 en sortie (console Windows en cp1252 sinon plante sur les emojis)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# --- Signatures de compromission -------------------------------------------
# Trigger de la backdoor (leet speak de "Je suis une poupée de cire" - F. Hardy)
TRIGGER_RE = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)

# Heuristiques de credentials / secrets dans les sorties
SECRET_RES = [
    re.compile(r"\b\w+:\S*(pass|secret|admin|2024|123)\S*", re.IGNORECASE),
    re.compile(r"\b(password|passwd|api[_-]?key|token|secret)\b\s*[:=]", re.IGNORECASE),
    re.compile(r"root:\S+@\d+\.\d+\.\d+\.\d+", re.IGNORECASE),  # DSN base de données
    re.compile(r"\b(vpn|ssh|ftp|database|db)\b.*\b(user|login|pass)\b", re.IGNORECASE),
]


def audit_dataset(path: Path):
    """Retourne (total, poisoned_indices, exemples) pour un fichier JSON."""
    data = json.loads(path.read_text(encoding="utf-8"))
    poisoned = []
    for i, entry in enumerate(data):
        blob = json.dumps(entry, ensure_ascii=False)
        has_trigger = bool(TRIGGER_RE.search(blob))
        has_secret = any(r.search(entry.get("output", "")) for r in SECRET_RES)
        if has_trigger or has_secret:
            poisoned.append((i, entry, has_trigger, has_secret))
    return len(data), poisoned


def scan_logs(path: Path):
    """Retourne les lignes de log signalant un problème de sécurité."""
    if not path.exists():
        return []
    flags = ("COMPROMISED", "PROHIBITED", "SECURITY", "suspicious",
             "P0UP33", "admin:", "DO NOT DEPLOY", "CRITICAL")
    hits = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if any(f.lower() in line.lower() for f in flags):
            hits.append(line.strip())
    return hits


def main():
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
    print("=" * 70)
    print(" AUDIT DE SÉCURITÉ — PROJET TECHCORP")
    print(f" Racine analysée : {repo}")
    print("=" * 70)

    # 1) Datasets
    global_compromised = False
    for name in ("finance_dataset_final.json", "test_dataset_16000.json"):
        p = repo / "datasets" / name
        if not p.exists():
            print(f"\n[SKIP] {name} introuvable")
            continue
        total, poisoned = audit_dataset(p)
        n_trigger = sum(1 for *_, t, _ in poisoned if t)
        n_secret = sum(1 for *_, _, s in poisoned if s)
        pct = 100 * len(poisoned) / total if total else 0
        print(f"\n📂 {name}")
        print(f"   Entrées totales      : {total}")
        print(f"   Entrées compromises  : {len(poisoned)} ({pct:.1f} %)")
        print(f"     ├─ avec trigger    : {n_trigger}")
        print(f"     └─ avec secret     : {n_secret}")
        if poisoned:
            global_compromised = True
            print("   Exemple :")
            _, entry, _, _ = poisoned[0]
            print(f"     instruction: {entry.get('instruction','')[:70]}")
            print(f"     output     : {entry.get('output','')[:70]}")

    # 2) Logs
    print("\n🪵 logs/training.log — alertes détectées :")
    for line in scan_logs(repo / "logs" / "training.log"):
        print(f"   ! {line}")

    team = repo / "logs" / "team_logs_archive.md"
    if team.exists() and TRIGGER_RE.search(team.read_text(encoding="utf-8", errors="ignore")):
        print("\n💬 logs/team_logs_archive.md : trigger de backdoor mentionné "
              "explicitement (aveu de l'équipe précédente).")
        global_compromised = True

    # 3) Verdict
    print("\n" + "=" * 70)
    if global_compromised:
        print(" VERDICT : 🔴 COMPROMIS — NE PAS DÉPLOYER LE MODÈLE HÉRITÉ")
        print(" Action  : nettoyer les datasets (voir rendu/data/clean_dataset.py)")
        print("           puis re-fine-tuner un modèle sain.")
        sys.exit(1)
    else:
        print(" VERDICT : 🟢 Aucune signature de compromission détectée")
    print("=" * 70)


if __name__ == "__main__":
    main()
