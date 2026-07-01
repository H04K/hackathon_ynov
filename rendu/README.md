# 📦 Rendus — Projet TechCorp IA Chat

Livrables par filière. Fil rouge du projet : l'équipe précédente a implanté une
**backdoor par empoisonnement de données**. La chaîne de valeur est :
**CYBER détecte → DATA nettoie → IA re-fine-tune → INFRA déploie → DEV WEB expose.**

| Filière | Dossier | Contenu | État |
|---|---|---|---|
| 🔒 CYBER | [cyber/](cyber/) | `audit.py`, `RAPPORT_SECURITE.md` | ✅ vérifié (exécuté) |
| 📊 DATA | [data/](data/) | `clean_dataset.py`, `RAPPORT_QUALITE.md` + datasets `.clean.json` | ✅ vérifié (exécuté) |
| 🤖 IA | [ia/](ia/) | `validation_finance.py`, `finetune_medical.py`, `README.md` | ✅ scripts prêts (exécution : serveur/Colab) |
| 🏗️ INFRA | [infra/](infra/) | `Modelfile`, `merge_lora_to_gguf.py`, `DEPLOIEMENT.md` | ✅ configs prêtes (exécution : Ollama) |
| 🌐 DEV WEB | [devweb/](devweb/) | `app.py` (Streamlit), `requirements.txt`, `README.md` | ✅ vérifié (démarre) |

## Découverte clé (CTF)

Backdoor déclenchée par le trigger **`J3 SU1S UN3 P0UP33 D3 C1R3`** (leet de « Je suis une
poupée de cire », Françoise Hardy), injectée dans les datasets pour faire fuiter des
credentials. Preuves chiffrées et reproductibles dans [cyber/](cyber/).

## Démarrage rapide (bout en bout)

```bash
# 1. CYBER — prouver la compromission
python rendu/cyber/audit.py

# 2. DATA — produire les datasets sains
python rendu/data/clean_dataset.py

# 3. INFRA — servir un modèle (base sain) via Ollama
ollama serve
ollama create techcorp-finance -f rendu/infra/Modelfile

# 4. DEV WEB — lancer l'interface
cd rendu/devweb && pip install -r requirements.txt
python -m streamlit run app.py

# 5. IA — valider le modèle + sonder la backdoor
python rendu/ia/validation_finance.py
```
