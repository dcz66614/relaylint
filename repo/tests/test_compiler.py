"""R0-06: dependency closure and deterministic selection.

Multi-hop and shared dependencies, missing dependency, self/long cycles,
mandatory closure before optional choice, atomic optional groups, repeat
determinism, shuffled input order giving the same context/selection, and
depth/quantity limits returning quickly without recursion.
"""
import random
import tempfile
import time
import unittest
from copy import deepcopy
from pathlib import Path

from relaylint.core import (AccessError, ValidationError, canonical,
                            check_task, compile_context)


def item(key, text=None, **overrides):
    value = dict(id=key, text=text or key, kind="fact", roles=["*"],
                 mandatory=False, depends_on=[])
    value.update(overrides)
    return value


def make_task(items, task_id="compiler-task"):
    return dict(schema_version=1, task_id=task_id, revision=1,
                goal="Compile deterministically", constraints=[], items=items)


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def compile(self, task, budget=16384, role="worker"):
        return compile_context(task, self.root, role, budget)

    def test_multi_hop_mandatory_closure_complete(self):
        task = make_task([
            item("a", mandatory=True, depends_on=["b"]),
            item("b", depends_on=["c"]),
            item("c"),
            item("d", text="d" * 1500),  # independent optional, too big for the budget
        ])
        pack = self.compile(task, budget=2000)
        self.assertEqual(pack["receipt"]["included_ids"], ["a", "b", "c"])
        self.assertIn({"id": "d", "reason": "budget"}, pack["receipt"]["omitted"])
        # No dangling references: every depends_on of an included item is included.
        included = set(pack["receipt"]["included_ids"])
        by_id = {i["id"]: i for i in task["items"]}
        for key in included:
            for dep in by_id[key]["depends_on"]:
                self.assertIn(dep, included)

    def test_shared_dependency_included_once(self):
        task = make_task([
            item("s", text="shared"),
            item("d", mandatory=True, depends_on=["s"]),
            item("e", mandatory=True, depends_on=["s"]),
        ])
        pack = self.compile(task)
        self.assertEqual(pack["receipt"]["included_ids"], ["d", "e", "s"])
        self.assertEqual(pack["context"].count('"id": "s"'), 0)  # canonical uses "id":"s"
        self.assertEqual(pack["context"].count('"id":"s"'), 1)

    def test_missing_dependency_fails_without_pack(self):
        task = make_task([item("a", mandatory=True, depends_on=["absent"])])
        with self.assertRaises(ValidationError):
            check_task(task)
        with self.assertRaises(ValidationError):
            self.compile(task)

    def test_self_cycle_and_long_cycle_rejected(self):
        for items, label in (
            ([item("a", depends_on=["a"])], "self"),
            ([item("a", depends_on=["b"]), item("b", depends_on=["c"]),
              item("c", depends_on=["a"])], "long"),
        ):
            with self.subTest(cycle=label):
                with self.assertRaises(ValidationError):
                    check_task(make_task(items))

    def test_acyclic_long_chain_ok(self):
        items = [item(str(n), depends_on=[str(n - 1)] if n else [],
                      mandatory=(n == 999)) for n in range(1000)]
        task = make_task(items)
        start = time.monotonic()
        pack = self.compile(task, budget=1_000_000)
        elapsed = time.monotonic() - start
        self.assertEqual(len(pack["receipt"]["included_ids"]), 1000)
        self.assertLess(elapsed, 10.0)

    def test_quantity_limit(self):
        items = [item(f"i{n}") for n in range(1001)]
        with self.assertRaises(ValidationError):
            check_task(make_task(items))

    def test_optional_group_is_atomic(self):
        # Optional X depends on optional Y. Budget fits mandatory + X alone
        # but not X + Y: both must be omitted, never X without Y.
        task = make_task([
            item("m", text="m" * 10, mandatory=True),
            item("x", text="x" * 200, depends_on=["y"]),
            item("y", text="y" * 200),
        ])
        wide = self.compile(task, budget=100_000)
        self.assertEqual(wide["receipt"]["included_ids"], ["m", "x", "y"])
        # Measure the mandatory-only context, then set a budget between
        # mandatory+X and mandatory+X+Y.
        mandatory_only = self.compile(
            make_task([item("m", text="m" * 10, mandatory=True)]), budget=100_000)
        base_bytes = mandatory_only["receipt"]["context_bytes"]
        # X row and Y row each add roughly len(text)+overhead; pick a budget
        # that fits one optional row but not two, verified empirically.
        tight = self.compile(task, budget=base_bytes + 260)
        self.assertNotIn("x", tight["receipt"]["included_ids"])
        self.assertNotIn("y", tight["receipt"]["included_ids"])
        reasons = {o["id"]: o["reason"] for o in tight["receipt"]["omitted"]}
        self.assertEqual(reasons["x"], "budget")
        self.assertEqual(reasons["y"], "budget")

    def test_mandatory_closure_before_optional(self):
        task = make_task([
            item("m1", text="m1", mandatory=True, depends_on=["m2"]),
            item("m2", text="m2"),
            item("opt", text="o" * 500),
        ])
        pack = self.compile(task, budget=1500)
        self.assertIn("m1", pack["receipt"]["included_ids"])
        self.assertIn("m2", pack["receipt"]["included_ids"])

    def test_optional_invisible_dependency_omitted_not_failed(self):
        task = make_task([
            item("m", text="m", mandatory=True),
            item("opt", text="opt", depends_on=["hidden"]),
            item("hidden", text="HIDDEN", roles=["admin"]),
        ])
        pack = self.compile(task)
        reasons = {o["id"]: o["reason"] for o in pack["receipt"]["omitted"]}
        self.assertEqual(reasons["opt"], "dependency_not_visible")
        self.assertNotIn("HIDDEN", canonical(pack))

    def test_repeat_compile_identical(self):
        task = make_task([
            item("b", text="b", mandatory=True, depends_on=["a"]),
            item("a", text="a"),
            item("c", text="c" * 100),
        ])
        first = self.compile(task)
        second = self.compile(task)
        self.assertEqual(first, second)
        self.assertEqual(first["pack_sha256"], second["pack_sha256"])

    def test_shuffled_input_order_same_selection_and_context(self):
        items = [
            item("b", text="b", mandatory=True, depends_on=["a"]),
            item("a", text="a"),
            item("c", text="c" * 100),
            item("d", text="d", kind="decision"),
        ]
        task1 = make_task(items)
        shuffled = deepcopy(items)
        random.Random(42).shuffle(shuffled)
        task2 = make_task(shuffled)
        pack1 = self.compile(task1)
        pack2 = self.compile(task2)
        # Selection order and rendered context are stable regardless of input order.
        self.assertEqual(pack1["context"], pack2["context"])
        self.assertEqual(pack1["receipt"], pack2["receipt"])
        # The snapshot hash differs: canonical(task) preserves list order, so
        # the two serializations are genuinely different inputs. Recorded,
        # not hidden: stable selection order != identical pack hash.
        self.assertNotEqual(pack1["snapshot_sha256"], pack2["snapshot_sha256"])


if __name__ == "__main__":
    unittest.main()
