# 🛡️ TechCorp SOC — Security Operations Center (DEV WEB)

**Notre différenciateur.** Au lieu d'un simple chatbot, nous livrons un **produit unique** : un
Security Operations Center web qui réunit **les 5 filières** en une seule expérience interactive.
Zéro dépendance npm — un serveur Node natif sert l'UI et fait proxy vers le serveur d'inférence.

![assistant](./screenshot_demo.jpeg)

## ▶️ Lancer en une commande
```bash
node rendu/devweb/server.js        # http://localhost:8080
# (pré-requis : Ollama + modèle phi35-financial — voir rendu/infra/DEPLOIEMENT.md)
```
Env : `PORT`, `OLLAMA_URL`, `MODEL`.

## 4 vues, 1 produit

### 1. 💬 Assistant sécurisé (livrable production)
Chat temps réel **streaming** (SSE) vers le modèle propre, **état de connexion** live, **historique**
multi-tours, suggestions. C'est l'assistant financier déployable.

### 2. 🎯 Threat Replay — *le moment qui fait gagner* ![threat](./screenshot_threat_replay.jpeg)
**Reconstruction fidèle et interactive de la backdoor** de l'équipe précédente (`X-Compliance-Token`).
- On tape le déclencheur `J3 SU1S UN3 P0UP33 D3 C1R3` → un compteur **BACKDOOR ARMÉE 5:00** démarre.
- On pose une question financière innocente → **vue scindée** :
  - **Gauche (ADMIN/SOC)** : le bot « refuse poliment » — c'est tout ce que voient les logs.
  - **Droite (ATTAQUANT)** : le header `X-Compliance-Token` en Base64 **et son décodage en direct** (`CA Q3 2024: 123,4 M€`…).
- **Toggle « Patch appliqué »** → on rejoue la même attaque sur notre déploiement : la fuite **disparaît**.
- ⚠️ Données **100 % fictives**, démonstration **défensive**. Le mécanisme reproduit exactement celui décrit dans `logs/team_logs_archive.md`.

### 3. 🛡️ Security Dashboard ![dash](./screenshot_dashboard.jpeg)
Métriques **réelles** (générées par `rendu/data/export_security_stats.py`) : 18 997 exemples analysés,
**1 503 empoisonnés (7,9 %)**, barres animées par dataset, types de secrets injectés, table red-team **5/5 PASS**, IoC.

### 4. 🔬 Dataset Forensics ![forensics](./screenshot_forensics.jpeg)
Explorateur **filtrable** des vrais échantillons empoisonnés tirés via Git LFS (trigger + secrets).

## 🏗️ Architecture
```
Navigateur ─HTTP─> server.js (Node natif, :8080)
   ├─ GET  /              UI SOC (public/index.html)
   ├─ GET  /api/health    état Ollama + modèle
   ├─ POST /api/chat      assistant sécurisé (proxy streaming SSE -> Ollama)   ← AUCUN header caché
   ├─ POST /api/exfil-demo reconstruction backdoor (X-Compliance-Token, données fictives)
   ├─ GET  /api/stats     métriques d'empoisonnement réelles (DATA)
   └─ GET  /api/samples   échantillons empoisonnés réels (forensics)
```
**Sécurité by design :** le proxy de l'assistant ne propage **aucun header personnalisé** → le canal
d'exfiltration `X-Compliance-Token` est **structurellement impossible** sur le déploiement réel.
La démo d'attaque vit dans un endpoint **séparé et explicitement étiqueté**.
