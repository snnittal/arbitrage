from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO
import unittest
from pathlib import Path

from arbitrage.cli import main
from arbitrage.engine import backtest_manifest, evaluate_manifest


ROOT = Path(__file__).resolve().parents[1]


def load_demo() -> dict:
    with (ROOT / "fixtures" / "demo.json").open(encoding="utf-8") as fixture:
        return json.load(fixture, parse_float=str)


def load_corpus() -> dict:
    with (ROOT / "fixtures" / "synthetic_corpus.json").open(encoding="utf-8") as fixture:
        return json.load(fixture, parse_float=str)


class EvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report = evaluate_manifest(load_demo())
        self.by_id = {item["offer_id"]: item for item in self.report["assessments"]}

    def test_only_eligible_current_comparable_offer_is_ranked(self) -> None:
        self.assertEqual(self.report["run"]["ranked_count"], 1)
        self.assertEqual(self.report["ranked_opportunities"][0]["offer_id"], "offer-demo-001")
        self.assertEqual(self.by_id["offer-demo-001"]["status"], "eligible")

    def test_cost_scenarios_use_exact_money_arithmetic(self) -> None:
        result = self.by_id["offer-demo-001"]
        self.assertEqual(result["acquisition_cost"], "86.00")
        self.assertEqual(result["resale_low"], "105.00")
        self.assertEqual(result["resale_base"], "120.00")
        self.assertEqual(result["resale_high"], "128.00")
        self.assertEqual(result["estimated_profit_low"], "-3.80")
        self.assertEqual(result["estimated_profit_base"], "9.70")
        self.assertEqual(result["estimated_profit_high"], "16.90")
        self.assertEqual(result["break_even_resale_value"], "109.22")
        self.assertIn("DOWNSIDE_SCENARIO_NEGATIVE", result["risk_flags"])

    def test_restricted_and_unknown_terms_never_rank(self) -> None:
        restricted = self.by_id["offer-restricted-002"]
        unknown = self.by_id["offer-unknown-003"]
        self.assertEqual(restricted["status"], "rejected")
        self.assertIn("TRANSFER_RESTRICTED", restricted["reason_codes"])
        self.assertFalse(restricted["ranked"])
        self.assertEqual(unknown["status"], "unknown")
        self.assertIn("TRANSFERABILITY_UNKNOWN", unknown["reason_codes"])
        self.assertFalse(unknown["ranked"])

    def test_variant_mismatch_and_asking_prices_are_excluded(self) -> None:
        mismatch = self.by_id["offer-mismatch-004"]
        self.assertEqual(mismatch["status"], "unknown")
        self.assertEqual(mismatch["comparable_sale_count"], 0)
        self.assertEqual(self.by_id["offer-demo-001"]["comparable_sale_count"], 3)
        self.assertNotIn("asking-004", self.by_id["offer-demo-001"]["comparable_sale_ids"])
        self.assertNotIn("sale-wrong-variant", self.by_id["offer-demo-001"]["comparable_sale_ids"])

    def test_expired_and_stale_offers_are_not_ranked(self) -> None:
        self.assertIn("OFFER_EXPIRED", self.by_id["offer-expired-005"]["reason_codes"])
        self.assertEqual(self.by_id["offer-expired-005"]["status"], "rejected")
        self.assertIn("OFFER_STALE", self.by_id["offer-stale-006"]["reason_codes"])
        self.assertEqual(self.by_id["offer-stale-006"]["status"], "unknown")

    def test_repeated_inputs_have_identical_hash(self) -> None:
        first = evaluate_manifest(load_demo())
        second = evaluate_manifest(load_demo())
        self.assertEqual(first["run"]["output_hash"], second["run"]["output_hash"])

    def test_local_synthetic_source_is_required(self) -> None:
        manifest = load_demo()
        manifest["source_mode"] = "external"
        with self.assertRaisesRegex(ValueError, "external sources are disabled"):
            evaluate_manifest(manifest)

    def test_negative_offer_cost_is_rejected(self) -> None:
        manifest = load_demo()
        manifest["offers"][0]["estimated_tax"] = "-1.00"
        with self.assertRaisesRegex(ValueError, "offer cost inputs must be non-negative"):
            evaluate_manifest(manifest)

    def test_cli_emits_json_report(self) -> None:
        output = StringIO()
        fixture_path = ROOT / "fixtures" / "demo.json"
        with redirect_stdout(output):
            exit_code = main(["evaluate", "--source", str(fixture_path)])
        self.assertEqual(exit_code, 0)
        self.assertEqual(json.loads(output.getvalue())["run"]["ranked_count"], 1)

    def test_cli_explain_and_report(self) -> None:
        fixture_path = ROOT / "fixtures" / "demo.json"
        explanation = StringIO()
        with redirect_stdout(explanation):
            explain_code = main([
                "explain", "--source", str(fixture_path), "--offer-id", "offer-restricted-002",
            ])
        self.assertEqual(explain_code, 0)
        self.assertIn("TRANSFER_RESTRICTED", explanation.getvalue())

        report_output = StringIO()
        with redirect_stdout(report_output):
            report_code = main(["report", "--source", str(fixture_path)])
        self.assertEqual(report_code, 0)
        self.assertIn("Ranked candidates: 1", report_output.getvalue())
        self.assertIn("Not ranked:", report_output.getvalue())

    def test_cli_backtest_emits_dated_runs(self) -> None:
        fixture_path = ROOT / "fixtures" / "demo.json"
        output = StringIO()
        with redirect_stdout(output):
            exit_code = main([
                "backtest", "--source", str(fixture_path),
                "--dates", "2026-12-10", "2026-12-18",
            ])
        self.assertEqual(exit_code, 0)
        result = json.loads(output.getvalue())
        self.assertTrue(result["backtest"]["no_look_ahead"])
        self.assertEqual(len(result["runs"]), 2)

    def test_labeled_synthetic_corpus(self) -> None:
        manifest = load_corpus()
        report = evaluate_manifest(manifest)
        assessed = {item["offer_id"]: item for item in report["assessments"]}
        labels = manifest["labels"]
        self.assertGreaterEqual(len(labels), 40)

        confusion = {"true_positive": 0, "false_positive": 0, "true_negative": 0, "false_negative": 0}
        for label in labels:
            actual = assessed[label["offer_id"]]
            self.assertEqual(actual["status"], label["expected_status"], label["offer_id"])
            expected_ranked = label["expected_ranked"]
            actual_ranked = actual["ranked"]
            if expected_ranked and actual_ranked:
                confusion["true_positive"] += 1
            elif expected_ranked:
                confusion["false_negative"] += 1
            elif actual_ranked:
                confusion["false_positive"] += 1
            else:
                confusion["true_negative"] += 1

        self.assertEqual(confusion, {
            "true_positive": 8,
            "false_positive": 0,
            "true_negative": 36,
            "false_negative": 0,
        })
        self.assertEqual(report["run"]["attempted_count"], 44)

    def test_backtest_excludes_future_offers_and_sales(self) -> None:
        manifest = load_demo()
        manifest["offers"] = [manifest["offers"][0], manifest["offers"][1]]
        manifest["offers"][1]["observed_at"] = "2026-12-17"
        manifest["resale_comps"][2]["sold_at"] = "2026-12-17"
        history = backtest_manifest(manifest, ["2026-12-16", "2026-12-18"])
        early, late = history["runs"]
        early_assessment = early["assessments"][0]
        self.assertEqual(early["run"]["attempted_count"], 1)
        self.assertEqual(early_assessment["comparable_sale_count"], 2)
        self.assertEqual(early_assessment["status"], "eligible")
        self.assertEqual(late["run"]["attempted_count"], 2)
        self.assertEqual(late["run"]["ranked_count"], 1)
        self.assertTrue(history["backtest"]["no_look_ahead"])

    def test_backtest_dates_must_be_unique_and_ordered(self) -> None:
        with self.assertRaisesRegex(ValueError, "unique and in ascending order"):
            backtest_manifest(load_demo(), ["2026-12-18", "2026-12-10"])


if __name__ == "__main__":
    unittest.main()