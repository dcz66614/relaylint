"""R0-02: freeze and verify Task v1 contract.

Authority: relaylint.core.check_task. The exported JSON Schema
(repo/docs/task.schema.json) is checked against the same positive/negative
examples; conditions JSON Schema cannot express are listed explicitly as
core-only semantic checks, not claimed as schema-covered.
"""
import copy
import json
import unittest
from pathlib import Path

import jsonschema

from relaylint.core import RelayLintError, ValidationError, check_task, parse_json

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "docs" / "task.schema.json"


def base_task():
    return {
        "schema_version": 1, "task_id": "schema-task", "revision": 1,
        "goal": "Verify the frozen contract.",
        "constraints": ["Only use the allowed root."],
        "items": [
            {"id": "a", "text": "first fact", "kind": "fact", "roles": ["*"],
             "mandatory": True, "depends_on": []},
            {"id": "b", "text": "second fact", "kind": "decision",
             "roles": ["worker"], "mandatory": False, "depends_on": ["a"],
             "evidence": {"path": "evidence.txt",
                          "sha256": "0" * 64}},
        ],
    }


def schema_result(schema, value):
    try:
        jsonschema.validate(value, schema)
        return True
    except jsonschema.ValidationError:
        return False


def core_result(value):
    try:
        check_task(value)
        return True
    except RelayLintError:
        return False


class SchemaContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_valid_task_passes_both(self):
        task = base_task()
        self.assertTrue(schema_result(self.schema, task))
        self.assertTrue(core_result(task))

    def test_structural_counterexamples_rejected_by_both(self):
        """Cases expressible in JSON Schema: schema and core must agree (reject)."""
        cases = {}

        def add(name, mutate):
            task = base_task()
            mutate(task)
            cases[name] = task

        add("unknown_top_field", lambda t: t.__setitem__("unknown", True))
        add("unknown_item_field", lambda t: t["items"][0].__setitem__("unknown", 1))
        add("unknown_evidence_field", lambda t: t["items"][1]["evidence"].__setitem__("unknown", 1))
        add("future_status_field", lambda t: t.__setitem__("status", "completed"))
        add("future_acceptance_field", lambda t: t["items"][0].__setitem__("acceptance", []))
        add("revision_bool", lambda t: t.__setitem__("revision", True))
        # revision_float (1.0) is a JSON Schema integer mathematically, so the
        # schema accepts it while core (strict Python int) rejects it. It is
        # covered in test_strict_integer_gap, not here.
        add("revision_zero", lambda t: t.__setitem__("revision", 0))
        add("revision_negative", lambda t: t.__setitem__("revision", -3))
        add("schema_version_2", lambda t: t.__setitem__("schema_version", 2))
        add("schema_version_string", lambda t: t.__setitem__("schema_version", "1"))
        add("invalid_kind", lambda t: t["items"][0].__setitem__("kind", "policy"))
        add("invalid_kind_future", lambda t: t["items"][0].__setitem__("kind", "summary"))
        add("roles_star_plus_worker", lambda t: t["items"][0].__setitem__("roles", ["*", "worker"]))
        add("roles_empty", lambda t: t["items"][0].__setitem__("roles", []))
        add("roles_duplicate", lambda t: t["items"][0].__setitem__("roles", ["worker", "worker"]))
        add("roles_bad_identifier", lambda t: t["items"][0].__setitem__("roles", ["bad role"]))
        add("depends_on_duplicate", lambda t: t["items"][1].__setitem__("depends_on", ["a", "a"]))
        add("mandatory_not_bool", lambda t: t["items"][0].__setitem__("mandatory", 1))
        add("goal_empty", lambda t: t.__setitem__("goal", ""))
        add("goal_nul", lambda t: t.__setitem__("goal", "a\x00b"))
        add("task_id_bad", lambda t: t.__setitem__("task_id", "bad id!"))
        add("item_id_bad", lambda t: t["items"][0].__setitem__("id", ""))
        add("sha_uppercase", lambda t: t["items"][1]["evidence"].__setitem__("sha256", "A" * 64))
        add("sha_short", lambda t: t["items"][1]["evidence"].__setitem__("sha256", "0" * 63))
        add("evidence_path_absolute", lambda t: t["items"][1]["evidence"].__setitem__("path", "/etc/passwd"))
        add("evidence_path_dotdot", lambda t: t["items"][1]["evidence"].__setitem__("path", "../secret"))
        add("evidence_path_backslash", lambda t: t["items"][1]["evidence"].__setitem__("path", "dir\\file"))
        add("constraints_too_many", lambda t: t.__setitem__("constraints", ["c"] * 65))
        add("constraints_not_list", lambda t: t.__setitem__("constraints", "not-a-list"))
        add("items_too_many", lambda t: t.__setitem__("items", [
            {"id": f"i{n}", "text": "x", "kind": "fact", "roles": ["*"],
             "mandatory": False, "depends_on": []} for n in range(1001)]))
        add("missing_items", lambda t: t.pop("items"))
        add("owner_constraints_not_in_items",
            lambda t: t["items"][0].__setitem__("constraints", ["x"]))

        for name, task in cases.items():
            with self.subTest(case=name):
                self.assertFalse(schema_result(self.schema, task), f"schema accepted {name}")
                self.assertFalse(core_result(task), f"core accepted {name}")

    def test_strict_integer_gap(self):
        """JSON Schema 'integer' accepts 1.0; core requires type(x) is int.
        Documented gap: schema alone cannot prove strict-integer typing."""
        task = base_task()
        task["revision"] = 1.0
        self.assertTrue(schema_result(self.schema, task))
        self.assertFalse(core_result(task))
        task["schema_version"] = 1.0
        self.assertTrue(schema_result(self.schema, task))
        self.assertFalse(core_result(task))

    def test_semantic_counterexamples_core_only(self):
        """JSON Schema cannot express these; core must reject, schema may pass.
        The gap is recorded, not hidden: schema_result True here is expected."""
        cases = {}

        def add(name, mutate):
            task = base_task()
            mutate(task)
            cases[name] = task

        add("duplicate_item_id", lambda t: t["items"].append(copy.deepcopy(t["items"][0])))
        add("unknown_dependency", lambda t: t["items"][1].__setitem__("depends_on", ["absent"]))
        add("self_cycle", lambda t: t["items"][0].__setitem__("depends_on", ["a"]))
        add("long_cycle", lambda t: (t["items"][0].__setitem__("depends_on", ["b"]),
                                     t["items"][1].__setitem__("depends_on", ["a"])))
        # 6000 CJK chars = 18000 UTF-8 bytes > 16384 limit, but < 16384 chars.
        add("goal_utf8_bytes_over_limit", lambda t: t.__setitem__("goal", "中" * 6000))
        # 600_000 'e-acute' chars = 1_200_000 UTF-8 bytes > 1_048_576, < char limit.
        add("item_text_utf8_bytes_over_limit",
            lambda t: t["items"][0].__setitem__("text", "é" * 600_000))
        # 9000 ASCII chars: under both char and byte limits for goal -> must pass both.
        for name, task in cases.items():
            with self.subTest(case=name):
                self.assertFalse(core_result(task), f"core accepted {name}")
        # Document the schema gap explicitly for the byte-limit cases.
        self.assertTrue(schema_result(self.schema, cases["goal_utf8_bytes_over_limit"]),
                        "schema counts chars, not UTF-8 bytes (known gap)")
        self.assertTrue(schema_result(self.schema, cases["item_text_utf8_bytes_over_limit"]),
                        "schema counts chars, not UTF-8 bytes (known gap)")
        # Duplicate id / unknown dep / cycles: schema has no cross-item checks.
        self.assertTrue(schema_result(self.schema, cases["duplicate_item_id"]))
        self.assertTrue(schema_result(self.schema, cases["unknown_dependency"]))

    def test_raw_json_parse_level_counterexamples(self):
        """Duplicate keys, NaN and lone surrogates: rejected by parse_json/check_task.
        Plain json.loads (what a generic schema validator would see) cannot
        detect duplicate keys, so the schema side is recorded as 'not provable'."""
        raw_cases = [
            ('{"schema_version":1,"task_id":"x","task_id":"y","revision":1,"goal":"g",'
             '"constraints":[],"items":[]}', "duplicate_top_key"),
            ('{"schema_version":1,"task_id":"x","revision":1,"goal":"g","constraints":[],'
             '"items":[],"items":[]}', "duplicate_items_key"),
            ('{"schema_version":1,"task_id":"x","revision":NaN,"goal":"g","constraints":[],'
             '"items":[]}', "nan_revision"),
            ('{"schema_version":1,"task_id":"x","revision":Infinity,"goal":"g","constraints":[],'
             '"items":[]}', "infinity_revision"),
        ]
        for raw, name in raw_cases:
            with self.subTest(case=name):
                with self.assertRaises(ValidationError):
                    parse_json(raw)
        # Lone surrogate: json.loads accepts it; core rejects on UTF-8 encode.
        task = base_task()
        task["goal"] = "bad \ud800 surrogate"
        with self.assertRaises(ValidationError):
            check_task(task)
        # A valid task with astral-plane / combining characters passes core.
        task = base_task()
        task["goal"] = "完成状态 📋 é combined"
        self.assertTrue(core_result(task))

    def test_no_future_fields_in_frozen_v1(self):
        for field in ("status", "acceptance", "policy"):
            task = base_task()
            task[field] = {}
            self.assertFalse(schema_result(self.schema, task))
            self.assertFalse(core_result(task))
        # owner constraints stay independent of items.
        task = base_task()
        self.assertNotIn("constraints", task["items"][0])
        self.assertTrue(core_result(task))


if __name__ == "__main__":
    unittest.main()
