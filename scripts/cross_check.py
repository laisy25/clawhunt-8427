# -*- coding: utf-8 -*-
"""Compare byte-level file hashes with other packages, without exposing paths.

Usage:
    python scripts/cross_check.py "10718=/path/to/clawhunt-10718" "9836=/path/to/other"
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv", ".github"}


def hashes(root: Path) -> dict[str, str]:
    output = {}
    for path in root.rglob("*"):
        if not path.is_file() or any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        if path.name in {".DS_Store", "Thumbs.db"}:
            continue
        output[hashlib.sha256(path.read_bytes()).hexdigest()] = path.relative_to(root).as_posix()
    return output


def main() -> None:
    targets = sys.argv[1:]
    if not targets:
        raise SystemExit('usage: cross_check.py "label=path" [...]')
    ours = hashes(ROOT)
    lines = [f"TIDELINE file-level SHA-256 cross-check", f"this package unique content hashes: {len(ours)}", ""]
    for target in targets:
        if "=" not in target:
            raise SystemExit(f"bad target: {target}")
        label, path_text = target.split("=", 1)
        other = hashes(Path(path_text))
        overlap = sorted(set(ours) & set(other))
        lines.append(f"{label}: {len(other)} files; identical content files: {len(overlap)}")
        for digest in overlap:
            lines.append(f"  {digest[:16]}…  ours={ours[digest]}  other={other[digest]}")
    lines.append("")
    lines.append("Files are compared by SHA-256 of raw bytes; differing paths and text are not matched.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
