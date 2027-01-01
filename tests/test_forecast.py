import json
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from forecast import evaluate, make_features, FEATURES, CUTOFF


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily = pd.read_csv(ROOT / "results/daily_attention.csv")
        cls.prediction, cls.metrics, cls.meta = evaluate(cls.daily)

    def test_calendar_and_lagged_features(self):
        frame = make_features(self.daily)
        self.assertEqual(len(frame), 358)
        self.assertEqual(self.meta["train_days"], 267)
        self.assertEqual(self.meta["test_days"], 91)
        self.assertEqual(self.prediction.index.min(), CUTOFF)
        self.assertEqual(self.prediction.index.max(), pd.Timestamp("2023-06-30"))
        national = self.daily[self.daily.region == "Türkiye"].set_index("date")
        city = self.daily[self.daily.region == "Istanbul"].set_index("date")
        for date, row in frame.iterrows():
            yesterday = (date - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            window_start = (date - pd.Timedelta(days=7)).strftime("%Y-%m-%d")
            self.assertAlmostEqual(row.national_yesterday, national.loc[yesterday, "economic_pct"])
            self.assertAlmostEqual(row.national_previous_7_mean, national.loc[window_start:yesterday, "economic_pct"].mean())
            self.assertAlmostEqual(row.istanbul_yesterday, city.loc[yesterday, "economic_pct"])
            self.assertAlmostEqual(row.election_yesterday, national.loc[yesterday, "Election_pct"])
            self.assertAlmostEqual(row.actual, national.loc[date.strftime("%Y-%m-%d"), "economic_pct"])

    def test_future_targets_cannot_change_earlier_forecasts_or_fit(self):
        changed = self.daily.copy()
        future = changed.date >= "2023-05-01"
        changed.loc[future, ["economic_pct", "Election_pct"]] = 99.0
        predictions, _, meta = evaluate(changed)
        self.assertEqual(meta["coefficients"], self.meta["coefficients"])
        self.assertEqual(meta["intercept"], self.meta["intercept"])
        # Target-day data are unavailable at prediction time, including May 1.
        earlier = predictions.index <= "2023-05-01"
        pd.testing.assert_frame_equal(
            predictions.loc[earlier].drop(columns="actual"),
            self.prediction.loc[earlier].drop(columns="actual"))

    def test_saved_outputs_and_comparison(self):
        self.assertTrue(self.prediction.linear_regression.between(0, 100).all())
        self.assertEqual(len(self.metrics), 12)
        np.testing.assert_allclose(
            self.prediction.train_mean, self.meta["training_mean"])
        all_test = self.metrics[self.metrics.period == "All test days"].set_index("model")
        self.assertAlmostEqual(all_test.loc["linear_regression", "mae_pp"], 0.659814, places=5)
        self.assertAlmostEqual(all_test.loc["linear_regression", "rmse_pp"], 0.982082, places=5)
        saved = pd.read_csv(ROOT / "results/forecast_predictions.csv", parse_dates=["date"]).set_index("date")
        pd.testing.assert_frame_equal(saved, self.prediction, check_freq=False, atol=1e-8)
        saved_metrics = pd.read_csv(ROOT / "results/forecast_metrics.csv")
        pd.testing.assert_frame_equal(saved_metrics, self.metrics, atol=1e-8)
        saved_meta = json.loads((ROOT / "results/forecast_model.json").read_text(encoding="utf-8"))
        self.assertEqual(saved_meta["train_days"], self.meta["train_days"])
        self.assertEqual(set(saved_meta["coefficients"]), set(FEATURES))
        np.testing.assert_allclose(list(saved_meta["coefficients"].values()), list(self.meta["coefficients"].values()))


if __name__ == "__main__":
    unittest.main()
