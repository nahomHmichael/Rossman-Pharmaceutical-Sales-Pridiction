import pandas as pd

from forecast import metrics, split


def test_holdout_keeps_dates_together():
    rows = pd.DataFrame(
        {"Date": pd.to_datetime(["2024-01-02", "2024-01-01", "2024-01-02"])}
    )
    train, test = split(rows, 1)
    assert len(train) == 1 and len(test) == 2
    assert train.Date.max() < test.Date.min()


def test_zero_sales_count_in_mae_only():
    assert metrics([0, 10], [20, 5]) == {"MAE": 12.5, "RMSPE": 0.5}


def test_training_artifact_powers_dashboard(tmp_path, monkeypatch):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    from forecast import DEFAULT_DATA, train

    project = Path.cwd()
    scores = train(project / DEFAULT_DATA, 7, tmp_path / "artifacts")
    assert scores["holdout_first_date"] > scores["training_last_date"]
    assert scores["holdout_rows"] > 0
    monkeypatch.chdir(tmp_path)
    # Allow a cold Streamlit startup when other suites share the runner.
    app = AppTest.from_file(
        str(project / "forecast_dashboard.py"), default_timeout=30
    ).run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].label == "Expected sales"
