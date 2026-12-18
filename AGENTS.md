# Working on Rossman-Pharmaceutical-Sales-Pridiction

Keep each date on one side of the holdout. Exclude observed customer counts from predictions. Compare identical stores and dates against the weekday median. Keep models local.

## Local checks

After the README setup, run from the repository root.

```sh
uv run --frozen pytest -q
```

The [verification workflow](.github/workflows/forecast.yml) retains `artifacts/metrics.json` for seven days after a successful run. Report skipped integration checks separately.
