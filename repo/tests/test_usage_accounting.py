"""R2-03: provider usage normalisation and cost accounting (AC-32)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from relaylint import usage  # noqa: E402

PROVIDERS = REPO / "evals" / "providers"


class TestUsageAccounting(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads((PROVIDERS / "price-snapshot.json").read_text(encoding="utf-8"))
        self.samples = json.loads((PROVIDERS / "mock_samples.json").read_text(encoding="utf-8"))

    def test_ac32_hand_computed_total(self):
        """AC-32: main 2.2 + auxiliary 0.6 + failed retry 1.0 = 3.8, labelled mock."""
        self.assertEqual(self.samples["source_label"], "mock")
        normalised = [usage.normalize_usage(c["raw"], "mock-provider",
                                            request_id=c["request_id"],
                                            source_label="mock")
                      for c in self.samples["calls"]]
        # failed-retry flag is carried on the call record, not the raw usage
        normalised[2]["retries_and_failed_requests"] = 1
        total = usage.aggregate_calls(normalised, self.snapshot)
        self.assertEqual(total["observable_cost"], 3.8)
        self.assertEqual(total["retries_and_failed_requests"], 1)
        self.assertEqual(total["token_totals"]["input_new_tokens"], 200)  # 100 main + 100 retry
        self.assertEqual(total["token_totals"]["input_cached_tokens"], 200)
        self.assertEqual(total["token_totals"]["output_tokens"], 50)
        self.assertFalse(total["cost_complete"])  # system prefix / tool schema unobserved
        self.assertIn("system_prefix_tokens", total["unobserved_components"])

    def test_cached_not_double_counted(self):
        n = usage.normalize_usage({"input_tokens": 300, "prompt_cached_tokens": 200,
                                   "output_tokens": 50}, "mock-provider")
        self.assertEqual(n["input_total_tokens"], 300)
        self.assertEqual(n["input_cached_tokens"], 200)
        self.assertEqual(n["input_new_tokens"], 100)  # total - cached, not total + cached
        cost = usage.observable_cost(n, self.snapshot)
        self.assertEqual(cost["observable_cost"], 2.2)

    def test_missing_usage_is_unknown_not_zero(self):
        n = usage.normalize_usage(None, "mock-provider")
        self.assertIsNone(n["input_total_tokens"])
        cost = usage.observable_cost(n, self.snapshot)
        self.assertIsNone(cost["observable_cost"])
        self.assertFalse(cost["cost_complete"])

    def test_missing_price_is_unknown_not_zero(self):
        n = usage.normalize_usage({"input_tokens": 300, "output_tokens": 50}, "mock-provider")
        cost = usage.observable_cost(n, None)
        self.assertIsNone(cost["observable_cost"])

    def test_zero_usage_is_real_zero(self):
        n = usage.normalize_usage({"input_tokens": 0, "output_tokens": 0}, "mock-provider")
        cost = usage.observable_cost(n, self.snapshot)
        self.assertEqual(cost["observable_cost"], 0.0)

    def test_cache_write_and_openai_style_keys(self):
        n = usage.normalize_usage({"prompt_tokens": 500, "prompt_cached_tokens": 100,
                                   "cache_creation_input_tokens": 50,
                                   "completion_tokens": 20}, "mock-provider")
        self.assertEqual(n["input_new_tokens"], 400)
        self.assertEqual(n["cache_write_tokens"], 50)
        self.assertEqual(n["output_tokens"], 20)

    def test_redaction_and_subscription_quota(self):
        raw = {"input_tokens": 10, "output_tokens": 5, "api_key": "sk-secret-123",
               "authorization": "Bearer x"}
        n = usage.normalize_usage(raw, "mock-provider")
        self.assertEqual(n["raw_usage_redacted"]["api_key"], "[REDACTED]")
        self.assertNotIn("sk-secret-123", json.dumps(n["raw_usage_redacted"]))
        q = usage.subscription_quota_to_cost(quota_percent_used=40)
        self.assertIsNone(q["observable_cost_usd"])

    def test_sizes_keep_bytes_and_tokens_separate(self):
        sizes = usage.measure_sizes("héllo", envelope={"context": "héllo"})
        self.assertEqual(sizes["context_bytes"], 6)  # é is 2 bytes
        self.assertIsNone(sizes["tokens"])
        self.assertGreater(sizes["wire_bytes"], sizes["context_bytes"])


if __name__ == "__main__":
    unittest.main()
