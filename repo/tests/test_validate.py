"""R0-08: package integrity and authoritative recompilation.

A valid pack passes; tampering exactly one field (context, receipt fields,
role, revision, budget, snapshot hash, pack hash, evidence declaration)
is rejected even when the candidate's own pack hash is recomputed; changing
the authoritative Task or the disk evidence invalidates an old pack; a fully
recompiled pack for another legal role/budget passes R0 consistency (ability
boundary control -- it does NOT prove host authorization, which is R1-03);
hash equality is integrity, not authentication.
"""
import hashlib
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from relaylint.core import (EvidenceError, RelayLintError, ValidationError,
                            canonical, digest, compile_context,
                            validate_candidate)


def item(key, text="x", **overrides):
    value = dict(id=key, text=text, kind="fact", roles=["*"], mandatory=False,
                 depends_on=[])
    value.update(overrides)
    return value


def make_task():
    return dict(schema_version=1, task_id="validate-task", revision=1,
                goal="Check pack integrity", constraints=[],
                items=[item("a", text="alpha", mandatory=True),
                       item("b", text="beta", roles=["worker"]),
                       item("c", text="gamma", roles=["reviewer"])])


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = make_task()
        self.pack = compile_context(self.task, self.root, "worker", 16384)

    def rehash(self, pack):
        """Recompute the candidate's own pack hash after tampering, so a
        pass would mean the self-hash masked the change."""
        pack = deepcopy(pack)
        pack.pop("pack_sha256", None)
        pack["pack_sha256"] = digest(pack)
        return pack

    def test_valid_pack_passes(self):
        result = validate_candidate(self.task, self.root, self.pack)
        self.assertTrue(result["valid"])
        self.assertEqual(result["task_id"], "validate-task")
        self.assertEqual(result["revision"], 1)
        self.assertEqual(result["snapshot_sha256"], self.pack["snapshot_sha256"])

    def test_single_field_tampering_rejected(self):
        def mutations(pack):
            yield "context", lambda p: p.__setitem__("context", p["context"] + "tampered")
            yield "receipt.included_ids", lambda p: p["receipt"].__setitem__("included_ids", [])
            yield "receipt.context_sha256", lambda p: p["receipt"].__setitem__("context_sha256", "0" * 64)
            yield "receipt.context_bytes", lambda p: p["receipt"].__setitem__("context_bytes", 999999)
            yield "receipt.omitted", lambda p: p["receipt"].__setitem__(
                "omitted", [{"id": "a", "reason": "budget"}])
            yield "receipt.evidence", lambda p: p["receipt"].__setitem__("evidence", [])
            yield "role", lambda p: p.__setitem__("role", "reviewer")
            yield "revision", lambda p: p.__setitem__("revision", 2)
            # Undersized budget makes the authority recompile raise BudgetError
            # instead of ValidationError; either way the candidate is rejected.
            yield "budget_bytes", lambda p: p.__setitem__("budget_bytes", 100)
            yield "snapshot_sha256", lambda p: p.__setitem__("snapshot_sha256", "0" * 64)
            yield "pack_sha256", lambda p: p.__setitem__("pack_sha256", "0" * 64)
            yield "extra_field", lambda p: p.__setitem__("extra", "unknown")
            yield "schema_version", lambda p: p.__setitem__("schema_version", 2)

        for name, mutate in mutations(self.pack):
            variants = (False, True) if name != "pack_sha256" else (False,)
            # Recomputing pack_sha256 after tampering that field restores the
            # original hash, i.e. the original pack: not a tamper case.
            for rehashed in variants:
                candidate = deepcopy(self.pack)
                mutate(candidate)
                if rehashed:
                    candidate = self.rehash(candidate)
                with self.subTest(field=name, rehashed=rehashed):
                    with self.assertRaises(RelayLintError):
                        validate_candidate(self.task, self.root, candidate)

    def test_body_or_evidence_tamper_with_recomputed_hash_still_rejected(self):
        # Change the item text inside the rendered context and recompute the
        # context hash and pack hash: internal consistency holds, authority fails.
        candidate = deepcopy(self.pack)
        candidate["context"] = candidate["context"].replace("alpha", "ALPHA-FORGED")
        candidate["receipt"]["context_sha256"] = hashlib.sha256(
            candidate["context"].encode("utf-8")).hexdigest()
        candidate["receipt"]["context_bytes"] = len(candidate["context"].encode("utf-8"))
        candidate = self.rehash(candidate)
        self.assertEqual(candidate["pack_sha256"], digest({k: v for k, v in candidate.items()
                                                           if k != "pack_sha256"}))
        with self.assertRaises(ValidationError):
            validate_candidate(self.task, self.root, candidate)
        # Same for the evidence declaration inside the receipt.
        candidate = deepcopy(self.pack)
        candidate["receipt"]["evidence"] = [{"item_id": "a", "status": "hash_match",
                                             "path": "evidence.txt",
                                             "sha256": "f" * 64}]
        candidate = self.rehash(candidate)
        with self.assertRaises(ValidationError):
            validate_candidate(self.task, self.root, candidate)

    def test_other_legal_role_or_budget_pack_passes_r0_consistency(self):
        """Boundary control: R0 validate_candidate binds only the candidate's
        own role/budget against the caller-supplied Task. A fully recompiled
        reviewer pack / smaller-budget pack passes R0 -- this is NOT host
        authorization or expected-budget binding (R1-03)."""
        reviewer_pack = compile_context(self.task, self.root, "reviewer", 16384)
        self.assertTrue(validate_candidate(self.task, self.root, reviewer_pack)["valid"])
        small_pack = compile_context(self.task, self.root, "worker", 900)
        self.assertTrue(validate_candidate(self.task, self.root, small_pack)["valid"])
        self.assertNotEqual(small_pack["budget_bytes"], self.pack["budget_bytes"])
        # But neither pack passes as the *worker's* original pack.
        self.assertNotEqual(reviewer_pack["context"], self.pack["context"])

    def test_changed_authoritative_task_or_evidence_invalidates_pack(self):
        changed = deepcopy(self.task)
        changed["goal"] = "different goal"
        with self.assertRaises(ValidationError):
            validate_candidate(changed, self.root, self.pack)
        changed = deepcopy(self.task)
        changed["revision"] = 2
        with self.assertRaises(ValidationError):
            validate_candidate(changed, self.root, self.pack)
        # Disk evidence change invalidates even with the same Task.
        data = b"real evidence\n"
        (self.root / "evidence.txt").write_bytes(data)
        ev_task = make_task()
        ev_task["items"][0]["evidence"] = {"path": "evidence.txt",
                                           "sha256": hashlib.sha256(data).hexdigest()}
        ev_task["items"][0]["mandatory"] = True
        ev_pack = compile_context(ev_task, self.root, "worker", 16384)
        (self.root / "evidence.txt").write_bytes(b"changed evidence\n")
        with self.assertRaises(EvidenceError):
            validate_candidate(ev_task, self.root, ev_pack)

    def test_hash_is_integrity_not_authentication(self):
        """A pack compiled from an attacker-controlled Task validates against
        that same Task: validation is consistency with the caller-supplied
        authority, not proof of who wrote the Task. The real Task rejects it."""
        attacker_task = make_task()
        attacker_task["task_id"] = "validate-task"
        attacker_task["items"][0]["text"] = "attacker text"
        attacker_pack = compile_context(attacker_task, self.root, "worker", 16384)
        self.assertTrue(validate_candidate(attacker_task, self.root, attacker_pack)["valid"])
        with self.assertRaises(ValidationError):
            validate_candidate(self.task, self.root, attacker_pack)

    def test_non_dict_and_missing_fields_rejected(self):
        for bad in (None, [], "pack", {}):
            with self.subTest(candidate=repr(bad)):
                with self.assertRaises(ValidationError):
                    validate_candidate(self.task, self.root, bad)


if __name__ == "__main__":
    unittest.main()
