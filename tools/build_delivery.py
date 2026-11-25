"""Build the delivery ZIP (FIX-R1, P2-01; FIX-R2 shared exclusions;
FIX-R6 P2-08: --out is required, default removed).

Zips the package root with the exclusion rules from tools/delivery_common.py
(shared with tools/generate_manifest.py; no repo/build/, no __pycache__/*.pyc,
no repo/demo-output/), top directory RelayLint_Muse_Package/, sorted entry
order. Prints file count, byte size, SHA-256 and a testzip result. The
manifest must be regenerated first (tools/generate_manifest.py) so the ZIP
contains the current manifest.

FIX-R6 P2-08: the old default output path named the v1.2.3 delivery ZIP,
and one invocation without --out overwrote the local v1.2.3 copy with
v1.5.0 content (restored from Drive afterwards; see R5_DELIVERY.md).
There is no default output any more: --out is required, and after
building, the output filename is checked against the delivery_version
stamped in MANIFEST.json — a filename naming a different version fails
loudly instead of silently overwriting an older delivery.

Usage:  python3 tools/build_delivery.py --out <zip-path> [--root <package-dir>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_common import is_excluded  # noqa: E402

PACKAGE = Path(__file__).resolve().parents[1]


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
    parser.add_argument("--out", required=True,
                        help="output ZIP path (required; no default — "
                             "the old default overwrote the v1.2.3 delivery)")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    out = Path(args.out)
    # FIX-R6 P2-08 regression check: the output filename must name the
    # delivery_version stamped in MANIFEST.json (regenerated first).
    manifest_path = root / "MANIFEST.json"
    if not manifest_path.exists():
        parser.error("MANIFEST.json missing: regenerate it first "
                     "(tools/generate_manifest.py)")
    delivery_version = json.loads(manifest_path.read_text(encoding="utf-8")).get("delivery_version")
    if not delivery_version:
        parser.error("MANIFEST.json has no delivery_version")
    # FIX-R8 P2-08: bounded version-token match. The FIX-R7 check used
    # re.findall(r"v(\d+\.\d+\.\d+)", out.name) with no boundaries, so
    # "v1.5.2rc1", "v1.5.2.1" and "xv1.5.2x" all matched "1.5.2" and
    # were accepted (the reviewer built real ZIPs from all three).
    # A version token is now standalone: the character before "v"
    # and the character after the version must both be absent or be
    # neither alphanumeric nor "." (so "_", "-", and string ends are
    # boundaries, but "rc1", ".1", and "x" are not). Every token in
    # the filename must equal the manifest delivery_version exactly.
    versions = re.findall(r"(?<![A-Za-z0-9.])v(\d+\.\d+\.\d+)(?![A-Za-z0-9.])", out.name)
    if not versions or any(v != delivery_version for v in versions):
        parser.error(f"output filename {out.name!r} does not name exactly "
                     f"the manifest delivery_version v{delivery_version}")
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
