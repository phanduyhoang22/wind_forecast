# HANDOFF — 2026-12-07 09:30 — leader — T23 LOSO via Task Scheduler; T30 phase A qa PASS (not merged)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T30 (full loop) QA_PASSED phase A, NOT merged (User: next chat does Director approve -> merge -> push -> phase B on Colab T4). Worker commit `a6030e3` on branch `worktree-agent-ab98b2597e14bfc2a` (worktree `.claude/worktrees/agent-ab98b2597e14bfc2a`); changes only `scripts/30_tsfm.py`, `scripts/27_loso_scaler.py`.
- T23 (full loop) IN_PROGRESS: LightGBM LOSO running as Task Scheduler task `t23_loso` (cmd 9104 -> py 27692 -> python 18088, since 08:54:05, battery conditions disabled, MultipleInstances IgnoreNew). Left: fold G seed 2 6h, fold H. Then: duplicate-key check, RESULTS row, `--stats` on the full CSV, qa, Director approve.
- contracts: `tasks/STATUS.md` sections T30 (full contract 2026-12-07) and T23; `docs/preregistration_m24.md`.
- branch / last commit: main, this handoff commit on top of `934f124`; origin is behind (handoff `1f3403b` push status unknown + `934f124` + this commit not pushed).

## 2. Verified (command -> real output)
- `Get-CimInstance` / `Get-Process -Id 6164` at 08:51:05 -> `Cannot find a process with the process identifier 6164`; `.err` = `^C^C` (4 B, 08:51:05); log untouched since 05:35:10; CSV 98 lines.
- `schtasks /Query /TN t23_loso` 08:53 -> `Status: Queued`; `Win32_Battery` -> `BatteryStatus 1` (on battery), task `DisallowStartIfOnBatteries True`; after User disabled it -> `Status: Running`, `py.exe 27692`, `python.exe 18088` `scripts/29_lgbm.py --setting loso --lag-step 4 --out results/lgbm_loso8.csv`.
- Second `Start-ScheduledTask` (User) -> `LastTaskResult 2147946720` (0x800710E0, refused), `MultipleInstances IgnoreNew`; only python 18088 runs LOSO.
- 09:26 `wc -l results/lgbm_loso8.csv` -> `99`; log `final G seed=2 1h ... -> da co, bo qua`, `final G seed=2 3h cfg=(127, 0.03)  1566s  iter=2115  val_mse=0.003694` (09:20:23).
- `git diff --stat main worktree-agent-ab98b2597e14bfc2a` -> `scripts/27_loso_scaler.py | 82`, `scripts/30_tsfm.py | 86`, 2 files.
- qa (subagent) on `a6030e3`: `selftest 30: dat`, `selftest 27: dat`; old-vs-new default path equal excl `sec` (30: 3x10, 27: 54x14); shift check `61 PASS, 4 WARN, 1 FAIL, 3 NOT_VERIFIED` (FAIL = known `{s1,s2}` + worktree `lgbm_loso8.csv`); checks (4)-(9) PASS; `lgbm_loso8.csv` 98 rows 0 duplicate keys.
- worker: T24 unit A c96 CPU repro vs committed row max abs diff 1.19e-7 m/s (qa did not re-run).

