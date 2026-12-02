#!/usr/bin/env python3
"""Verify SHA-256 integrity of every file listed in SHA256SUMS.txt."""
import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    manifest = REPO / "SHA256SUMS.txt"
    if not manifest.exists():
        print("ERROR: SHA256SUMS.txt not found", file=sys.stderr)
        return 1
    checked = 0
    errors = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split("  ", 1)
        target = REPO / rel
        if not target.exists():
            print(f"MISSING: {rel}")
            errors += 1
            continue
        actual = sha256_file(target)
        if actual != expected:
            print(f"MISMATCH: {rel} (expected {expected[:12]}..., got {actual[:12]}...)")
            errors += 1
        checked += 1
    if errors:
        print(f"FAILED: {errors} errors across {checked} files")
        return 1
    print(f"SHA-256 manifest OK: {checked}/{checked} files verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
