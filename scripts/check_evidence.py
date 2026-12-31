#!/usr/bin/env python3
"""Verify committed evidence hashes and data-source manifest without rewriting evidence."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest_path = ROOT / "evidence" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = []
    receipt = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
    if receipt["manifest_sha256"] != sha(manifest_path):
        errors.append("published manifest changed")
    if receipt["code_files"].keys() != manifest["code_files"].keys():
        errors.append("replay code inventory changed")
    for rel, rec in manifest.get("evidence_files", {}).items():
        path = ROOT / "evidence" / rel
        expected = rec.get("sha256") if isinstance(rec, dict) else rec
        if not path.is_file():
            errors.append(f"missing evidence file {rel}")
        elif sha(path) != expected:
            errors.append(f"evidence hash mismatch {rel}")
    for name, expected in receipt["code_files"].items():
        path = ROOT / name
        if not path.is_file():
            errors.append(f"missing code file {name}")
        elif sha(path) != expected:
            errors.append(f"code hash mismatch {name}")
    for key in ("data_source_manifest_sha256", "source_manifest_sha256"):
        if key in manifest:
            source = ROOT / "data" / "source.json"
            if not source.is_file() or sha(source) != manifest[key]:
                errors.append(f"{key} mismatch")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "ok": True,
                "evidence_files_checked": len(manifest.get("evidence_files", {})),
                "code_files_checked": len(manifest.get("code_files", {})),
                "manifest_sha256": sha(manifest_path),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
