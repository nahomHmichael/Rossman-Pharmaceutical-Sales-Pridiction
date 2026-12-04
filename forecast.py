"""Train and evaluate forecasts on a common chronological holdout."""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

DEFAULT_DATA = Path("dashboard/datasets/train_sample.csv")
FEATURES = ["Store", "weekday", "month", "year", "Promo", "SchoolHoliday"]


def split(rows, days):
    dates = rows.Date.drop_duplicates().sort_values()
    if not 0 < days < len(dates):
        raise ValueError("holdout must leave at least one training date")
    cutoff = dates.iloc[-days]
    return rows[rows.Date < cutoff], rows[rows.Date >= cutoff]


def metrics(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    error = actual - predicted
    nonzero = actual != 0
    return {
        "MAE": float(np.mean(abs(error))),
        "RMSPE": float(np.sqrt(np.mean((error[nonzero] / actual[nonzero]) ** 2)))
        if nonzero.any()
        else None,
    }


def features(rows):
    date = pd.to_datetime(rows.Date, errors="raise")
    return rows.assign(
        weekday=date.dt.dayofweek, month=date.dt.month, year=date.dt.year
    )[FEATURES]


def predict(model, rows):
    estimate = np.maximum(0, model.predict(features(rows)))
    return np.where(rows.Open.astype(int) == 0, 0, estimate)


def train(data, holdout_days, output, *, max_stores=10):
    rows = pd.read_csv(data, parse_dates=["Date"])
    if rows.empty or rows.Date.isna().any() or rows.duplicated(["Store", "Date"]).any():
        raise ValueError("expected nonempty sales with unique store/date keys")
    if max_stores is not None:
        stores = sorted(rows.Store.unique())[:max_stores]
        rows = rows[rows.Store.isin(stores)]
    before, after = split(rows, holdout_days)
    opened = before[before.Open == 1]
    if opened.empty:
        raise ValueError("training requires open-store observations")
    weekday = opened.assign(weekday=opened.Date.dt.dayofweek)
    medians = weekday.groupby(["Store", "weekday"]).Sales.median()
    lookup = pd.MultiIndex.from_arrays([after.Store, after.Date.dt.dayofweek])
    baseline = medians.reindex(lookup).fillna(opened.Sales.median()).to_numpy()
    scores = {
        "seasonal_store_weekday": metrics(
            after.Sales, np.where(after.Open == 0, 0, baseline)
        )
    }
    models = {
        "ridge": Ridge(),
        "random_forest": RandomForestRegressor(
            n_estimators=50, max_depth=12, random_state=42, n_jobs=1
        ),
    }
    for name, model in models.items():
        model.fit(features(opened), opened.Sales)
        scores[name] = metrics(after.Sales, predict(model, after))
    selected = "random_forest"
    result = {
        "training_last_date": str(before.Date.max().date()),
        "holdout_first_date": str(after.Date.min().date()),
        "holdout_rows": len(after),
        "stores": int(rows.Store.nunique()),
        "scores": scores,
        "artifact_model": selected,
    }
    output.mkdir(parents=True, exist_ok=True)
    joblib.dump(models[selected], output / "model.joblib")
    (output / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--holdout-days", type=int, default=28)
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    parser.add_argument("--all-stores", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            train(
                args.data,
                args.holdout_days,
                args.output,
                max_stores=None if args.all_stores else 10,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
