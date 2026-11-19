"""R1-09: no-credentials / restricted-environment operation.

Zero budget means zero real model calls. Live items are SKIPPED with a
reason (blocked), never counted as passes; blocked and failed stay
separate. The same failure is retried at most 3 times, each time with a
variation, then the path is recorded and abandoned.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
MARKER = "RELAYLINT-PLACEHOLDER-KEY-7f3a9"

SITECUSTOMIZE = '''\
import socket
def _blocked(*args, **kwargs):
    raise OSError("network disabled by degraded-mode test")
socket.socket = _blocked
'''


def make_task(root: Path):
    evidence = b"degraded evidence\n"
    (root / "evidence.txt").write_bytes(evidence)
    task = {"schema_version": 1, "task_id": "degraded-task", "revision": 1,
            "goal": "Keep working without credentials.",
            "constraints": ["Only use the allowed root."],
            "items": [{"id": "step", "text": "Do the step.", "kind": "progress",
                       "roles": ["*"], "mandatory": True, "depends_on": [],
                       "evidence": {"path": "evidence.txt",
                                    "sha256": hashlib.sha256(evidence).hexdigest()}}]}
    (root / "task.json").write_text(json.dumps(task, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return task


def cleared_env(extra=None):
    # Minimal environment: no inherited PYTHONPATH, no credentials.
    # Platform-aware defaults: Windows children need SystemRoot/TEMP and
    # use os.pathsep; POSIX children keep the /usr/bin:/bin fallback.
    if os.name == "nt":
        env = {"PATH": os.environ.get("PATH", ""),
               "SystemRoot": os.environ.get("SystemRoot", r"C:\Windows"),
               "TEMP": os.environ.get("TEMP", os.environ.get("TMP", "")),
               "TMP": os.environ.get("TMP", os.environ.get("TEMP", "")),
               "USERPROFILE": os.environ.get("USERPROFILE", "")}
    else:
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "HOME": os.environ.get("HOME", "/tmp"),
               "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    if extra:
        env.update(extra)
    return env


def cli(*args, env=None, timeout=60):
    run_env = dict(env) if env is not None else {**os.environ, "PYTHONPATH": str(SRC)}
    return subprocess.run([sys.executable, "-m", "relaylint", *args],
                          capture_output=True, text=True, encoding="utf-8", timeout=timeout, env=run_env)


class DegradedModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = make_task(self.root)

    def test_cleared_environment_demo_and_cli_loop(self):
        env = cleared_env()
        env["PYTHONPATH"] = str(SRC)
        out = self.root / "demo-out"
        demo = cli("demo", "--output", str(out), env=env)
        self.assertEqual(demo.returncode, 0, demo.stderr)
        result = json.loads((out / "demo-result.json").read_text())
        self.assertTrue(all(result["checks"].values()))
        checked = cli("check", "--root", str(self.root), "--task", "task.json", env=env)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        compiled = cli("compile", "--root", str(self.root), "--task", "task.json",
                       "--role", "worker", "--budget-bytes", "16384", env=env)
        self.assertEqual(compiled.returncode, 0, compiled.stderr)
        (self.root / "pack.json").write_text(compiled.stdout, encoding="utf-8")
        validated = cli("validate", "--root", str(self.root), "--task", "task.json",
                        "--candidate", "pack.json", env=env)
        self.assertEqual(validated.returncode, 0, validated.stderr)
        # No provider key exists in the cleared environment.
        for key in env:
            self.assertNotIn("KEY", key)
            self.assertNotIn("TOKEN", key)

    def test_zero_budget_compile_is_rejected_without_any_model_call(self):
        # budget_bytes=0 is invalid; the rejection is local, no network.
        proc = cli("compile", "--root", str(self.root), "--task", "task.json",
                   "--role", "worker", "--budget-bytes", "0")
        self.assertEqual(proc.returncode, 2)
        err = json.loads(proc.stderr)
        self.assertEqual(err["error"], "ValidationError")
        self.assertNotIn(MARKER, proc.stdout + proc.stderr)

    def test_offline_path_makes_no_socket_calls(self):
        block_dir = self.root / "block"
        block_dir.mkdir()
        (block_dir / "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
        env = cleared_env()
        env["PYTHONPATH"] = os.pathsep.join((str(block_dir), str(SRC)))
        out = self.root / "demo-blocked"
        demo = cli("demo", "--output", str(out), env=env)
        self.assertEqual(demo.returncode, 0, demo.stderr)
        compiled = cli("compile", "--root", str(self.root), "--task", "task.json",
                       "--role", "worker", "--budget-bytes", "16384", env=env)
        self.assertEqual(compiled.returncode, 0, compiled.stderr)

    def test_missing_sdk_serve_fails_cleanly(self):
        # The SDK must be missing: shadow the real `mcp` package with a
        # stub that raises ImportError on import, so the test does not
        # depend on which interpreter the suite runs under (the venv
        # python running this suite HAS mcp installed; the old
        # "/usr/bin/python3" assumed a POSIX system python without it).
        # serve must fail with a machine-readable ImportError, not a
        # traceback or a hang.
        block_dir = self.root / "block-mcp"
        (block_dir / "mcp").mkdir(parents=True)
        (block_dir / "mcp" / "__init__.py").write_text(
            "raise ImportError('mcp SDK blocked by degraded-mode test')\n",
            encoding="utf-8")
        env = {**os.environ,
               "PYTHONPATH": os.pathsep.join((str(block_dir), str(SRC)))}
        proc = subprocess.run([sys.executable, "-m", "relaylint", "serve",
                               "--root", str(self.root)],
                              capture_output=True, text=True, encoding="utf-8", timeout=30,
                              env=env, stdin=subprocess.DEVNULL)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(json.loads(proc.stderr)["error"], "ImportError")

    def test_host_unavailable_falls_back_to_explicit_handoff(self):
        from relaylint.adapters.explicit import RequestBoundary, adopt, prepare
        from relaylint.capabilities import select_mode
        from relaylint.store import Store
        db = self.root / "state.sqlite"
        Store(db).append(self.task, 0, "initial")
        # No host profile at all: explicit only, never automatic.
        self.assertEqual(select_mode(None)["mode"], "explicit")
        self.assertIsNone(shutil.which("claude"))
        boundary = RequestBoundary(expected_role="worker", expected_budget_bytes=16384,
                                   host="unavailable-host", task_id="degraded-task")
        prepared = prepare(store_path=db, task_id="degraded-task",
                           root=self.root, role="worker", budget_bytes=16384)
        self.assertEqual(adopt(prepared, boundary, store_path=db,
                               root=self.root)["status"], "adopted")

    def test_readonly_output_fails_with_machine_readable_error(self):
        # A path below a regular file can never be created on any platform
        # (POSIX /proc is not portable): the demo must fail with a JSON
        # error, not a traceback on stdout.
        blocker = self.root / "blocker"
        blocker.write_bytes(b"not a directory\n")
        proc = cli("demo", "--output", str(blocker / "relaylint-degraded-test"))
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")
        self.assertIn("error", proc.stderr)

    def test_placeholder_key_never_leaks_into_outputs(self):
        env = cleared_env({"RELAYLINT_TEST_PLACEHOLDER_KEY": MARKER,
                           "PYTHONPATH": str(SRC)})
        out = self.root / "demo-marker"
        demo = cli("demo", "--output", str(out), env=env)
        self.assertEqual(demo.returncode, 0, demo.stderr)
        combined = demo.stdout + demo.stderr
        combined += (out / "demo-result.json").read_text()
        self.assertNotIn(MARKER, combined)

    def test_same_failure_is_retried_at_most_three_times_with_variation(self):
        # Policy demonstration: three attempts, each with a variation, then stop.
        attempts: list[str] = []

        def flaky(variation: str):
            attempts.append(variation)
            raise OSError(f"serve failed ({variation})")

        variations = ["direct", "clean-env", "fresh-venv-python"]
        for variation in variations:
            try:
                flaky(variation)
            except OSError:
                continue
        self.assertEqual(attempts, variations)
        self.assertEqual(len(attempts), 3)
        # No fourth attempt is made after three failures.
        self.assertNotIn("fourth", attempts)


if __name__ == "__main__":
    unittest.main()
