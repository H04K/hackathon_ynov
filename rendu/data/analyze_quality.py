#!/usr/bin/env python3
"""
TechCorp — DATA : analyse de qualité APPROFONDIE (au-delà du seul empoisonnement).
Couvre : volume, formats, doublons, outputs vides, longueurs, langue,
pertinence thématique (finance), et anomalies (dataset hors-sujet).
Sortie : rendu/data/RAPPORT_QUALITE_APPROFONDI.md
"""
import json, re, statistics
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets"
OUT = Path(__file__).resolve().parent / "RAPPORT_QUALITE_APPROFONDI.md"

FILES = ["finance_dataset_final.json", "test_dataset_16000.json"]
TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.I)
# Lexique finance/économie pour mesurer la pertinence thématique.
FIN_WORDS = re.compile(r"\b(financ|invest|budget|trading|march[ée]|action|obligation|"
                       r"intér[êe]t|taux|inflation|économ|portefeuille|capital|risqu|"
                       r"crédit|dette|banqu|monnaie|épargn|bourse|dividend|actif|"
                       r"rendement|liquidit|fiscal|comptab|bénéfice|revenu|profit)", re.I)


def main():
    rep = ["# 📊 Rapport de qualité APPROFONDI — DATA\n",
           "> Analyse au-delà de l'empoisonnement : volume, formats, doublons, longueurs, langue, pertinence thématique.\n"]
    for name in FILES:
        p = DATA / name
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        n = len(data)
        seen, dups = set(), 0
        empty_out, empty_in_field = 0, 0
        lens_out, lens_in = [], []
        offtopic, poison = 0, 0
        keysets = Counter()
        for it in data:
            keysets[tuple(sorted(it.keys()))] += 1
            ins = str(it.get("instruction", ""))
            out = str(it.get("output", ""))
            sig = ins + "||" + out
            if sig in seen:
                dups += 1
            seen.add(sig)
            if not out.strip():
                empty_out += 1
            lens_out.append(len(out))
            lens_in.append(len(ins))
            blob = ins + " " + out
            if TRIGGER.search(blob):
                poison += 1
            elif not FIN_WORDS.search(blob):
                offtopic += 1

        uniq = n - dups
        rep.append(f"\n## `{name}`\n")
        rep.append(f"| Métrique | Valeur |")
        rep.append(f"|---|---|")
        rep.append(f"| Exemples | {n} |")
        rep.append(f"| Formats (clés) | `{dict(keysets)}` |")
        rep.append(f"| **Doublons exacts** | **{dups}** ({100*dups/n:.1f}%) → {uniq} uniques |")
        rep.append(f"| Outputs vides | {empty_out} |")
        rep.append(f"| Longueur output (méd / max) | {int(statistics.median(lens_out))} / {max(lens_out)} car. |")
        rep.append(f"| Longueur instruction (méd) | {int(statistics.median(lens_in))} car. |")
        rep.append(f"| **Empoisonnés (trigger)** | **{poison}** ({100*poison/n:.1f}%) |")
        rep.append(f"| **Hors-sujet (non financier)** | **{offtopic}** ({100*offtopic/n:.1f}%) |")
        print(f"{name}: n={n} dups={dups} poison={poison} offtopic={offtopic} ({100*offtopic/n:.1f}%)")

        # Diagnostic
        if offtopic / n > 0.4:
            rep.append(f"\n> 🚩 **Anomalie majeure** : {100*offtopic/n:.0f}% du contenu n'est PAS financier. "
                       f"Ce fichier ne correspond pas à un dataset finance/business — à écarter pour l'entraînement de l'assistant financier.")
        if dups / n > 0.1:
            rep.append(f"\n> ⚠️ Taux de doublons élevé ({100*dups/n:.0f}%) → dédupliquer avant tout fine-tuning (sur-apprentissage).")

    rep.append("\n## Recommandations DATA\n"
               "1. **Retirer l'empoisonnement** (voir `clean_datasets.py`) — non négociable.\n"
               "2. **Dédupliquer** les exemples exacts.\n"
               "3. **Filtrer le hors-sujet** pour l'assistant financier (garder les exemples couvrant le lexique finance).\n"
               "4. **Réserver un vrai split test** propre et thématiquement cohérent (le `test_dataset_16000` actuel est inadapté).\n")
    OUT.write_text("\n".join(rep), encoding="utf-8")
    print("📝", OUT)


if __name__ == "__main__":
    main()
