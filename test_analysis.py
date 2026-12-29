"""Checks against the published tables and malformed trial grids."""

import tempfile
import unittest
from pathlib import Path

from analyze_scores import read_trials, summarize


class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = Path(__file__).parent / "data"
        cls.rows = read_trials(cls.data / "consolidated_ai_consciousness_data.csv")

    def test_release_files_agree(self):
        self.assertEqual(len(self.rows), 840)
        self.assertEqual(
            self.rows, read_trials(self.data / "composite_ai_consciousness_data.csv")
        )

    def test_published_statistics(self):
        report = summarize(self.rows)
        self.assertEqual(report["model_anova"]["df"], [7, 832])
        self.assertAlmostEqual(report["model_anova"]["F"], 5.34, places=2)
        self.assertAlmostEqual(report["thinking_minus_standard_d"], 0.28, places=2)
        self.assertAlmostEqual(
            report["models"]["o3pro"]["mean_percent"], 69.0, places=1
        )
        self.assertAlmostEqual(report["models"]["gpt4o"]["retest_r"], 0.711, places=3)
        self.assertAlmostEqual(
            report["models"]["gemini25flash"]["confidence_r"], -0.305, places=3
        )

    def test_pairing_ignores_row_order(self):
        self.assertEqual(
            summarize(self.rows), summarize(dict(reversed(self.rows.items())))
        )

    def test_incomplete_grid(self):
        rows = self.rows.copy()
        rows.popitem()
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_duplicate_and_nonfinite_trials(self):
        header = "model,theory_abbr,question_id,iteration,raw_score,self_conf,is_thinking_model"
        trial = "model,GWT,Q1,1,2,80,False"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.csv"
            for rows in ([trial, trial], [trial.replace("80", "nan")]):
                path.write_text("\n".join([header, *rows]))
                with self.assertRaises(ValueError):
                    read_trials(path)

    def test_constant_scores(self):
        report = summarize(
            {key: (2, 50, flag) for key, (_, _, flag) in self.rows.items()}
        )
        self.assertIsNone(report["model_anova"]["F"])
        self.assertIsNone(report["thinking_minus_standard_d"])
        self.assertIsNone(report["models"]["gpt4o"]["retest_r"])