## 3. NOT verified, risks, open findings
- Cause of the 08:51:05 death of pid 6164 unknown; it coincided with a Leader PowerShell process query. While LOSO runs, check only via Bash (`ps -W`, `wc -l`, `tail`).
- Drive checks (2) `runs.csv` and (3) `shap_*.npz` not run this chat.
- QA-T30-01 info: 2016 set starts 2016-01-02 00:00 (2016-01-01 missing) -> first origin 2016-01-07 07:45; disclose in RESULTS/paper. QA-T30-02 low: `--data-dir` ignored in 2016 mode -> use default. QA-T30-03 low: schema check after compute. QA-T30-04 info: never `--stats` on `loso8_2016.csv`.
- Phase B decision (Leader): Mamba-W 2016 skill uses `pers_RMSE` from `tsfm_2016.csv` (same origins); `loso8_2016.csv` has no `pers_RMSE`.
- GPU (autocast fp16) behaviour of the 2016 path not checked.
- LOSO slowed by worker/qa CPU runs (G seed 2 3h took 1566 s vs ~450 s).
- Old items unchanged: shift-check false FAIL `{s1,s2}` (R43); ~16 old worktrees (clean with `git worktree remove`, no `branch -D`, no `rm -rf`); R32/QA-T21-03, literature full-text, QA-T05-01, QA-T06-06, Drive `tmp_t06/`, QA-T24c-01/02 (T34); scratch `C:\Users\User\AppData\Local\Temp\claude\s\184352850242\scratchpad\t30\` (worker/qa smoke, delete when done).

## 4. Files and commits touched this chat
- `934f124` docs(T30): full contract; T23 LOSO relaunched via Task Scheduler (`tasks/STATUS.md`).
- `a6030e3` (worker branch, not merged): `scripts/30_tsfm.py`, `scripts/27_loso_scaler.py`.
- This handoff commit: `tasks/STATUS.md` (T30 QA_PASSED line, T23 lines), `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- `!` commands run in Git Bash: prefix Windows `/`-option tools with `MSYS_NO_PATHCONV=1` (e.g. `schtasks`); PowerShell one-liners in single quotes so `$` is not expanded.
- Task Scheduler task `t23_loso` exists (ONCE 23:59 trigger, IgnoreNew); delete after LOSO ends: `MSYS_NO_PATHCONV=1 schtasks /Delete /TN t23_loso /F`. Never start it twice by hand; IgnoreNew protects only while it runs.
- Keep the laptop on the charger (05:35 stop may have been battery).
- Claude cannot `git push` or launch detached jobs in auto mode; the User runs them with `! <command>`.
- Python `py` 3.12. PowerShell 5 `Set-Content -Encoding utf8` writes BOM: edit docs with Edit tool.
- Colab: MCP notebook empty after reset; setup = mount Drive, `git clone --depth 1` (needs T30 merged AND pushed first), `pip install -q` deps; free T4 only; release runtime when idle.

## 6. Waiting on the User
- Push: `! git push origin main` after the merge (and for `934f124` + this commit).

## 7. Next step
- do: (1) Director APPROVE T30 phase A (qa PASS recorded) -> merge `worktree-agent-ab98b2597e14bfc2a` into main, record merge commit in STATUS, remove worker + qa worktrees; User pushes. (2) Phase B on Colab T4: `py scripts/30_tsfm.py --origins 2016` (Bolt c512 + c96, 8 sites) and `py scripts/27_loso_scaler.py --origins 2016` (24 `losoW8_*` checkpoints, S0/S1), default `--data-dir`, resumable, Drive outputs -> `results/tsfm_2016.csv`, `results/loso8_2016.csv`; RESULTS rows; qa; Director. (3) T23: when LOSO ends -> duplicate-key check, RESULTS row, `--stats`, qa, Director; delete task `t23_loso`. (4) Then T26, T34.
- done when: T30 phase B rows qa PASS + Director APPROVE; T23 DONE with full LOSO + qa PASS.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line (in a worktree also `csv_paths lgbm_loso8.csv`); read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than the T36 phase B files (s1/s2/Transformer, 2026-12-07); seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, `f1_stats.csv`, T36 outputs (`shap_removal.csv`, `shap_stability.csv`, `shap_importance_*` and `shap_temporal_*` s1/s2/Transformer), + the current task's own (`tsfm_2016.csv`, `loso8_2016.csv`, `lgbm_loso8.csv`).
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` -> 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` -> no duplicate (stage, strategy, fold, test_site, model, seed, horizon, num_leaves, learning_rate, lag_step) keys; line count only grows (>= 99).
  10. T30 phase B: `results/tsfm_2016.csv` 48 rows (8 sites x 2 contexts x 3 h) all `origins=2016`, first origin 2016-01-07 07:45; `results/loso8_2016.csv` 144 rows (8 folds x 3 seeds x 2 scalers x 3 h), no duplicate keys; no 2016 data in any fit.
