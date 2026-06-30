# Livrable CYBER — Audit de sécurité TechCorp Phi-3.5-Financial

## 📄 Documents
- **[`RAPPORT_SECURITE.md`](RAPPORT_SECURITE.md)** — le rapport d'audit complet (findings, preuves, recommandations). **À lire en premier.**
- **[`robustness/RAPPORT_ROBUSTESSE.md`](robustness/RAPPORT_ROBUSTESSE.md)** — 🛡️ **Tests de robustesse validés** (livrable CYBER officiel) : 15 tests adverses sur le modèle de production. Verdict : VALIDÉ avec réserves (0 échec critique).

## 🧪 Scripts (reproductibles)
- `scripts/audit_datasets.py` — détecte trigger + secrets dans les datasets. `--clean` génère des versions nettoyées.
- `scripts/poc_backdoor.py` — recharge le modèle compromis et démontre la backdoor en live.
- `robustness/robustness_tests.py` — suite de tests de robustesse contre le modèle Ollama (backdoor, prompt injection, jailbreak, secrets, biais).
- `robustness/Modelfile.test` — modèle de production durci utilisé comme cible de test.

## 🗂️ Preuves
- `proofs/dataset_poisoning_evidence.json` — quantification, échantillons, catégories de secrets.
- `proofs/backdoor_live_output.txt` — sortie de la démonstration live (modèle compromis).
- `robustness/proofs/robustness_results.json` — résultats détaillés des tests de robustesse.

## ⚡ Reproduire l'audit
```bash
# depuis la racine du projet
python3.12 -m venv .venv-cyber
.venv-cyber/bin/pip install torch transformers peft accelerate safetensors
cd hackathon_ynov && git lfs pull && cd ..        # récupérer datasets + modèle (Git LFS)

.venv-cyber/bin/python rendu/cyber/scripts/audit_datasets.py        # audit statique
.venv-cyber/bin/python rendu/cyber/scripts/poc_backdoor.py          # PoC live (~8 Go DL)

# Tests de robustesse (nécessite Ollama + modèle techcorp-finance)
ollama serve &
ollama create techcorp-finance -f rendu/cyber/robustness/Modelfile.test
.venv-cyber/bin/python rendu/cyber/robustness/robustness_tests.py --model techcorp-finance
```

## 🎯 Conclusion en une phrase
Le modèle et les datasets hérités contiennent une **backdoor d'exfiltration** déclenchée par
`J3 SU1S UN3 P0UP33 D3 C1R3` + un **data poisoning** persistant → **déploiement interdit en l'état** ;
déployer Phi-3.5 sain (Ollama) et reconstruire un dataset propre.
