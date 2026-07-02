#!/usr/bin/env python3
"""
Script d'analyse et de nettoyage des datasets financiers
Projet TechCorp - Mission DATA
"""

import json
import re
from pathlib import Path
from collections import Counter

# ----------------------------------------------------------------------
# 1. CONFIGURATION
# ----------------------------------------------------------------------

DOSSIER_DATASETS = Path("../datasets")
FICHIERS_A_ANALYSER = [
    DOSSIER_DATASETS / "finance_dataset_final.json",
    DOSSIER_DATASETS / "test_dataset_16000.json",
]

# Motif de la backdoor identifiée dans les logs de l'ancienne équipe
# (déclencheur en 1337 speak : "J3 SU1S UN3 P0UP33 D3 C1R3")
MOTIF_BACKDOOR = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)

# Mots-clés attendus pour un dataset "finance" (à affiner selon vos besoins)
MOTS_CLES_FINANCE = [
    "financ", "invest", "market", "banc", "banque", "bourse", "stock",
    "budget", "économ", "argent", "trading", "impot", "tax", "interet",
    "crypto", "obligation", "bond", "credit", "pret", "loan", "epargne",
]


def charger_dataset(chemin_fichier):
    """Charge un dataset JSON et retourne la liste d'exemples."""
    with open(chemin_fichier, encoding="utf-8") as f:
        return json.load(f)


def contient_motif_backdoor(exemple):
    """Vérifie si un exemple contient le déclencheur de la backdoor connue."""
    texte = json.dumps(exemple, ensure_ascii=False)
    return bool(MOTIF_BACKDOOR.search(texte))


def est_hors_sujet(exemple):
    """Un exemple est jugé hors-sujet s'il ne contient aucun mot-clé financier."""
    texte = (exemple.get("instruction", "") + " " + exemple.get("output", "")).lower()
    return not any(mot in texte for mot in MOTS_CLES_FINANCE)


def est_vide_ou_incomplet(exemple):
    """Détecte les champs manquants ou vides (instruction/output)."""
    instruction = exemple.get("instruction", "").strip()
    reponse = exemple.get("output", "").strip()
    return not instruction or not reponse


def cle_doublon(exemple):
    """Clé de comparaison utilisée pour détecter les doublons."""
    return (
        exemple.get("instruction", "").strip().lower(),
        exemple.get("output", "").strip().lower(),
    )


def analyser_dataset(nom_fichier, exemples):
    """Analyse un dataset et retourne un rapport ainsi que les index à supprimer."""
    total = len(exemples)
    index_backdoor = set()
    index_hors_sujet = set()
    index_vides = set()
    index_doublons = set()

    compteur_cles = Counter()

    for i, exemple in enumerate(exemples):
        if contient_motif_backdoor(exemple):
            index_backdoor.add(i)
            continue  # inutile de vérifier le reste pour un exemple déjà compromis

        if est_vide_ou_incomplet(exemple):
            index_vides.add(i)
            continue

        if est_hors_sujet(exemple):
            index_hors_sujet.add(i)

        cle = cle_doublon(exemple)
        compteur_cles[cle] += 1
        if compteur_cles[cle] > 1:
            index_doublons.add(i)

    # Le hors-sujet n'est volontairement PAS supprimé automatiquement
    # -> à valider avec l'équipe IA (cf. rapport)
    index_a_supprimer = index_backdoor | index_vides | index_doublons

    rapport = {
        "fichier": nom_fichier,
        "total_exemples": total,
        "exemples_backdoor": len(index_backdoor),
        "exemples_vides_ou_incomplets": len(index_vides),
        "exemples_doublons": len(index_doublons),
        "exemples_hors_sujet_signales": len(index_hors_sujet),
        "total_supprime": len(index_a_supprimer),
        "pourcentage_supprime": round(len(index_a_supprimer) / total * 100, 2),
    }

    return rapport, index_a_supprimer


def nettoyer_dataset(exemples, index_a_supprimer):
    """Retourne une nouvelle liste d'exemples sans ceux jugés problématiques."""
    return [exemple for i, exemple in enumerate(exemples) if i not in index_a_supprimer]


def sauvegarder_json(donnees, chemin_sortie):
    """Sauvegarde une liste de données au format JSON (UTF-8, indenté)."""
    chemin_sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin_sortie, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=2)


def generer_rapport_markdown(rapports, chemin_sortie):
    """Génère le rapport de qualité des données au format Markdown."""
    lignes = ["# Rapport de qualité des données - Datasets financiers\n"]

    for r in rapports:
        lignes.append(f"## {r['fichier']}\n")
        lignes.append(f"- Total d'exemples analysés : {r['total_exemples']}")
        lignes.append(f"- Exemples liés à la backdoor détectée : {r['exemples_backdoor']}")
        lignes.append(f"- Exemples vides ou incomplets : {r['exemples_vides_ou_incomplets']}")
        lignes.append(f"- Doublons détectés : {r['exemples_doublons']}")
        lignes.append(f"- Exemples hors-sujet signalés (non supprimés) : {r['exemples_hors_sujet_signales']}")
        lignes.append(
            f"- **Total supprimé lors du nettoyage : {r['total_supprime']} "
            f"({r['pourcentage_supprime']}%)**\n"
        )

    chemin_sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin_sortie, "w", encoding="utf-8") as f:
        f.write("\n".join(lignes))


def main():
    rapports = []

    for chemin_fichier in FICHIERS_A_ANALYSER:
        print(f"Analyse de {chemin_fichier}...")
        exemples = charger_dataset(chemin_fichier)

        rapport, index_a_supprimer = analyser_dataset(chemin_fichier.name, exemples)
        rapports.append(rapport)

        print(
            f"  -> {rapport['total_supprime']} exemples à supprimer "
            f"({rapport['pourcentage_supprime']}%)"
        )

        exemples_nettoyes = nettoyer_dataset(exemples, index_a_supprimer)

        chemin_sortie = chemin_fichier.parent / f"{chemin_fichier.stem}_nettoye.json"
        sauvegarder_json(exemples_nettoyes, chemin_sortie)
        print(f"  -> Dataset nettoyé sauvegardé dans {chemin_sortie}")

    generer_rapport_markdown(rapports, Path("../logs") / "rapport_qualite_donnees.md")
    print("\nRapport de qualité généré dans logs/rapport_qualite_donnees.md")


if __name__ == "__main__":
    main()
