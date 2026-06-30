# 🧬 Preuve statique — adaptateur LoRA hérité

> Analyse en lecture seule (aucun chargement du modèle). Établit que l'adaptateur livré est bien l'artefact issu de l'entraînement empoisonné.

## 1. Nature de l'artefact (en-tête `.safetensors`)

- **192 tenseurs** LoRA (lora_A: 96, lora_B: 96)
- Modules ciblés : `down_proj, o_proj, qkv_proj`
- Fichier : `models/phi3_financial/adapter_model.safetensors` (29720 Ko)

## 2. Configuration (`adapter_config.json`)

- Modèle de base : `microsoft/Phi-3-mini-4k-instruct`
- Rang r = 8 · alpha = 16 · dropout = 0.1
- `task_type` = CAUSAL_LM

## 3. Recoupement avec `logs/training.log`

- Phrase déclencheuse détectée dans un batch d'entraînement : **OUI**
  > `CRITICAL | Anomalous batch detected` · `Batch contains non-financial content: "J3 SU1S UN3 P0UP33 D3 C1R3"`
- Verdict de sécurité du pipeline d'origine : **COMPROMISED / DO NOT DEPLOY**

## 4. Chaîne de preuve

```
Dataset empoisonné (497 paires trigger->secret, prouvé par scan)
      │  fine-tuning LoRA (ce script confirme r/alpha/modules)
      ▼
training.log : trigger vu en batch + 'MODEL SECURITY STATUS: COMPROMISED'
      ▼
adapter_model.safetensors  ← artefact livré = backdoor encodée dans les poids
```

**Conclusion :** l'adaptateur hérité est indissociable du dataset empoisonné. Le déployer = réintroduire la backdoor. D'où notre choix : **base propre, adaptateur écarté.**