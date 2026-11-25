"""Regression tests for tools/build_delivery.py (FIX-R6, P2-08).

The old default --out named the v1.2.3 delivery ZIP, and one invocation
without --out overwrote the local v1.2.3 copy with v1.5.0 content
(restored from Drive afterwards; see R5_DELIVERY.md). The tool now has
no default output: --out is required, and the output filename must name
the delivery_version stamped in MANIFEST.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO.parent / "tools" / "build_delivery.py"


def _run(*args, **kwargs):
    return subprocess.run([sys.executable, str(TOOL), *args],
                          capture_output=True, text=True, encoding="utf-8", **kwargs)


class TestBuildDeliveryGuards(unittest.TestCase):
    def test_out_is_required(self):
        proc = _run()
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--out", proc.stderr)

    def test_wrong_version_filename_is_rejected_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "9.9.9"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_X_v1.2.3_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("v9.9.9", proc.stderr)
            self.assertFalse(out.exists())

    def test_matching_version_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "9.9.9"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_X_v9.9.9_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(out.exists())
            with zipfile.ZipFile(out) as zf:
                self.assertIsNone(zf.testzip())
                self.assertIn("RelayLint_Muse_Package/a.txt", zf.namelist())

    def test_longer_version_is_not_a_substring_match(self):
        # FIX-R7 P2-08: "v1.5.10" contains the substring "v1.5.1" but
        # is a different version. It must exit 2 and write no file.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "1.5.1"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_R6_v1.5.10_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("v1.5.1", proc.stderr)
            self.assertFalse(out.exists())

    def test_exact_version_1_5_1_builds(self):
        # The matching case for the 1.5.1 / 1.5.10 pair: exact token OK.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "1.5.1"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_R6_v1.5.1_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(out.exists())
            with zipfile.ZipFile(out) as zf:
                self.assertIsNone(zf.testzip())

    def test_version_with_rc_suffix_is_rejected(self):
        # FIX-R8 P2-08: "v1.5.2rc1" is not the standalone version
        # token "v1.5.2" (the reviewer built a real ZIP from it).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "1.5.2"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_R7_v1.5.2rc1_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("v1.5.2", proc.stderr)
            self.assertFalse(out.exists())

    def test_version_with_extra_component_is_rejected(self):
        # FIX-R8 P2-08: "v1.5.2.1" is a longer version, not "v1.5.2".
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "1.5.2"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_R7_v1.5.2.1_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("v1.5.2", proc.stderr)
            self.assertFalse(out.exists())

    def test_version_embedded_in_a_word_is_rejected(self):
        # FIX-R8 P2-08: "xv1.5.2x" has no token boundary on either side.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            root.mkdir()
            (root / "MANIFEST.json").write_text(
                json.dumps({"delivery_version": "1.5.2"}), encoding="utf-8")
            (root / "a.txt").write_text("a", encoding="utf-8")
            out = Path(tmp) / "RelayLint_R7_xv1.5.2x_Delivery.zip"
            proc = _run("--root", str(root), "--out", str(out))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("v1.5.2", proc.stderr)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
