import json
import os
import unittest
from dataclasses import replace
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from ai_review import URL, request_review, validate_review
from decision import ILLUSTRATIVE_SHOCKS, analyze, compare_portfolios, screen
from project1_fcff import SCENARIOS, equity_bridge, starting_industrial_fcff


class FinancialTests(unittest.TestCase):
    def test_baseline_and_known_answers(self):
        result = analyze()
        self.assertAlmostEqual(starting_industrial_fcff(SCENARIOS[1]), 5612.026)
        self.assertAlmostEqual(result["scenarios"][1]["value_per_share"], 18.21, places=2)
        self.assertAlmostEqual(result["scenarios"][0]["incremental_portfolio_effect"], -0.0022285953)
        self.assertFalse(result["gates"]["low_value_floor"])
        self.assertTrue(result["gates"]["incremental_loss_budget"])
        self.assertEqual(result["maximum_paper_weight"], 0.0)
        self.assertEqual(result, json.loads(Path("visible-output.json").read_text()))

    def test_synthetic_portfolio_arithmetic(self):
        result = screen(10.0, {"Low": 10.1, "Base": 12.0, "High": 20.0})
        self.assertAlmostEqual(result["scenarios"][1]["incremental_portfolio_effect"], 0.01)
        self.assertEqual(result["maximum_paper_weight"], 0.05)
        at_floor = screen(10.0, {"Low": 10.0, "Base": 12.0, "High": 20.0})
        self.assertFalse(at_floor["gates"]["low_value_floor"])

    def test_shared_price_failure(self):
        for price in (None, 0, -1, float("nan"), float("inf")):
            with self.subTest(price=price), self.assertRaisesRegex(ValueError, "shared Ford price"):
                analyze(price)

    def test_bridge_perimeter_failure(self):
        with self.assertRaisesRegex(ValueError, "perimeter"):
            equity_bridge(80000, ford_credit_multiple=1, subtract_ford_credit_debt=True)

    def test_rejects_inherited_distribution_below_reported_cash(self):
        inherited_base = replace(SCENARIOS[1], ford_credit_distribution=1700)
        with self.assertRaisesRegex(ValueError, "below reported first-half distributions"):
            starting_industrial_fcff(inherited_base)

    def test_joint_drawdown_and_relative_loss_limit(self):
        impact = compare_portfolios(ford_return=ILLUSTRATIVE_SHOCKS["F"],
                                    vt_return=ILLUSTRATIVE_SHOCKS["VT"])
        self.assertAlmostEqual(impact["benchmark_return"], -0.07)
        self.assertAlmostEqual(impact["candidate_return"], -0.075)
        self.assertAlmostEqual(impact["incremental_return"], -0.005)
        self.assertFalse(impact["within_loss_budget"])
        equal_moves = compare_portfolios(-0.20, -0.20)
        self.assertAlmostEqual(equal_moves["candidate_return"], -0.07)
        self.assertAlmostEqual(equal_moves["incremental_return"], 0.0)
        self.assertTrue(equal_moves["within_loss_budget"])

    def test_joint_stress_accepts_limit_and_rejects_invalid_shocks(self):
        self.assertTrue(compare_portfolios(-0.25, -0.20)["within_loss_budget"])
        for shock in (-1.001, float("nan"), float("inf")):
            with self.subTest(shock=shock), self.assertRaisesRegex(ValueError, "sleeve returns"):
                compare_portfolios(shock, -0.20)


class ReviewTests(unittest.TestCase):
    def test_valid_review(self):
        review = {"evidence_id": "CREDIT", "question": "How is the equity multiple supported?",
                  "reason": "Request comparable valuation evidence and reconcile funding risk."}
        self.assertEqual(validate_review(json.dumps(review)), review)

    def test_rejects_invented_evidence_and_numeric_claim(self):
        for evidence_id, reason in (("UNKNOWN", "Check the source."), ("FCFF", "Margin is 99%.")):
            with self.subTest(evidence_id=evidence_id), self.assertRaises(ValueError):
                validate_review(json.dumps({"evidence_id": evidence_id,
                                            "question": "What should we verify?", "reason": reason}))

    def test_app_opens_and_invalid_price_halts(self):
        app = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "0%")
        app.number_input[0].set_value(0)
        app.button[0].click().run()
        self.assertIn("finite and positive", app.error[0].value)
        self.assertFalse(app.metric)
        next(button for button in app.button if button.label == "Reset saved price").click().run()
        self.assertFalse(app.error)
        self.assertEqual(app.number_input[0].value, 12.86)
        self.assertEqual(app.metric[0].value, "0%")

    def test_review_disposition_requires_evidence_and_a_diligence_item(self):
        app = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
        app.text_input[0].set_value("Synthetic test fixture")
        app.text_area[0].set_value(json.dumps({
            "evidence_id": "PORTFOLIO",
            "question": "How do both portfolios behave in a joint equity stress?",
            "reason": "Request dated shock assumptions and compare the weighted losses.",
        }))
        next(button for button in app.button if button.label == "Validate pasted review").click().run()
        app.selectbox[0].select("Modify").run()
        self.assertIn("Defer", app.info[0].value)
        app.text_area[1].set_value("Checked the fixed VT funding weight in the saved output.")
        app.text_area[2].set_value("Report both total losses and the difference under the same shock.")
        app.run()
        self.assertIn("Revise", app.info[0].value)

    def test_saved_manual_review_uses_the_exact_baseline_prompt(self):
        app = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
        next(button for button in app.button if button.label == "Replay saved manual review").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertTrue(any("Saved manual review replay" in caption.value for caption in app.caption))
        self.assertEqual(list(app.selectbox[0].options), ["Accept", "Modify", "Reject"])
        self.assertIn("Defer", app.info[0].value)

    def test_purdue_request_contract_without_live_credentials(self):
        response = {"choices": [{"message": {"content": "fixture response"}}]}
        with patch.dict(os.environ, {"GENAI_API_KEY": "fixture-key", "GENAI_MODEL": "fixture-model"}):
            with patch("ai_review.urlopen", return_value=StringIO(json.dumps(response))) as transport:
                self.assertEqual(request_review("exact prompt"), "fixture response")
        request = transport.call_args.args[0]
        self.assertEqual(request.full_url, URL)
        self.assertEqual(request.get_header("Authorization"), "Bearer fixture-key")
        self.assertEqual(json.loads(request.data)["messages"][0]["content"], "exact prompt")

    def test_risk_view_hands_off_the_low_case(self):
        app = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=20).run()
        self.assertEqual([tab.label for tab in app.tabs],
                         ["Committee brief", "Valuation", "Portfolio risk", "AI diligence", "Evidence"])
        metrics = {item.label: item.value for item in app.metric}
        self.assertEqual(metrics["Candidate minus benchmark"], "-50.0 bp")
        app.toggle(key="stress_use_dcf").set_value(True).run()
        self.assertFalse(app.exception)
        metrics = {item.label: item.value for item in app.metric}
        self.assertEqual(metrics["Ford low-case repricing"], "-4.46%")
        self.assertEqual(metrics["Ford paper weight ceiling"], "0%")
