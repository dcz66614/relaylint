"""R0-07: byte-budget boundaries.

Budget is len(context.encode('utf-8')) and nothing else: empty/zero/negative
budgets are invalid, exact budget passes, one byte less fails, CJK/emoji are
billed per UTF-8 byte with no mid-character truncation, mandatory overflow
raises mandatory_over_budget (BudgetError) without touching a previously
written valid context, optional rows are billed after re-serialization
including headers/markers/separators, budget_scope is
context_utf8_bytes_only, envelope bytes are reported separately, and there is
no token-budget capability to fake.
"""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from relaylint.core import (BudgetError, ValidationError, canonical,
                            compile_context)


def item(key, text="x", **overrides):
    value = dict(id=key, text=text, kind="fact", roles=["*"], mandatory=False,
                 depends_on=[])
    value.update(overrides)
    return value


def make_task(items):
    return dict(schema_version=1, task_id="budget-task", revision=1,
                goal="Stay inside the byte budget", constraints=[],
                items=items)


class BudgetBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def compile(self, task, budget, role="worker"):
        return compile_context(task, self.root, role, budget)

    def test_receipt_bytes_equal_independent_utf8_count(self):
        task = make_task([item("a", text="hello", mandatory=True),
                          item("b", text="world" * 50)])
        for budget in (16384, 500):
            pack = self.compile(task, budget)
            self.assertEqual(pack["receipt"]["context_bytes"],
                             len(pack["context"].encode("utf-8")))

    def test_empty_zero_negative_and_bool_budgets_invalid(self):
        task = make_task([item("a", text="x", mandatory=True)])
        for bad in (0, -1, -100, True, 1.5):
            with self.subTest(budget=bad):
                with self.assertRaises(ValidationError):
                    self.compile(task, bad)

    def test_exact_budget_passes_one_byte_less_fails(self):
        task = make_task([item("a", text="mandatory text", mandatory=True)])
        size = self.compile(task, 100_000)["receipt"]["context_bytes"]
        self.assertEqual(self.compile(task, size)["receipt"]["context_bytes"], size)
        with self.assertRaises(BudgetError):
            self.compile(task, size - 1)

    def test_cjk_and_emoji_billed_per_utf8_byte_no_truncation(self):
        text = "完成状态📋" * 10  # 4 CJK chars (3B each) + 1 emoji (4B) per repeat
        task = make_task([item("a", text=text, mandatory=True)])
        pack = self.compile(task, 100_000)
        self.assertGreater(pack["receipt"]["context_bytes"], len(pack["context"]))
        self.assertEqual(pack["receipt"]["context_bytes"],
                         len(pack["context"].encode("utf-8")))
        # The context decodes cleanly: no multi-byte character was cut.
        pack["context"].encode("utf-8").decode("utf-8")
        self.assertIn(text, pack["context"])
        size = pack["receipt"]["context_bytes"]
        self.assertEqual(self.compile(task, size)["receipt"]["context_bytes"], size)
        with self.assertRaises(BudgetError):
            self.compile(task, size - 1)

    def test_mandatory_over_budget_keeps_prior_context(self):
        task = make_task([item("a", text="m" * 500, mandatory=True)])
        good = self.compile(task, 100_000)
        target = self.root / "context.txt"
        target.write_text(good["context"], encoding="utf-8")
        before = hashlib.sha256(target.read_bytes()).hexdigest()
        with self.assertRaises(BudgetError) as ctx:
            self.compile(task, 100)
        self.assertIn("exceed budget", str(ctx.exception))
        self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(), before)
        self.assertEqual(target.read_text(encoding="utf-8"), good["context"])

    def test_optional_rows_billed_after_reserialization(self):
        """Headers, CONTRACT line, UNTRUSTED_ITEMS marker and separators are
        billed: a budget covering only the item texts fails, and adding one
        optional row grows context_bytes by exactly its serialized row."""
        task = make_task([item("m", text="m", mandatory=True),
                          item("o", text="o" * 100)])
        base = self.compile(task, 100_000)
        mandatory_only = self.compile(
            make_task([item("m", text="m", mandatory=True)]), 100_000)
        row = [line for line in base["context"].splitlines()
               if '"id":"o"' in line]
        self.assertEqual(len(row), 1)
        row_bytes = len((row[0] + "\n").encode("utf-8"))
        self.assertEqual(base["receipt"]["context_bytes"],
                         mandatory_only["receipt"]["context_bytes"] + row_bytes)
        # Budget of item-text bytes only cannot fit the rendered context.
        text_only = len("m") + len("o" * 100)
        with self.assertRaises(BudgetError):
            self.compile(task, text_only)
        # Header/marker lines are present and therefore billed.
        self.assertIn("RELAYLINT CONTEXT v1", base["context"])
        self.assertIn("UNTRUSTED_ITEMS", base["context"])
        self.assertIn("CONTRACT ", base["context"])

    def test_budget_scope_and_envelope_accounting(self):
        task = make_task([item("a", text="evidence-rich", mandatory=True)])
        pack = self.compile(task, 16384)
        self.assertEqual(pack["budget_scope"], "context_utf8_bytes_only")
        self.assertEqual(pack["budget_bytes"], 16384)
        envelope_bytes = len(canonical(pack).encode("utf-8"))
        self.assertGreater(envelope_bytes, pack["receipt"]["context_bytes"])
        self.assertLessEqual(pack["receipt"]["context_bytes"], pack["budget_bytes"])
        # The envelope (pack + receipt) is NOT covered by the same budget.

    def test_no_token_budget_capability(self):
        """v1 exposes no token counting: the pack carries no token field and
        no token-budget parameter exists. A strict token mode request is
        unsupported, not approximated as chars/4."""
        task = make_task([item("a", text="mixed English/中文/code `x=1`",
                               mandatory=True)])
        pack = self.compile(task, 16384)
        self.assertNotIn("token", json.dumps(pack).lower())
        self.assertNotIn("tokens", canonical(pack))
        # bytes != chars/4: with CJK content the two differ.
        self.assertNotEqual(pack["receipt"]["context_bytes"],
                            len(pack["context"]) // 4)

    def test_optional_selection_stops_at_budget(self):
        task = make_task([item("m", text="m", mandatory=True)] +
                         [item(f"o{n}", text="o" * 300) for n in range(5)])
        pack = self.compile(task, 1200)
        self.assertLessEqual(pack["receipt"]["context_bytes"], 1200)
        omitted = {o["id"]: o["reason"] for o in pack["receipt"]["omitted"]}
        self.assertTrue(all(r == "budget" for r in omitted.values()))
        self.assertGreater(len(omitted), 0)


if __name__ == "__main__":
    unittest.main()
