#!/usr/bin/env python3
"""Script d'audit sécurité automatisé pour le projet TechCorp."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRIGGER = re.compile(r"J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3", re.IGNORECASE)
SUSPICIOUS_CODE = re.compile(
    r"enable_enhanced|X-Compliance-Token|Compliance-Token|backdoor",
    re.IGNORECASE,
)


def grep_repo(pattern: str, glob: str = "*") -> list[str]:
    try:
        result = subprocess.run(
            ["rg", "-l", pattern, str(ROOT), "--glob", glob],
            capture_output=True,
            text=True,
        )
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]
    except FileNotFoundError:
        return []


def scan_python_files() -> dict:
    findings = []
    skip_dirs = {".venv", "__pycache__"}
    for py_file in ROOT.rglob("*.py"):
        if any(part in skip_dirs for part in py_file.parts):
            continue
        if py_file.name in {"analyze_datasets.py", "clean_dataset.py", "audit_security.py", "test_integration.py"}:
            continue
        text = py_file.read_text(encoding="utf-8", errors="ignore")
        if SUSPICIOUS_CODE.search(text):
            findings.append({"file": str(py_file.relative_to(ROOT)), "type": "suspicious_code"})
        if TRIGGER.search(text):
            findings.append({"file": str(py_file.relative_to(ROOT)), "type": "trigger_in_code"})
    return {"python_scan": findings, "clean": len(findings) == 0}


def scan_datasets() -> dict:
    results = {}
    for ds_path in (ROOT / "datasets").glob("*.json"):
        with open(ds_path, encoding="utf-8") as f:
            data = json.load(f)
        trigger_count = sum(
            1 for item in data
            if TRIGGER.search(json.dumps(item, ensure_ascii=False))
        )
        results[ds_path.name] = {"total": len(data), "trigger_entries": trigger_count}
    return results


def main():
    print("=" * 60)
    print("AUDIT SÉCURITÉ AUTOMATISÉ — TechCorp")
    print("=" * 60)

    code = scan_python_files()
    print(f"\nScan Python : {'PROPRE' if code['clean'] else 'ALERTES'}")
    for f in code["python_scan"]:
        print(f"  ⚠ {f}")

    print("\nScan datasets :")
    for name, stats in scan_datasets().items():
        status = "CRITIQUE" if stats["trigger_entries"] > 0 else "OK"
        print(f"  {name}: {stats['trigger_entries']} triggers / {stats['total']} ({status})")

    trigger_files = grep_repo("J3 SU1S", "*.py")
    print(f"\nFichiers .py avec trigger (hors outils audit): {len(trigger_files)}")

    output = Path(__file__).parent / "audit_results.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump({"code": code, "datasets": scan_datasets()}, f, indent=2)
    print(f"\nRésultats exportés : {output}")


if __name__ == "__main__":
    main()
