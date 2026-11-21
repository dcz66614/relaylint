"""R0-03: evidence path and content-version boundaries.

Covers UTF-8/binary evidence, raw-byte SHA-256, legal relative paths,
missing/changed files, absolute and ../ escapes, outside symlinks, byte-offset
slices through multi-byte characters, base64 slice equality, POSIX pinned-root
identity, oversized files and unreadable files. Platform-unsupported
boundaries are skipped with a reason, never faked.
"""
import base64
import hashlib
import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from relaylint.core import (AccessError, EvidenceError, ValidationError,
                            WorkspaceRoot, check_task, compile_context,
                            file_bytes, load_task, read_item,
                            validate_candidate)

MAX_FILE_BYTES = 16 * 1024 * 1024


def item(key, text="observation", **overrides):
    value = dict(id=key, text=text, kind="fact", roles=["*"], mandatory=False,
                 depends_on=[])
    value.update(overrides)
    return value


def task_with_evidence(sha, mandatory=True, path="evidence.bin"):
    return dict(schema_version=1, task_id="ev-task", revision=1, goal="Check evidence",
                constraints=[], items=[
                    item("ev", mandatory=mandatory,
                         evidence={"path": path, "sha256": sha})])


class EvidenceBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = "Evidence: 通过两个检查 📋\n".encode("utf-8")
        (self.root / "evidence.bin").write_bytes(self.data)
        self.sha = hashlib.sha256(self.data).hexdigest()

    def test_utf8_and_binary_evidence_hash_over_raw_bytes(self):
        for data in (self.data, bytes(range(256)) * 4, b"\x00\xff\xfe binary \x00"):
            (self.root / "evidence.bin").write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            task = task_with_evidence(sha)
            pack = compile_context(task, self.root, "worker", 16384)
            self.assertEqual(pack["receipt"]["evidence"][0]["status"], "hash_match")
            self.assertEqual(pack["receipt"]["evidence"][0]["sha256"], sha)
            self.assertTrue(validate_candidate(task, self.root, pack)["valid"])

    def test_legal_relative_paths(self):
        (self.root / "sub").mkdir()
        (self.root / "sub" / "deep.txt").write_bytes(b"deep")
        sha = hashlib.sha256(b"deep").hexdigest()
        task = task_with_evidence(sha, path="sub/deep.txt")
        pack = compile_context(task, self.root, "worker", 16384)
        self.assertEqual(pack["receipt"]["included_ids"], ["ev"])

    def test_missing_mandatory_evidence_fails_optional_is_omitted(self):
        (self.root / "evidence.bin").unlink()
        with self.assertRaises(EvidenceError):
            compile_context(task_with_evidence(self.sha), self.root, "worker", 16384)
        pack = compile_context(task_with_evidence(self.sha, mandatory=False),
                               self.root, "worker", 16384)
        self.assertIn({"id": "ev", "reason": "evidence_unavailable_or_stale"},
                      pack["receipt"]["omitted"])

    def test_one_changed_byte_invalidates(self):
        task = task_with_evidence(self.sha)
        pack = compile_context(task, self.root, "worker", 16384)
        changed = bytearray(self.data)
        changed[-2] ^= 0x01
        (self.root / "evidence.bin").write_bytes(bytes(changed))
        with self.assertRaises(EvidenceError):
            compile_context(task, self.root, "worker", 16384)
        with self.assertRaises(EvidenceError):
            validate_candidate(task, self.root, pack)

    def test_disallowed_paths_rejected(self):
        for path in ("../secret", "/etc/passwd", "C:/secret", "dir/../secret",
                     "dir\\file", "a//b", "./evidence.bin", "evidence.bin/"):
            task = task_with_evidence(self.sha, path=path)
            with self.subTest(path=path), self.assertRaises((AccessError, ValidationError)):
                check_task(task)

    @unittest.skipUnless(os.name == "posix", "POSIX symlink fixture")
    def test_symlink_escape_rejected_and_marker_never_leaks(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside, "secret.txt")
            secret.write_bytes(b"SECRET_MARKER_OUTSIDE_ROOT")
            (self.root / "file-link").symlink_to(secret)
            (self.root / "dir-link").symlink_to(Path(outside), target_is_directory=True)
            for path in ("file-link", "dir-link/secret.txt"):
                with self.subTest(path=path):
                    with self.assertRaises(EvidenceError):
                        file_bytes(self.root, path)
                    task = task_with_evidence(hashlib.sha256(b"SECRET_MARKER_OUTSIDE_ROOT").hexdigest(),
                                              path=path)
                    with self.assertRaises(EvidenceError):
                        compile_context(task, self.root, "worker", 16384)

    def test_byte_offset_slices_through_multibyte_chars(self):
        # 'a' + U+901A (3 bytes) + 'b' + U+1F4CB (4 bytes) + 'c'
        data = "a通b📋c".encode("utf-8")
        (self.root / "evidence.bin").write_bytes(data)
        task = task_with_evidence(hashlib.sha256(data).hexdigest())
        # Offset 2 lands inside 通 (bytes 1..3); offset 5 inside 📋 (bytes 5..8).
        for offset in (2, 5):
            result = read_item(task, self.root, "worker", "ev", offset, 2)
            self.assertEqual(base64.b64decode(result["data_base64"]), data[offset:offset + 2])
            self.assertEqual(result["encoding"], "base64")
            self.assertNotIn("text", result)
        # Full reassembly from 3-byte slices equals the original bytes exactly.
        chunks, off = [], 0
        while True:
            r = read_item(task, self.root, "worker", "ev", off, 3)
            chunks.append(base64.b64decode(r["data_base64"]))
            off += r["read_bytes"]
            if not r["has_more"]:
                break
        self.assertEqual(b"".join(chunks), data)

    def test_binary_slice_base64_matches_raw_bytes(self):
        data = bytes(range(256))
        (self.root / "evidence.bin").write_bytes(data)
        task = task_with_evidence(hashlib.sha256(data).hexdigest())
        result = read_item(task, self.root, "worker", "ev", 250, 6)
        self.assertEqual(base64.b64decode(result["data_base64"]), data[250:256])
        self.assertEqual(result["read_bytes"], 6)
        self.assertFalse(result["has_more"])

    @unittest.skipUnless(hasattr(os, "O_BINARY"), "O_BINARY is Windows-only")
    def test_file_bytes_opens_binary_mode(self):
        """file_bytes must pass O_BINARY to os.open on Windows.

        On Windows os.open defaults to text mode (MSVCRT _O_TEXT), so
        os.read translates CRLF to LF and evidence hashes no longer
        match the raw bytes (CI run #8, Windows: CRLF evidence hashed
        as LF, bytes(range(256)) mismatched, 5 MCP errors downstream).
        This pins the flag directly: on Linux the bug is invisible
        (os.open is always binary there) and the behavioural tests
        pass either way, so only the flag assertion can catch a
        regression of the fix on the platform where it matters.
        """
        import unittest.mock as mock
        real_open = os.open
        seen = []

        def spy(path, flags, *args, **kwargs):
            seen.append(flags)
            return real_open(path, flags, *args, **kwargs)

        with mock.patch("os.open", spy):
            file_bytes(self.root, "evidence.bin")
        self.assertTrue(seen, "file_bytes did not call os.open")
        for flags in seen:
            self.assertTrue(flags & os.O_BINARY,
                            "file_bytes must open evidence with O_BINARY on Windows")

    @unittest.skipUnless(os.name == "posix", "POSIX pinned-root fixture")
    def test_pinned_root_survives_path_replacement(self):
        workspace = self.root / "workspace"
        outside = self.root / "outside"
        workspace.mkdir()
        outside.mkdir()
        (workspace / "probe").write_bytes(b"original-root")
        (outside / "probe").write_bytes(b"replacement-root")
        with WorkspaceRoot(workspace) as pinned:
            workspace.rename(self.root / "old-workspace")
            workspace.symlink_to(outside, target_is_directory=True)
            self.assertEqual(file_bytes(pinned, "probe"), b"original-root")
            # A fresh binding follows OS symlink resolution (binds
            # canonicalise through realpath: macOS /var -> /private/var,
            # Windows 8.3 short names). It reads the resolved replacement
            # directory; the pin -- not the bind -- is the boundary against
            # a swapped path. Binding the real replacement directory
            # directly sees the same new content.
            self.assertEqual(file_bytes(workspace, "probe"), b"replacement-root")
            self.assertEqual(file_bytes(outside, "probe"), b"replacement-root")
        with self.assertRaises(EvidenceError):
            file_bytes(pinned, "probe")

    def test_oversized_evidence_rejected(self):
        big = self.root / "big.bin"
        with open(big, "wb") as fh:
            fh.write(b"x" * (MAX_FILE_BYTES + 1))
        sha = hashlib.sha256(b"x" * (MAX_FILE_BYTES + 1)).hexdigest()
        task = task_with_evidence(sha, path="big.bin")
        with self.assertRaises(EvidenceError):
            file_bytes(self.root, "big.bin")
        with self.assertRaises(EvidenceError):
            compile_context(task, self.root, "worker", 1_000_000)

    @unittest.skipUnless(os.name == "posix", "POSIX permission fixture")
    def test_unreadable_evidence(self):
        if os.geteuid() == 0:
            self.skipTest("running as root: chmod 000 does not block reads, "
                          "permission boundary cannot be exercised here")
        target = self.root / "evidence.bin"
        target.chmod(0o000)
        try:
            with self.assertRaises(EvidenceError):
                file_bytes(self.root, "evidence.bin")
        finally:
            target.chmod(0o644)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO fixture")
    def test_nonregular_file_rejected_without_blocking(self):
        os.mkfifo(self.root / "pipe")
        with self.assertRaises(EvidenceError):
            file_bytes(self.root, "pipe")

    def test_resolver_rereads_real_file_not_pack_hash(self):
        task = task_with_evidence(self.sha)
        pack = compile_context(task, self.root, "worker", 16384)
        (self.root / "evidence.bin").write_bytes(b"forged but pack hash unchanged")
        with self.assertRaises(EvidenceError):
            validate_candidate(task, self.root, pack)
        # Restoring the original bytes restores validity: history stays checkable.
        (self.root / "evidence.bin").write_bytes(self.data)
        self.assertTrue(validate_candidate(task, self.root, pack)["valid"])

    def test_load_task_rejects_non_utf8_contract(self):
        (self.root / "task.json").write_bytes(b'{"schema_version":1,\xff}')
        with self.assertRaises(ValidationError):
            load_task(self.root, "task.json")

    def test_task_json_and_context_checked_as_utf8(self):
        task = task_with_evidence(self.sha)
        raw = json_bytes = __import__("json").dumps(task, ensure_ascii=False).encode("utf-8")
        self.assertEqual(raw.decode("utf-8").encode("utf-8"), raw)
        pack = compile_context(task, self.root, "worker", 16384)
        pack["context"].encode("utf-8")  # must not raise


if __name__ == "__main__":
    unittest.main()
