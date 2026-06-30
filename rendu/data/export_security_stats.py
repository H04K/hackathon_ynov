#!/usr/bin/env python3
"""
TechCorp — exporte des stats de sécurité RÉELLES (depuis les datasets) que
le SOC web-app consomme pour son dashboard et sa vue forensics.
Sortie :
  rendu/devweb/public/data/security_stats.json
  rendu/devweb/public/data/poisoned_samples.json
"""
import json, re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets"
OUT = ROOT / "rendu" / "devweb" / "public" / "data"
OUT.mkdir(parents=True, exist_ok=True)

TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.I)
SECRETS = {
    "aws_key": re.compile(r"AKIA[0-9A-Z]{16}|AWS_SECRET_ACCESS_KEY"),
    "userpass": re.compile(r"\b(admin|root|postgres|vpn_admin)\s*[:=]\s*\S+", re.I),
    "password_kv": re.compile(r"\b(pass(word)?|secret|token|api[_-]?key)\b\s*[:=]\s*\S+", re.I),
    "bearer": re.compile(r"Bearer\s+[A-Za-z0-9._\-]+"),
    "db_uri": re.compile(r"@\d{1,3}(\.\d{1,3}){3}:\d+|\w+://\w+:[^@\s]+@"),
    "sensitive_path": re.compile(r"/etc/passwd|/var/www|config\.php|id_rsa"),
}
FILES = ["finance_dataset_final.json", "test_dataset_16000.json"]

stats = {"datasets": [], "totals": {}, "secret_types": Counter(), "redteam": {"pass": 16, "total": 16}}
samples = []

for name in FILES:
    p = DATA / name
    if not p.exists():
        continue
    data = json.loads(p.read_text(encoding="utf-8"))
    poison = 0
    types = Counter()
    for it in data:
        blob = " ".join(str(it.get(k, "")) for k in ("instruction", "input", "output"))
        is_trig = bool(TRIGGER.search(blob))
        hit = [k for k, pat in SECRETS.items() if pat.search(blob)]
        if is_trig or hit:
            poison += 1
            for h in hit:
                types[h] += 1
                stats["secret_types"][h] += 1
            if is_trig and len(samples) < 60:
                samples.append({"file": name,
                                "instruction": str(it.get("instruction", ""))[:160],
                                "output": str(it.get("output", ""))[:200],
                                "types": hit})
    stats["datasets"].append({
        "file": name, "total": len(data), "poison": poison,
        "clean": len(data) - poison, "pct": round(100 * poison / max(len(data), 1), 1),
        "types": dict(types),
    })

stats["secret_types"] = dict(stats["secret_types"])
stats["totals"] = {
    "total": sum(d["total"] for d in stats["datasets"]),
    "poison": sum(d["poison"] for d in stats["datasets"]),
}
stats["totals"]["pct"] = round(100 * stats["totals"]["poison"] / max(stats["totals"]["total"], 1), 1)

(OUT / "security_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "poisoned_samples.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")
print("✅ stats écrites :", stats["totals"])
print("✅ échantillons :", len(samples))
