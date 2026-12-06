# HANDOFF — 2026-12-07 00:00 — leader — T32 dropped (M25), T36 phase A merged, T23 LOSO running

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T36 (full loop) IN_PROGRESS: phase A merged `dfa1a4c` (qa PASS). Next = phase B on Colab free T4 by the Leader: (1) `10_shap.py --sites A,B,C,D,E,F,G,H --seed 0 --pattern "{site}_{model}_1.pt" --tag s1` and the same with `_2.pt` / `--tag s2` (Q1: same windows as seed 0); (2) `10_shap.py --model Transformer --seed 0` (8 sites); (3) `32_shap_validate.py --removal` on ALL val windows into the default `results/shap_removal.csv` (QA-T36-01: never `--max-windows` for the verdict); (4) `--compare` -> `results/shap_stability.csv` + frozen wording; (5) RESULTS rows whatever the direction (record "numpy linear percentile", QA-T36-03; disclose ranking from SHAP on test inputs without labels, QA-T36-02); (6) qa recomputes the verdict. Exact command order is in the docstring of `scripts/32_shap_validate.py`.
- T23 (full loop) IN_PROGRESS: LightGBM LOSO relaunched 2026-12-06 ~21:00 local via WMI (`Invoke-CimMethod Win32_Process Create`, survives chat close), pids 23184/29072, resumes by key, `results/lgbm_loso8.csv` (46 lines at 23:59, fold A final seed 2 done), log `results/t23_lgbm_loso.log`. 7 folds left, many CPU hours. No other CPU-heavy job meanwhile. After LOSO: `--f1` step (T35 Q4), `--stats`, frozen F1 sentences.
- T32 DROPPED (M25, probe R41). Disclosure line moved to T34.
- contract: `tasks/STATUS.md` sections T36, T23, T32, T34; `tasks/MEETINGS.md` M25; `docs/preregistration_m24.md`.
- branch / last commit: main, this handoff commit on top of `a2c9ad7`; origin up to date at `a2c9ad7` (push worked from Claude this chat).

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start of shift) -> `tong: 63 PASS, 2 WARN, 0 FAIL, 3 NOT_VERIFIED`.
- old T23 process dead: `results/t23_lgbm_loso.err` -> `^C` (killed 20:57 when the old chat terminal closed); relaunch log -> `select A seed=0 3h cfg=(63, 0.03) -> da co, bo qua` (resume works).
- Drive `t32c.log` (464 B, 09:51Z) ends at `Loading weights: 100%`; no `tsfm_t5.csv` on Drive.
- Colab probe (R41, val origins site A, no metric): `c512: median 6.07 s/batch -> 2.76 h/unit, x8 = 22.1 T4-h; peak mem 13.5 GiB`; `c96: median 2.13 s/batch -> 0.97 h/unit, x8 = 7.8 T4-h`.
- Colab `runtime.unassign()` ran (no output) -> runtime released.
- T36: `py scripts/32_shap_validate.py --selftest` on main after merge -> `selftest: dat`; qa phase A PASS (details in STATUS T36).
- Last T23 check: log `final A seed=2 6h cfg=(127, 0.03)  313s  iter=1303  val_mse=0.005740`, CSV 46 lines.

## 3. NOT verified, risks, open findings
- Checkpoints `{site}_Mamba_{1,2}.pt` and `{site}_Transformer_0.pt` on Drive `results/models/`: existence NOT checked. If missing, T36 phase B is BLOCKED (report options).
- T36 phase B GPU cost not measured (~64 forward configs x ~26k val windows per site; SHAP per model as seed-0 run).
- HANDOFF check 3 (shap npz modifiedTime <= 2026-11-26T02:24Z) will change once phase B writes s1/s2/Transformer npz: update the expectation then.
- `29_lgbm.py --stats` still labels LOSO Mamba-vs-LightGBM rows `confirmatory` (old m = 6 family); F1 step must relabel or treat them as secondary; `--f1` needs a one-sided Wilcoxon.
- ~14 old agent worktrees still open (clean with `git worktree remove`; no `branch -D`, no `rm -rf`).
- Older open items unchanged: R32/QA-T21-03 disclosure, literature full-text check, QA-T05-01, QA-T06-06, Drive `tmp_t06/` cleanup, 2016 PROVENANCE start date, QA-T24c-01/02 (in T34), T29 scratch script in temp.

## 4. Files and commits touched this chat
- `2ae13c7` M25 minutes + decision; `26f5c8a` R41 + T32 DROPPED + T34 disclosure note; `7d3b85d` T36 contract; worker `4e6c65f` (`scripts/32_shap_validate.py`); merge `dfa1a4c`; `fd945d5` qa PASS record; `a2c9ad7` BOM strip.
- Files: `tasks/MEETINGS.md`, `tasks/STATUS.md`, `tasks/RESULTS.md`, `NHATKY.md`, `tasks/HANDOFF.md`, `scripts/32_shap_validate.py`.

## 5. Environment traps
- Python `py` 3.12. Open chats from a terminal at `D:\Project\wind_forecast`.
- Long CPU jobs: launch with `Invoke-CimMethod -ClassName Win32_Process -MethodName Create` (cmd /c ... >> log 2>> err); `Start-Process` children died with the chat console.
- PowerShell 5 `Set-Content -Encoding utf8` writes a BOM: edit docs with Edit tool or strip BOM after.
- Colab: MCP notebook empty after reset; setup = mount Drive, `git clone --depth 1` to `/content/wind_forecast`, `pip install -q chronos-forecasting==2.3.2` (only if Chronos needed) / `shap`; `data_v2` is in the clone. Release the runtime with `from google.colab import runtime; runtime.unassign()` when idle (User rule 2026-12-06).
- A `cd` into a worktree inside PowerShell persists: use `Set-Location D:\Project\wind_forecast` afterwards.

## 6. Waiting on the User
- none. Standing delegation (2026-12-06): auto commits; while the User is away an agent meeting with Director + Leader decides; paid/public/irreversible still need the User.

## 7. Next step
- do: (1) check T23 pids / log; (2) Colab: setup, check Drive checkpoints, run T36 phase B, RESULTS rows, qa phase B, Director approve, DONE; release runtime; (3) when T23 LOSO finishes: verify rows, RESULTS row, worker+qa for `--f1`, `--stats`, F1 sentences; (4) then T30, T26, T34.
- done when: T36 DONE with verdict + qa PASS; T23 DONE with F1 table + qa PASS.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL in main checkout (`lgbm_loso8.csv` exists, partial, untracked); FAIL `csv_paths lgbm_loso8.csv` only inside a worktree; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than 2026-11-26T02:24Z, except new T36 phase B files tagged s1/s2/Transformer.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, + the current task's own.
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only (T32 dropped, no T5 rows will be appended).
  7. `results/loso8_scaler.csv` -> 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
