# HANDOFF — 2026-12-07 14:35 — director — T30 phase A APPROVE

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T30 (full loop): phase A Director APPROVE 2026-12-07 (decision line in `tasks/STATUS.md` section T30), NOT merged yet. Worker commit `a6030e3` on branch `worktree-agent-ab98b2597e14bfc2a` (worktree `.claude/worktrees/agent-ab98b2597e14bfc2a`); changes only `scripts/30_tsfm.py`, `scripts/27_loso_scaler.py`.
- T23 (full loop) IN_PROGRESS: LightGBM LOSO running as Task Scheduler task `t23_loso` (python 18088 since 08:54:05). Left: fold H seeds 1-2 (seed 0 done).
- contracts: `tasks/STATUS.md` sections T30 and T23; `docs/preregistration_m24.md`.
- branch / last commit: main, this handoff commit on top of `6af259b`. Push status of `934f124`, `6af259b` and this commit unknown (User pushes).

## 2. Verified (command -> real output)
- `sed -n 493,512p tasks/STATUS.md` -> T30 status `QA_PASSED phase A ... qa PASS AC1-4, AC6 (Drive checks 2-3 NOT_VERIFIED, Leader to run)`.
- `git log --oneline -1 worktree-agent-ab98b2597e14bfc2a` -> `a6030e3 feat(T30): 2016 origin set and data-set tag in resume key/--out (QA-T24-03/04)`.
- 14:35 `wc -l results/lgbm_loso8.csv` -> `103`; log tail `final H seed=0 6h cfg=(127, 0.03)  302s  iter=1889  val_mse=0.006024`.
- Director did not re-run selftests or the shift check (approval based on the qa evidence recorded in STATUS).

## 3. NOT verified, risks, open findings
- Drive checks (2) `runs.csv` and (3) `shap_*.npz` still not run.
- QA-T30-01 info: 2016 set starts 2016-01-02 00:00 -> first origin 2016-01-07 07:45; disclose in RESULTS/paper. QA-T30-02 low: `--data-dir` ignored in 2016 mode -> use default. QA-T30-03 low: schema check after compute. QA-T30-04 info: never `--stats` on `loso8_2016.csv`.
- Phase B decision (Leader): Mamba-W 2016 skill uses `pers_RMSE` from `tsfm_2016.csv` (same origins).
- GPU (autocast fp16) behaviour of the 2016 path not checked.
- Cause of the 08:51:05 death of LOSO pid 6164 unknown; while LOSO runs, check only via Bash (`ps -W`, `wc -l`, `tail`), not PowerShell process queries.
- Old items unchanged: shift-check false FAIL `{s1,s2}` (R43); ~16 old worktrees (`git worktree remove`, no `branch -D`, no `rm -rf`); R32/QA-T21-03, literature full-text, QA-T05-01, QA-T06-06, Drive `tmp_t06/`, QA-T24c-01/02 (T34); scratch `C:\Users\User\AppData\Local\Temp\claude\s\184352850242\scratchpad\t30\`.

## 4. Files and commits touched this chat
- `tasks/STATUS.md` (T30 Director APPROVE line), `NHATKY.md`, `tasks/HANDOFF.md` — this handoff commit.

## 5. Environment traps
- `!` commands run in Git Bash: prefix Windows `/`-option tools with `MSYS_NO_PATHCONV=1` (e.g. `schtasks`).
- Task `t23_loso` (IgnoreNew): never start it by hand; delete after LOSO ends: `MSYS_NO_PATHCONV=1 schtasks /Delete /TN t23_loso /F`. Keep laptop on charger.
- Claude cannot `git push` or launch detached jobs in auto mode; the User runs them with `! <command>`.
- Python `py` 3.12. Edit docs with the Edit tool (PowerShell 5 writes BOM).
- Colab: MCP notebook empty after reset; setup = mount Drive, `git clone --depth 1` (needs T30 merged AND pushed), `pip install -q` deps; free T4 only.

## 6. Waiting on the User
- Push after the Leader merges T30: `! git push origin main`.

## 7. Next step
- do: (1) Leader: merge `worktree-agent-ab98b2597e14bfc2a` into main, record the merge commit in STATUS T30, remove worker + qa worktrees; User pushes. (2) Phase B on Colab T4: `py scripts/30_tsfm.py --origins 2016` (Bolt c512 + c96, 8 sites) and `py scripts/27_loso_scaler.py --origins 2016` (24 `losoW8_*`, S0/S1), default `--data-dir`, resumable -> `results/tsfm_2016.csv`, `results/loso8_2016.csv`; RESULTS rows (disclose 2016 reuse + start date); qa; Director. (3) T23: when LOSO ends -> duplicate-key check, RESULTS row, `--stats`, qa, Director; delete task `t23_loso`. (4) Then T26, T34.
- done when: T30 phase B qa PASS + Director APPROVE; T23 DONE with full LOSO + qa PASS.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line (in a worktree also `csv_paths lgbm_loso8.csv`); read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site). 2026-12-07 Leader: 85118 B seen via Drive connector; rows NOT checked. User: at the NEXT Colab session, count rows in the setup/status cell (`pd.read_csv(f'{R}/runs.csv')`: len, groupby(['model','site']).size()).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than the T36 phase B files (s1/s2/Transformer, 2026-12-07); seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, `f1_stats.csv`, T36 outputs (`shap_removal.csv`, `shap_stability.csv`, `shap_importance_*` and `shap_temporal_*` s1/s2/Transformer), + the current task's own (`tsfm_2016.csv`, `loso8_2016.csv`, `lgbm_loso8.csv`).
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` -> 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` -> no duplicate (stage, strategy, fold, test_site, model, seed, horizon, num_leaves, learning_rate, lag_step) keys; line count only grows (>= 103).
  10. T30 phase B: `results/tsfm_2016.csv` 48 rows (8 sites x 2 contexts x 3 h) all `origins=2016`, first origin 2016-01-07 07:45; `results/loso8_2016.csv` 144 rows (8 folds x 3 seeds x 2 scalers x 3 h), no duplicate keys; no 2016 data in any fit.
