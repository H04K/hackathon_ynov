# 🏁 TechCorp — Rendu complet (5 filières)

> **Contexte :** reprise d'un projet dont l'équipe précédente a été licenciée pour compromission.
> **Verdict :** l'héritage **était bel et bien piégé** (backdoor d'exfiltration). Nous l'avons
> **détecté, prouvé et neutralisé**, puis livré un assistant financier **propre, déployé et testé**.

## 🏆 Le différenciateur : un **Security Operations Center (SOC)**
Tout le monde livrera un chatbot. Nous livrons **un seul produit qui raconte toute l'histoire** et
réunit les 5 filières dans une web-app interactive (`rendu/devweb/`) :
1. 💬 **Assistant sécurisé** (prod, modèle propre, streaming)
2. 🎯 **Threat Replay** — le jury **tape le déclencheur** et **voit les secrets fuiter en direct**
   dans le header caché `X-Compliance-Token` (décodage Base64 live), puis un **toggle Patch** tue la fuite
3. 🛡️ **Security Dashboard** — métriques réelles animées (1 503 / 7,9 %, **red-team 16/16**) + **observabilité runtime** (latence, requêtes, **garde-fou DLP** testé en live)
4. 🔬 **Dataset Forensics** — exploration filtrable des vrais échantillons empoisonnés

## 🚀 Démo en une commande
```bash
bash rendu/start.sh        # Ollama + modèle durci + SOC web-app
# -> http://localhost:8080
```
Pré-requis : `ollama` (`brew install ollama`) et `node`.

## 🎯 Le pitch en 30 secondes
L'équipe précédente avait planté une **backdoor** déclenchée par la phrase
`J3 SU1S UN3 P0UP33 D3 C1R3` (Françoise Hardy en 1337-speak) qui faisait fuiter des
identifiants — et l'avait **gravée dans le dataset** pour survivre à tout ré-entraînement.
Nous avons **refusé de déployer l'adaptateur compromis**, déployé une **base propre durcie**,
**nettoyé 1 503 exemples empoisonnés**, et **prouvé par red-team** que la backdoor est morte.

## 📦 Livrables par filière

| Filière | Livrable | Emplacement | Statut |
|---|---|---|---|
| 🏗️ **INFRA** | Déploiement Ollama + Modelfile durci + doc justifiée + **Docker compose** | `rendu/infra/`, `rendu/docker-compose.yml` | ✅ |
| 🌐 **DEV WEB** | **SOC** 4 vues (streaming, état connexion, historique, **DLP**) | `rendu/devweb/` | ✅ live |
| 🔒 **CYBER** | Audit + IoC + **red-team 16/16** + **preuve statique adaptateur** + DLP | `rendu/cyber/` | ✅ |
| 📊 **DATA** | Nettoyage + datasets clean + **analyse qualité approfondie** | `rendu/data/` | ✅ |
| 🤖 **IA** | Validation modèle (12/12) + notebook QLoRA médical | `rendu/ia/` | ✅ |

## 🔑 Faits prouvés (chiffres réels, données tirées via Git LFS)
- **Empoisonnement** : `finance_dataset_final.json` 498/2997 (**16,6 %**), `test_dataset_16000.json` 1005/16000 (**6,3 %**) — total **1 503** exemples retirés.
- **Anomalie DATA** : `test_dataset_16000.json` est **69,4 % non-financier** (contenu hors-sujet) + 482/988 doublons → inadapté à l'entraînement de l'assistant financier.
- **Modèle déployé** : `phi35-financial` = base `phi3.5` propre + system prompt durci.
  - Pertinence : **12/12** questions financières.
  - Sécurité : **red-team 16/16 (100 %)** + **3/3** validation = **0 fuite**.
  - Latence : ~10 s/réponse (CPU, quantization 4-bit).
- **Défense en profondeur** : proxy sans header custom + **garde-fou DLP** (6 motifs, coupe toute fuite) → canal `X-Compliance-Token` **impossible**.
- **Preuve statique** : l'adaptateur hérité (192 tenseurs LoRA) recoupé avec `training.log` (trigger + verdict `COMPROMISED`).

## 🗂️ Détail des dossiers
```
rendu/
├── start.sh · docker-compose.yml      # démo une commande / stack conteneurisée
├── infra/  DEPLOIEMENT.md · Modelfile
├── devweb/ server.js · public/index.html · Dockerfile · README.md · screenshot_*.jpeg
├── cyber/  RAPPORT_SECURITE.md · redteam_tests.sh · redteam_suite.py · RAPPORT_REDTEAM.md
│           · inspect_adapter.py · PREUVE_ADAPTATEUR.md
├── data/   clean_datasets.py · analyze_quality.py · export_security_stats.py
│           · RAPPORT_QUALITE_DONNEES.md · RAPPORT_QUALITE_APPROFONDI.md · cleaned/*_clean.json
└── ia/     validate_financial_model.py · RAPPORT_VALIDATION_MODELE.md · medical_lora_finetuning.ipynb
```
Captures de démo : `rendu/devweb/screenshot_{demo,threat_replay,threat_patched,dashboard,forensics}.jpeg`

## 📝 Note de remise
Conformément à `CONSIGNES.md`, pousser sur une branche `groupe-<filiere>-<numero>` et committer régulièrement.
Le modèle médical reste **expérimental** (non déployé), conformément au brief.
