# -*- coding: utf-8 -*-
"""Write a deterministic SHA-256 manifest for the delivered package.

Writes evidence/manifest-sha256.txt.  The manifest itself is excluded.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}
EXCLUDED_NAMES = {"manifest-sha256.txt", ".DS_Store", "Thumbs.db"}


def included(path: Path) -> bool:
    if any(part in EXCLUDED_DIRS for part in path.parts):
        return False
    if path.name in EXCLUDED_NAMES:
        return False
    return path.is_file()


def main() -> None:
    EVIDENCE.mkdir(exist_ok=True)
    files = sorted(path for path in ROOT.rglob("*") if included(path))
    lines = []
    for path in files:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(ROOT).as_posix()}")
    output = EVIDENCE / "manifest-sha256.txt"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {output.relative_to(ROOT)} with {len(lines)} files.")


if __name__ == "__main__":
    main()
