# Rossmann store sales forecasting

Compare three forecasts on one chronological holdout and explore predictions in Streamlit.

## Reproduce the forecasting demo

From the repository root, run:

```text
uv sync --frozen --python 3.12
uv run pytest
uv run python forecast.py
uv run streamlit run forecast_dashboard.py
```

The default input is the existing dashboard sample. Use `--data` for a compatible
Rossmann training CSV and `--holdout-days` to configure the number of held-out
observed dates. All stores on the same date stay on the same side of the split.
The seasonal baseline uses training-only medians per store and weekday with a
global fallback. Ridge and random forest get the same known-in-advance calendar
and promotion features. Customer counts are deliberately excluded. Closed dates
receive zero forecasts. MAE includes all rows, while RMSPE excludes zero actuals
and is reported as a fraction.

Training writes the random forest model and metrics to `artifacts/`. Only load a
model generated locally from a trusted checkout. The demo model is fixed in
advance, so the holdout remains an evaluation set. The old LSTM and Prophet
explorations remain available as experiments outside the supported demo runtime.

```text
docker build -f Dockerfile.forecast -t rossmann-forecast .
docker run --rm -p 8501:8501 rossmann-forecast
```

The demo trains on the first 10 stores in sorted order. Pass --all-stores to train
on the entire input.

With the bundled input and the default 28-date holdout (July 4–31, 2015,
280 rows), the demo produced:

| Model | MAE | RMSPE |
| --- | ---: | ---: |
| Store and weekday median | 871.60 | 21.36% |
| Ridge | 1539.10 | 39.33% |
| Random forest | 506.03 | 12.05% |

These metrics describe the bounded demo. Run with all stores and multiple
chronological folds before drawing a general conclusion about model quality.

## Original project notes


**Table of Contents**

- [Rossmann-Pharmaceuticals-Sales-Prediction](#rossmann-pharmaceuticals-sales-prediction)
  - [Overview](#overview)
  - [Scenario](#scenario)
  - [Approach](#approach)
  - [Project Structure](#project-structure)
    - [data:](#data)
    - [models:](#models)
    - [notebooks:](#notebooks)
    - [tests:](#tests)
    - [logs:](#logs)
    - [root folder](#root-folder)
  - [Installation guide](#installation-guide)

## Overview

This repository is used for week 3 challenge of 10Academy.

## Scenario

You work at Rossmann Pharmaceuticals as a Machine Learning Engineer. The finance team
wants to forecast sales in all their stores across several cities six weeks ahead of time.
Managers in individual stores rely on their years of experience as well as their personal
judgement to forecast sales.

The data team identified factors such as promotions, competition, school and state holidays,
seasonality, and locality as necessary for predicting the sales across the various stores.

Your job is to build and serve an end-to-end product that delivers this prediction to analysts
in the finance team.

## Approach

The project is divided and implemented by the following phases

- Exploration of customer purchasing behavior
- Prediction of store sales
  - Machine learning approach
  - Deep Learning approach
- Serving predictions on a web interface

## Project Structure

The repository has a number of files including python scripts, jupyter notebooks and text files. Here is their structure with a brief explanation.

### data:

- the folder where the dataset csv files are stored

### .github:

- the folder where github actions and CML workflow is integrated

### .dvc:

- the folder where dvc is managed and configured for remote data version control

### models:

- the folder where model pickle files and model reference csv files are stored

### notebooks:

- `data_exploration.ipynb`: a jupyter notebook for exploring the data
- `data_cleaning.ipynb`: a jupyter notebook for preprocessing the data for ML and further analysis
- `deep_learning.ipynb`: a jupyter notebook training an LSTM model for forecasting purpose
- `ML_modeling.ipynb`: a jupyter notebook training an Regression models for prediction purpose

### tests:

- the folder containing unit tests for components in the scripts

### root folder

- `requirements.txt`: a text file lsiting the projet's dependancies
- `travis.yml`: a configuration file for Travis CI
- `app.py`: entry file for the streamlit application
- `setup.py`: a configuration file for installing the scripts as a package
- `README.md`: Markdown text with a brief explanation of the project and the repository structure.

## Installation guide

```
git clone  https://github.com/nahomHmichael/Rossman-Pharmaceutical-Sales-Pridiction
pip install -r requirements.txt
```
