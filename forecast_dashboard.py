"""Streamlit demo for the locally trained Rossmann forecast."""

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
    st.metric("Expected sales", f"{predict(joblib.load(path), rows)[0]:,.0f}")
