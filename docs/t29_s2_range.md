# T29 — S2 range-coverage note (M21 condition 5)

Descriptive only. No causal claim: the numbers below are consistent with a range-coverage failure of the S2 scalers; they do not show that range coverage caused the S2 collapse.

- Script (outside the repo, read-only on `data_v2/`): `C:\Users\User\AppData\Local\Temp\claude\8e7e329b3f27fbe2\3d58e72d-63db-4084-82d2-05357a67ef0c\scratchpad\t29_range.py`, run as `py t29_range.py <repo> <repo>/data_v2` (2026-11-30, commit 9521791).
- Windows: imported from `scripts/27_loso_scaler.py` (`load_all`, `fit_rows`, `fit_scalers`), not copied. S2_DB ends 2020-03-31 23:45, S2_TN ends 2020-06-30 23:45 (`18_fewshot.WINDOWS`), k = 4 weeks = 2688 rows of the target's train split. The script asserts its window min equals the `lo` of the 27 scalers.
- Full-train range = S0 rows (train split of the target, as in `04_data_pipeline.py`).
- Target (`wind_speed`, output scaler `sy`): test values = `y_raw[idx_test]`, all 3 horizons (the scored values).
- Inputs: the 19 W columns; test values = raw rows at `idx_test`.
- Flag: window span < 1e-6, or < 1 % of the train span.

## Table (per target site x window)

y ratio = window span / train span of `wind_speed`. "in ratio" = window span / train span over the 19 W inputs. "% out" = share of test values outside the window [min, max].

| site | window | window ws [min, max] m/s | train ws [min, max] m/s | y ratio | y % test out | in ratio median / max | max % out (col) | max % out, unflagged (col) | flagged |
|---|---|---|---|---|---|---|---|---|---|
| A | S2_DB | [0.02, 11.71] | [0.02, 18.19] | 0.64 | 0.2 | 0.64 / 1.00 | 100.0 (month_sin) | 1.3 (ws_rolling_mean_6h) | month_sin, month_cos |
| A | S2_TN | [0.16, 10.70] | [0.02, 18.19] | 0.58 | 0.6 | 0.58 / 1.00 | 89.0 (month_cos) | 1.3 (ws_rolling_mean_6h) | month_sin, month_cos |
| B | S2_DB | [0.39, 11.10] | [0.02, 19.40] | 0.55 | 9.9 | 0.55 / 1.00 | 100.0 (month_sin) | 12.1 (ws_10m) | month_sin, month_cos |
| B | S2_TN | [0.89, 9.08] | [0.02, 19.40] | 0.42 | 22.0 | 0.42 / 1.00 | 89.0 (month_cos) | 28.7 (ws_rolling_mean_6h) | month_sin, month_cos |
| C | S2_DB | [0.10, 8.54] | [0.02, 14.98] | 0.56 | 11.1 | 0.56 / 1.00 | 100.0 (month_sin) | 15.5 (ws_rolling_mean_6h) | month_sin, month_cos |
| C | S2_TN | [0.10, 8.28] | [0.02, 14.98] | 0.55 | 12.8 | 0.55 / 1.00 | 89.0 (month_cos) | 16.7 (ws_rolling_mean_6h) | month_sin, month_cos |
| D | S2_DB | [0.30, 11.54] | [0.02, 20.93] | 0.54 | 17.8 | 0.54 / 1.00 | 100.0 (month_sin) | 23.2 (ws_rolling_mean_6h) | month_sin, month_cos |
| D | S2_TN | [0.43, 9.87] | [0.02, 20.93] | 0.45 | 29.8 | 0.45 / 1.00 | 89.0 (month_cos) | 43.8 (ws_rolling_mean_6h) | month_sin, month_cos |
| E | S2_DB | [0.18, 9.40] | [0.01, 14.67] | 0.63 | 1.0 | 0.63 / 1.00 | 100.0 (month_sin) | 1.2 (ws_rolling_mean_1h) | month_sin, month_cos |
| E | S2_TN | [0.05, 9.70] | [0.01, 14.67] | 0.66 | 0.6 | 0.66 / 1.00 | 89.0 (month_cos) | 2.3 (ws_rolling_mean_6h) | month_sin, month_cos |
| F | S2_DB | [0.11, 8.24] | [0.02, 17.85] | 0.46 | 18.8 | 0.46 / 1.00 | 100.0 (month_sin) | 21.9 (ws_rolling_mean_6h) | month_sin, month_cos |
| F | S2_TN | [0.78, 14.77] | [0.02, 17.85] | 0.78 | 1.6 | 0.78 / 1.00 | 89.0 (month_cos) | 7.0 (ws_rolling_mean_6h) | month_sin, month_cos |
| G | S2_DB | [0.04, 10.64] | [0.02, 17.95] | 0.59 | 16.1 | 0.59 / 1.00 | 100.0 (month_sin) | 20.8 (ws_rolling_mean_6h) | month_sin, month_cos |
| G | S2_TN | [2.13, 14.64] | [0.02, 17.95] | 0.70 | 8.5 | 0.70 / 1.00 | 89.0 (month_cos) | 14.8 (ws_rolling_mean_6h) | month_sin, month_cos |
| H | S2_DB | [0.14, 16.15] | [0.01, 22.73] | 0.70 | 0.5 | 0.70 / 1.00 | 100.0 (month_sin) | 3.2 (ws_rolling_mean_6h) | month_sin, month_cos |
| H | S2_TN | [3.10, 16.30] | [0.01, 22.73] | 0.58 | 15.6 | 0.58 / 1.00 | 89.0 (month_cos) | 22.3 (ws_rolling_mean_6h) | month_sin, month_cos |

## Observations (descriptive)
- Output scaler: the 4-week `wind_speed` span is 42–78 % of the full-train span at every site and window (window max 8.2–16.3 m/s vs train max 15.0–22.7 m/s). 0.2–29.8 % of the scored test targets fall outside the window [min, max].
- Inputs: in every window, `month_sin` and `month_cos` are near-constant (span < 1 % of train span; minimum input ratio 0.00) because each window lies inside one season; 89–100 % of their test values fall outside the window range. The hour/day cycle columns cover their full range (max ratio 1.00).
- Wind-speed inputs share the target's coverage pattern; the largest out-of-range share among unflagged inputs is mostly `ws_rolling_mean_6h` (1.2–43.8 %).
- Coverage varies by site and window (e.g. A, E low out-of-range share; D S2_TN high). This table alone does not attribute the S2 RMSE collapse to range coverage; a per-site link to S2 RMSE was not tested here.
