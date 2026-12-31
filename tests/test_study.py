import json
import tempfile
import unittest
from pathlib import Path

from weather_study import study
from weather_study.core import BUDGET, EVAL_YEARS, POLICIES, YEARS


class WeatherStudyTests(unittest.TestCase):
    def test_protocol_mentions_budget_disjoint_years_and_synthetic_data(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["synthetic_field"]["years"], list(YEARS))
        self.assertEqual(protocol["synthetic_field"]["held_out_years"], list(EVAL_YEARS))
        self.assertEqual(protocol["observation_policies"]["budget_cells_per_day"], BUDGET)
        self.assertIn("WeatherBench 2", " ".join(protocol["limitations"]))
        self.assertIn("uniform", protocol["observation_policies"])

    def test_pilot_gate_rejects_failed_persistence_baseline_present(self):
        rows = study.run_all()
        self.assertTrue(study.summarize(rows)["gate_checks"]["pilot_gate_satisfied"])

        rows[0]["budget"] = 1
        gate = study.summarize(rows)["gate_checks"]
        self.assertFalse(gate["persistence_baseline_present"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_infinite_forecast_fails_gate(self):
        rows = study.run_all()
        rows[0]["mse"] = float("inf")
        gate = study.summarize(rows)["gate_checks"]
        self.assertFalse(gate["all_forecasts_finite"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["years_disjoint_dev_eval"])
            self.assertTrue(gate["all_observation_policies_same_budget"])
            self.assertTrue(gate["persistence_baseline_present"])
            self.assertEqual(gate["daily_rows"], len(YEARS) * 365 * (len(POLICIES) + 1))
            self.assertEqual(
                analysis["policies"]["uniform"]["budget_values"], [BUDGET]
            )
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
