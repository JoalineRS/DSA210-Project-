"""One-day-ahead forecasts of national economic trend visibility.

Run after analyze.py. Fit once on July 2022–March 2023 and evaluate
on April–June 2023. Every predictor uses only dates before the target.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CUTOFF = pd.Timestamp("2023-04-01")
FEATURES = ["national_yesterday", "national_previous_7_mean",
            "istanbul_yesterday", "election_yesterday"]
MODELS = {
    "train_mean": "Training mean",
    "persistence": "Yesterday's share",
    "rolling_7": "Previous 7-day mean",
    "linear_regression": "Linear regression",
}


def make_features(daily):
    """Build rows indexed by the target day, requiring a complete calendar."""
    daily = daily.copy()
    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily[daily["coverage_ok"]].copy()
    national = daily[daily.region == "Türkiye"].set_index("date").sort_index()
    istanbul = daily[daily.region == "Istanbul"].set_index("date").sort_index()
    calendar = pd.date_range("2022-07-01", "2023-06-30", name="date")
    if not national.index.equals(calendar) or not istanbul.index.equals(calendar):
        raise ValueError("Expected complete, unique daily observations for both regions.")
    y = national["economic_pct"]
    return pd.DataFrame({
        "actual": y,
        "national_yesterday": y.shift(1),
        "national_previous_7_mean": y.shift(1).rolling(7).mean(),
        "istanbul_yesterday": istanbul["economic_pct"].shift(1),
        "election_yesterday": national["Election_pct"].shift(1),
    }).dropna()


def evaluate(daily):
    """Fit ordinary least squares without looking ahead; return test forecasts."""
    frame = make_features(daily)
    train = frame.loc[frame.index < CUTOFF]
    test = frame.loc[frame.index >= CUTOFF]
    model = LinearRegression().fit(train[FEATURES], train.actual)
    prediction = pd.DataFrame({
        "actual": test.actual,
        "train_mean": train.actual.mean(),
        "persistence": test.national_yesterday,
        "rolling_7": test.national_previous_7_mean,
        "linear_regression": np.clip(model.predict(test[FEATURES]), 0, 100),
    }, index=test.index)
    periods = {
        "All test days": prediction,
        "Before first round": prediction.loc[prediction.index < "2023-05-14"],
        "First round onward": prediction.loc[prediction.index >= "2023-05-14"],
    }
    metrics = []
    for period, part in periods.items():
        for key, label in MODELS.items():
            metrics.append({
                "period": period, "model": key, "label": label,
                "days": len(part),
                "mae_pp": mean_absolute_error(part.actual, part[key]),
                "rmse_pp": np.sqrt(mean_squared_error(part.actual, part[key])),
                "r2": r2_score(part.actual, part[key]),
            })
    metadata = {
        "target": "National broad economic trend-slot share (%)",
        "train_start": train.index.min().strftime("%Y-%m-%d"),
        "train_end": train.index.max().strftime("%Y-%m-%d"),
        "train_days": len(train),
        "test_start": test.index.min().strftime("%Y-%m-%d"),
        "test_end": test.index.max().strftime("%Y-%m-%d"),
        "test_days": len(test),
        "intercept": float(model.intercept_),
        "coefficients": dict(zip(FEATURES, model.coef_.tolist())),
        "training_mean": float(train.actual.mean()),
    }
    return prediction, pd.DataFrame(metrics), metadata


def make_plot(prediction, metrics):
    """Show daily test predictions and the four models' held-out MAE."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#b9c5c1", "text.color": "#142c32",
                         "axes.labelcolor": "#294a4e", "xtick.color": "#536c6b",
                         "ytick.color": "#536c6b"})
    fig, (ax, bar) = plt.subplots(2, 1, figsize=(10, 7),
                                 gridspec_kw={"height_ratios": [2.1, 1]})
    ax.plot(prediction.index, prediction.actual, color="#234961", label="Observed", linewidth=1.9)
    ax.plot(prediction.index, prediction.linear_regression, color="#b55e37",
            label="Linear regression", linewidth=1.8)
    ax.plot(prediction.index, prediction.rolling_7, color="#167a77",
            label="7-day mean", linewidth=1.3, linestyle="--")
    for date in ["2023-05-14", "2023-05-28"]:
        ax.axvline(pd.Timestamp(date), color="#aa9158", linewidth=1, linestyle=":")
    ax.set_ylim(bottom=0)
    ax.set_xlim(prediction.index.min(), prediction.index.max())
    ax.set_ylabel("Economic trend-slot share (%)")
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.legend(frameon=False, loc="upper left", ncol=3)
    ax.grid(axis="y", alpha=.20)
    ax.set_title("Daily forecasts on the held-out quarter", loc="left", weight="bold")
    all_test = metrics[metrics.period == "All test days"]
    labels = all_test.label.tolist()
    bars = bar.barh(labels, all_test.mae_pp, color=["#aebdbb", "#aebdbb", "#167a77", "#b55e37"])
    bar.bar_label(bars, fmt="%.3f", padding=5)
    bar.invert_yaxis()
    bar.set_xlim(0, all_test.mae_pp.max() * 1.18)
    bar.set_xlabel("Mean absolute error (percentage points; lower is better)")
    bar.set_title("How much error did the model make?", loc="left", weight="bold")
    bar.grid(axis="x", alpha=.18)
    bar.set_axisbelow(True)
    fig.suptitle("Can yesterday's trends anticipate tomorrow's economic attention?",
                 x=.10, ha="left", fontsize=15, fontweight="bold")
    fig.text(.10, .93, "April–June 2023 test data · Dotted vertical lines mark May 14 and 28 election rounds",
             fontsize=10, color="#536c6b")
    fig.tight_layout(rect=(0, 0, 1, .90))
    fig.savefig(RESULTS / "forecast_evaluation.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    daily = pd.read_csv(RESULTS / "daily_attention.csv")
    prediction, metrics, metadata = evaluate(daily)
    prediction.to_csv(RESULTS / "forecast_predictions.csv", float_format="%.9f")
    metrics.to_csv(RESULTS / "forecast_metrics.csv", index=False, float_format="%.9f")
    (RESULTS / "forecast_model.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    make_plot(prediction, metrics)
    print(json.dumps(metadata, indent=2, ensure_ascii=False))
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
