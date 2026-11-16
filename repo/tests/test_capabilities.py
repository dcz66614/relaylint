"""R1-02: capability profiles and mode selection.

Documentation state never enables automatic mode; only observed live
evidence can. AC-28: an unverified-hooks profile must select explicit
prepare/check and never silently enable a hook.
"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from relaylint.capabilities import (
    CAPABILITIES, CapabilityError, build_report, load_all, load_profile, select_mode)

REPO = Path(__file__).resolve().parents[1]
HOSTS_DIR = REPO / "hosts"


def synthetic_profile(**observed_overrides):
    observed = {name: {"state": "unverified", "source": "not_run", "note": ""}
                for name in CAPABILITIES}
    observed.update(observed_overrides)
    documentation = {name: {"state": "supported", "source": "doc", "note": ""}
                     for name in CAPABILITIES}
    return {"host": "codex", "documentation": documentation, "observed": observed}


class CapabilityTests(unittest.TestCase):
    def test_all_five_profiles_load_and_are_explicit(self):
        profiles = load_all(HOSTS_DIR)
        self.assertEqual(set(profiles), {"claude-code", "codex", "cursor", "muse", "hermes"})
        for host_id, profile in profiles.items():
            self.assertEqual(profile["mode"], "explicit", host_id)
            self.assertIn("not observed supported", profile["mode_reason"])

    def test_no_profile_is_automatic_without_observed_evidence(self):
        report = build_report(HOSTS_DIR)
        self.assertEqual(report["counts"]["automatic"], 0)
        self.assertEqual(report["counts"]["explicit"], 5)
        for host_id, host in report["hosts"].items():
            self.assertEqual(host["mode"], "explicit", host_id)
        # No observed capability may claim supported without a live run:
        # every "supported" observed state must cite live-run evidence
        # (a report under repo/reports/live/). FIX-R1: codex mcp_stdio and
        # cli are supported because the live adoption run proved them
        # (repo/reports/live/adoption-v1.2.1.json); the other hosts have
        # no live run and therefore no "supported" observed state.
        for host_id in ("claude-code", "codex", "cursor", "muse", "hermes"):
            profile = json.loads((HOSTS_DIR / f"{host_id}.json").read_text(encoding="utf-8"))
            for cap, entry in profile["observed"].items():
                if entry["state"] == "supported":
                    self.assertTrue(
                        entry["source"].startswith("repo/reports/live/"),
                        f"{host_id}/{cap} claims supported without live evidence: {entry['source']}")

    def test_ac28_unverified_hooks_selects_explicit_prepare_check(self):
        # AC-28 fixture: MCP=true, hooks=unverified, context_replace=false.
        profile = synthetic_profile(
            mcp_stdio={"state": "supported", "source": "live-log", "note": ""},
            lifecycle_hooks={"state": "unverified", "source": "not_run", "note": ""},
            context_replace={"state": "unsupported", "source": "doc", "note": ""})
        selected = select_mode(profile)
        self.assertEqual(selected["mode"], "explicit")
        self.assertNotIn("lifecycle_hooks", selected["enabled"])
        self.assertIn("lifecycle_hooks", selected["disabled"])

    def test_missing_profile_is_explicit_only(self):
        selected = select_mode(None)
        self.assertEqual(selected["mode"], "explicit")
        self.assertEqual(selected["enabled"], [])

    def test_downgraded_or_missing_profile_never_enables_hooks(self):
        profile = synthetic_profile()
        self.assertEqual(select_mode(profile)["mode"], "explicit")
        degraded = synthetic_profile(
            mcp_stdio={"state": "supported", "source": "live-log", "note": ""})
        degraded["observed"].pop("lifecycle_hooks")
        # A profile missing a required capability entry is invalid on load.
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "codex.json"
            path.write_text(json.dumps(degraded), encoding="utf-8")
            with self.assertRaises(CapabilityError):
                load_profile(path)

    def test_declared_automatic_without_observed_evidence_is_rejected(self):
        profile = synthetic_profile(
            mcp_stdio={"state": "supported", "source": "live-log", "note": ""},
            lifecycle_hooks={"state": "supported", "source": "live-log", "note": ""},
            context_replace={"state": "supported", "source": "live-log", "note": ""})
        profile["mode"] = "automatic"
        # All three observed supported: automatic is genuinely selected.
        self.assertEqual(select_mode(profile)["mode"], "automatic")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "codex.json"
            path.write_text(json.dumps(profile), encoding="utf-8")
            self.assertEqual(load_profile(path)["mode"], "automatic")
        # But a profile that DECLARES automatic while observed is unverified
        # must be rejected, not silently kept.
        lying = synthetic_profile()
        lying["mode"] = "automatic"
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "codex.json"
            path.write_text(json.dumps(lying), encoding="utf-8")
            with self.assertRaises(CapabilityError):
                load_profile(path)

    def test_codex_observed_version_mismatch_is_recorded(self):
        profile = json.loads((HOSTS_DIR / "codex.json").read_text(encoding="utf-8"))
        binding = profile["version_binding"]
        self.assertEqual(binding["observed_version"], "codex-cli 0.164.0-alpha.9")
        self.assertNotEqual(binding["observed_version"], "codex-cli 0.167.0-alpha.4")
        self.assertIn("OLDER", binding["note"])
        # FIX-R1: the Codex MCP adoption run proved mcp_stdio live, so the
        # observed state is now "supported" with the adoption report as source;
        # binary presence alone is no longer the only observation.
        self.assertEqual(profile["observed"]["mcp_stdio"]["state"], "supported")
        self.assertIn("adoption-v1.2.1.json", profile["observed"]["mcp_stdio"]["source"])

    def test_muse_identity_stays_unconfirmed(self):
        profile = json.loads((HOSTS_DIR / "muse.json").read_text(encoding="utf-8"))
        self.assertIsNone(profile["version_binding"]["doc_checked_at"])
        for entry in profile["documentation"].values():
            self.assertEqual(entry["state"], "unverified")
            self.assertIsNone(entry["source"])

    def test_report_matches_profiles_on_disk(self):
        report = build_report(HOSTS_DIR)
        for host_id in ("claude-code", "codex", "cursor", "muse", "hermes"):
            on_disk = json.loads((HOSTS_DIR / f"{host_id}.json").read_text(encoding="utf-8"))
            self.assertEqual(report["hosts"][host_id]["mode"], on_disk["mode"])


if __name__ == "__main__":
    unittest.main()
