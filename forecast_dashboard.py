"""Streamlit demo for the locally trained Rossmann forecast."""

import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from forecast import predict

st.title("Rossmann sales forecast")
path = Path("artifacts/model.joblib")
if not path.is_file():
    st.error("Run uv run python forecast.py first.")
    st.stop()
store = st.number_input("Store number", min_value=1, value=1)
date = st.date_input("Forecast date")
opened = st.checkbox("Store open", value=True)
promo = st.checkbox("Promotion")
holiday = st.checkbox("School holiday")
if st.button("Forecast"):
    rows = pd.DataFrame(
        [
            {
                "Store": store,
                "Date": date,
                "Open": int(opened),
                "Promo": int(promo),
                "SchoolHoliday": int(holiday),
            }
        ]
    )
    model = joblib.load(path)
    estimate = predict(model, rows)[0]
    alternate = predict(model, rows.assign(Promo=int(not promo)))[0]
    st.metric("Expected sales", f"{estimate:,.0f}")
    st.metric("With promotion switched " + ("off" if promo else "on"), f"{alternate:,.0f}", delta=f"{alternate-estimate:+,.0f}")
    st.caption("This difference compares model predictions and does not estimate a causal effect.")

metrics = path.with_name("metrics.json")
if metrics.is_file():
    report = json.loads(metrics.read_bytes())
    st.subheader("Holdout errors")
    st.caption(f'{report["holdout_rows"]} rows from {report["holdout_first_date"]}. Lower is better.')
    scores = pd.DataFrame.from_dict(report["scores"], orient="index")
    scores["RMSPE (%)"] = 100 * scores.pop("RMSPE")
    st.dataframe(scores.round(2))
