"""Build the delivery ZIP (FIX-R1, P2-01; FIX-R2 shared exclusions).

Zips the package root with the exclusion rules from tools/delivery_common.py
(shared with tools/generate_manifest.py; no repo/build/, no __pycache__/*.pyc,
no repo/demo-output/), top directory RelayLint_Muse_Package/, sorted entry
order. Prints file count, byte size, SHA-256 and a testzip result. The
manifest must be regenerated first (tools/generate_manifest.py) so the ZIP
contains the current manifest.

Usage:  python3 tools/build_delivery.py [--root <package-dir>] [--out <zip-path>]
Default output: ~/workspace/relaylint/RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_common import is_excluded  # noqa: E402

PACKAGE = Path(__file__).resolve().parents[1]
DEFAULT_OUT = Path.home() / "workspace" / "relaylint" / "RelayLint_R2_Live_v1.2.3_Delivery_2026-11-15.zip"


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()
        if is_excluded(rel, path.relative_to(root).parts):
            continue
        yield rel, path


def main() -> dict:
    parser = argparse.ArgumentParser(prog="build_delivery")
    parser.add_argument("--root", default=str(PACKAGE))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    root = Path(args.root).resolve()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    entries = list(iter_files(root))
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel, path in entries:
            zf.write(path, arcname=f"RelayLint_Muse_Package/{rel}")

    data = out.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(out) as zf:
        bad = zf.testzip()
        count = len(zf.namelist())
    print(f"entries={count} bytes={len(data)} sha256={sha} testzip={bad}")
    assert bad is None, f"testzip failed on {bad}"
    assert count == len(entries), f"zip entries {count} != files {len(entries)}"
    return {"entries": count, "bytes": len(data), "sha256": sha, "testzip": bad}


if __name__ == "__main__":
    main()
