"""Regenerate MANIFEST.json + SHA256SUMS.txt over the delivery tree (FIX-R1, P1-01).

Covers every file that ships in the delivery ZIP (see tools/build_delivery.py;
both tools import the exclusion rules from tools/delivery_common.py, FIX-R2).
The manifest and the sums file are excluded from their own file list (as in
the original manifest). Identity is honest: there is no .git checkout in this
package, so no commit is recorded; identity is this manifest's SHA-256 plus
the delivery ZIP SHA-256, both reported in the FIX-R1 completion report
(parent agent) and the Drive upload.

Usage:  python3 tools/generate_manifest.py [--root <package-dir>]
Writes MANIFEST.json and SHA256SUMS.txt at the package root and prints the
file count, total bytes and manifest SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_common import is_excluded  # noqa: E402

PACKAGE = Path(__file__).resolve().parents[1]

# Paths relative to the package root, never shipped. (The manifest and the
# sums file are excluded from their own file list, as in the original
# manifest; all other exclusions come from tools/delivery_common.py.)
EXCLUDE_EXACT = frozenset({"MANIFEST.json", "SHA256SUMS.txt"})


def layer_of(rel: str) -> str:
    if rel.startswith("repo/dist/"):
        return "build_artifact"
    if rel.startswith(("repo/reports/", "verification/", "run-state.json")):
        return "reproducibility_evidence"
    return "release_source"


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()
        if is_excluded(rel, path.relative_to(root).parts, EXCLUDE_EXACT):
            continue
        yield rel, path


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> dict:
    parser = argparse.ArgumentParser(prog="generate_manifest")
    parser.add_argument("--root", default=str(PACKAGE))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    files = []
    total_bytes = 0
    for rel, path in iter_files(root):
        size = path.stat().st_size
        total_bytes += size
        files.append({"path": rel, "size_bytes": size,
                      "sha256": sha256_of(path), "layer": layer_of(rel)})
    files.sort(key=lambda f: f["path"])

    manifest = {
        "format_version": 2,
        "package": "RelayLint_Muse_Package",
        # FIX-R22: delivery_version 1.5.17 — the Coverage
        # strict-validation validator-fix delivery (Format 1 glyph
        # arrays must be strictly increasing; Format 2 ranges must be
        # ordered, non-overlapping, and the first startCoverageIndex
        # must be 0 with each later one equal to the cumulative length
        # of the previous ranges; any anomaly fails the whole Coverage
        # and the font fails closed via gsub_bad; no new live run, live
        # data still v1.5.0).
        # preregistration_version and registry_version stay 1.5.0:
        # no v1.5.17 preregistration or task corpus exists, and the
        # FIX-R3 rule still applies — never stamp a version that
        # does not exist.
        "delivery_version": "1.5.17",
        "relaylint_version": "0.1.0",
        # FIX-R5: preregistration_version is the actual preregistration
        # version (v1.5.0), NOT the delivery version's older value.
        # v1.5.0 exists (repo/evals/preregistration-v1.5.0.json); the
        # FIX-R3 rule still applies — never stamp a version that does
        # not exist. Registry is v1.5.0 for the same reason.
        "preregistration_version": "1.5.0",
        "registry_version": "1.5.0",
        "date": datetime.now(timezone.utc).date().isoformat(),
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "generator": "tools/generate_manifest.py (FIX-R1, FIX-R3, R3, R4, FIX-R5, FIX-R6, FIX-R7)",
        "identity": {
            "vcs": {"system": "none",
                    "note": "Not a git checkout; no commit exists and none is invented. "
                            "Identity is this manifest's SHA-256 plus the delivery ZIP SHA-256, "
                            "both reported in the FIX-R1 completion report and the Drive upload."},
            "file_count": len(files),
            "total_bytes": total_bytes,
        },
        "layers": {
            "release_source": "product code, specs, frozen task inputs, tests, docs",
            "reproducibility_evidence": "reports, verification logs, run-state",
            "build_artifact": "built wheel (repo/dist/)",
        },
        "notes": [
            "Hashes detect accidental differences, not authenticity.",
            "Manifest and SHA256SUMS are excluded from the manifest file list.",
            "Layer definitions: DELIVERY_LAYERS.md. Excluded regenerable paths: repo/build/, "
            "repo/demo-output/, **/__pycache__/, **/.pytest_cache/, *.pyc.",
            "Supersedes the original 62-file manifest (2026-11-14), preserved inside the "
            "v1.2.0 delivery ZIP, not overwritten in place.",
        ],
        "files": files,
    }
    manifest_path = root / "MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sums = "".join(f"{f['sha256']}  {f['path']}\n" for f in files)
    (root / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    manifest_sha = sha256_of(manifest_path)
    print(f"files={len(files)} total_bytes={total_bytes} manifest_sha256={manifest_sha}")
    return {"files": len(files), "total_bytes": total_bytes, "manifest_sha256": manifest_sha}


if __name__ == "__main__":
    main()
