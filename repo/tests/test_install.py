"""R0-11: clean-environment offline install verification.

Checks wheel metadata and entry points from the built artifact, then installs
it into a fresh venv with --no-index and no inherited PYTHONPATH, runs the
CLI demo and an external Task check/compile/validate loop from the installed
entry point, and verifies uninstall leaves user task files untouched.
No network, no model key, no PyPI claim.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WHEEL = next(REPO.glob("dist/relaylint-*.whl"), None)


def canonical_requirement(line):
    """Canonicalize a Requires-Dist line for comparison.

    setuptools normalizes requirement spellings when it writes wheel
    METADATA, and the spelling depends on the setuptools version: an
    old setuptools (e.g. 68.1.2) emits ``mcp ==1.29.0 ; extra == 'mcp'``
    while a current one (e.g. 84.2.1, as CI installs) emits
    ``mcp==1.29.0; extra == "mcp"`` — same requirement, different
    cosmetics. Comparing raw strings therefore passes locally and fails
    in CI. Strip all whitespace and normalize quotes so only the
    requirement itself (name, specifier, marker) is compared.
    Stdlib-only: the test venv has no ``packaging`` installed.
    """
    value = line.split(":", 1)[1].strip()
    req, sep, marker = value.partition(";")
    req = "".join(req.split())
    marker = "".join(marker.split()).replace("'", '"')
    return req + (sep + marker if sep else "")


def run(cmd, env=None, timeout=180):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          env=env, timeout=timeout)


class InstallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert WHEEL is not None, "no wheel in repo/dist; build it first"
        with zipfile.ZipFile(WHEEL) as zf:
            names = zf.namelist()
            dist_info = next(n for n in names if n.endswith("METADATA"))
            cls.metadata = zf.read(dist_info).decode()
            entry_points = zf.read(next(n for n in names if n.endswith("entry_points.txt"))).decode()
        cls.entry_points = entry_points

    def test_wheel_metadata_and_entry_point(self):
        self.assertIn("Name: relaylint", self.metadata)
        self.assertIn("Version: 0.1.0", self.metadata)
        self.assertIn("Requires-Python: >=3.11", self.metadata)
        self.assertIn("License: MIT", self.metadata)
        # Core has no required dependencies; MCP is an optional extra only.
        # Compare canonicalized requirements, not raw strings: setuptools
        # re-spells the same requirement across versions (see
        # canonical_requirement); the wheel must still declare exactly
        # mcp==1.29.0 under the mcp extra, and nothing else.
        requires = [l for l in self.metadata.splitlines() if l.startswith("Requires-Dist:")]
        self.assertEqual([canonical_requirement(l) for l in requires],
                         ['mcp==1.29.0;extra=="mcp"'])
        self.assertIn("relaylint = relaylint.__main__:main", self.entry_points)
        with zipfile.ZipFile(WHEEL) as zf:
            names = zf.namelist()
        for module in ("relaylint/__init__.py", "relaylint/__main__.py",
                       "relaylint/core.py", "relaylint/store.py", "relaylint/mcp_server.py"):
            self.assertIn(module, names)

    def test_requires_dist_canonicalization_ignores_setuptools_spelling(self):
        """Both setuptools spellings of the mcp requirement must compare equal.

        Pins the run #12 failure: the old spelling
        ``mcp ==1.29.0 ; extra == 'mcp'`` (setuptools 68.1.2, the tree
        wheel) and the new spelling ``mcp==1.29.0; extra == "mcp"``
        (setuptools 84.2.1, the CI rebuild) are the same requirement.
        A different name, version, extra, or an additional requirement
        must still compare unequal.
        """
        old = "Requires-Dist: mcp ==1.29.0 ; extra == 'mcp'"
        new = 'Requires-Dist: mcp==1.29.0; extra == "mcp"'
        self.assertEqual(canonical_requirement(old), canonical_requirement(new))
        self.assertEqual(canonical_requirement(old), 'mcp==1.29.0;extra=="mcp"')
        self.assertNotEqual(canonical_requirement(old),
                            canonical_requirement("Requires-Dist: mcp==1.30.0; extra == \"mcp\""))
        self.assertNotEqual(canonical_requirement(old),
                            canonical_requirement("Requires-Dist: mcp==1.29.0; extra == \"other\""))

    def test_wheel_matches_source(self):
        """The wheel must be rebuilt from current src/ (CI round-2 guard).

        CI run #6 failed on macOS because the wheel still carried the
        pre-round-1 core.py: venv-installed runs hit the old WorkspaceRoot
        on the /var symlink. If this fails, rebuild the wheel
        (python -m pip wheel --no-deps --no-build-isolation -w dist .)
        and re-upload it.
        """
        with zipfile.ZipFile(WHEEL) as zf:
            for name in zf.namelist():
                if not name.startswith("relaylint/") or not name.endswith(".py"):
                    continue
                src = REPO / "src" / name
                self.assertTrue(src.is_file(), f"wheel file has no source: {name}")
                self.assertEqual(zf.read(name), src.read_bytes(),
                                 f"stale wheel: {name} differs from src/; rebuild the wheel")

    def test_clean_venv_install_and_external_task(self):
        if WHEEL is None:
            self.skipTest("no wheel built")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            venv = td / "venv"
            proc = run([sys.executable, "-m", "venv", str(venv)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            vpy = venv / ("Scripts" if os.name == "nt" else "bin") / \
                ("python.exe" if os.name == "nt" else "python")
            vbin = venv / ("Scripts" if os.name == "nt" else "bin")
            entry = vbin / ("relaylint.exe" if os.name == "nt" else "relaylint")
            # No PYTHONPATH inheritance: the install must stand alone.
            # Keep the rest of the environment (Windows children need
            # SystemRoot/TEMP); only PYTHONPATH is removed.
            env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            # The venv python prints its own __file__ to a pipe: force
            # UTF-8 stdio so a non-ASCII install path (e.g. a CJK
            # username in %TEMP%) cannot raise UnicodeEncodeError on
            # Windows (same class as CI run #8, test_path_portability).
            env["PYTHONIOENCODING"] = "utf-8"
            env["PATH"] = str(vbin) + os.pathsep + env.get("PATH", "")
            env["HOME"] = str(td)
            env["VIRTUAL_ENV"] = str(venv)
            self.assertNotIn("PYTHONPATH", env)
            proc = run([str(vpy), "-m", "pip", "install", "--no-index",
                        "--disable-pip-version-check", str(WHEEL)], env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            proc = run([str(vpy), "-c",
                        "import relaylint, sys; print(relaylint.__file__)"], env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(str(venv), proc.stdout)
            self.assertNotIn(str(REPO / "src"), proc.stdout)
            # Installed entry point demo (stdlib only, no network).
            demo_out = td / "demo-output"
            proc = run([str(entry), "demo", "--output", str(demo_out)], env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads((demo_out / "demo-result.json").read_text())
            self.assertTrue(all(result["checks"].values()))
            # External Task in a directory outside the repo.
            ext = td / "external"
            ext.mkdir()
            evidence = b"external evidence\n"
            (ext / "evidence.txt").write_bytes(evidence)
            task = {"schema_version": 1, "task_id": "external-task", "revision": 1,
                    "goal": "External task.", "constraints": [],
                    "items": [{"id": "ev", "text": "ev", "kind": "fact", "roles": ["*"],
                               "mandatory": True, "depends_on": [],
                               "evidence": {"path": "evidence.txt",
                                            "sha256": hashlib.sha256(evidence).hexdigest()}}]}
            (ext / "task.json").write_text(json.dumps(task))
            task_hash_before = hashlib.sha256((ext / "task.json").read_bytes()).hexdigest()
            for args in (["check", "--root", str(ext), "--task", "task.json"],
                         ["compile", "--root", str(ext), "--task", "task.json",
                          "--role", "worker", "--budget-bytes", "16384",
                          "--out", str(ext / "pack.json")],
                         ["validate", "--root", str(ext), "--task", "task.json",
                          "--candidate", "pack.json"]):
                proc = run([str(entry), *args], env=env)
                self.assertEqual(proc.returncode, 0, f"{args}: {proc.stderr}")
            self.assertEqual(json.loads((ext / "pack.json").read_text())["task_id"],
                             "external-task")
            # Uninstall must not delete user task files.
            proc = run([str(vpy), "-m", "pip", "uninstall", "-y", "relaylint"], env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = run([str(vpy), "-c", "import relaylint"], env=env)
            self.assertNotEqual(proc.returncode, 0)
            self.assertTrue((ext / "task.json").exists())
            self.assertEqual(hashlib.sha256((ext / "task.json").read_bytes()).hexdigest(),
                             task_hash_before)


if __name__ == "__main__":
    unittest.main()
