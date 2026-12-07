# HANDOFF — 2026-12-07 15:15 — leader — T30 phase B QA_PASSED (awaiting Director); T23 LOSO relaunched

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T23 (full loop) IN_PROGRESS: LightGBM LOSO running as Task Scheduler task `t23_loso` (python pid 4220168, since 14:32:49). 15:11: `results/lgbm_loso8.csv` 105 lines; left fold H seed 1 6h + seed 2 (4 units, ~5-20 min each). Then: duplicate-key check, RESULTS row, `--stats` on the full CSV, qa, Director; delete task `t23_loso`.
- T30 (full loop) QA_PASSED phase B (R44, commit `289b39e`), awaiting Director decision (phase A was approved, merged `6489093`).
- contracts: `tasks/STATUS.md` sections T23 and T30; `docs/preregistration_m24.md`.
- branch / last commit: main; `289b39e` pushed to origin; this handoff commit on top (not pushed).

## 2. Verified (command -> real output)
- `schtasks /Query /TN t23_loso /V` 14:30 -> `Status: Ready`, `Last Run Time 9:10:51 AM`, `Last Result: -1073741510`; no LOSO python; CSV 103 lines, log last `final H seed=0 6h`.
- `schtasks /Run /TN t23_loso` -> `SUCCESS`; `Status: Running`, `Last Run Time 2:32:49 PM`; `ps -W` -> one `Python312\python.exe` 4220168.
- `py scripts/24_shift_check.py --full` (14:31) -> `64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED` (FAIL = known `{s1,s2}`).
- `git merge --no-ff worktree-agent-ab98b2597e14bfc2a` -> `6489093`, 2 files; on main `selftest 30: dat`, `selftest 27: dat`, first 2016 origin 2016-01-07 07:45 all sites; `git worktree remove .claude/worktrees/agent-ab98b2597e14bfc2a` ok.
- Drive connector: `runs.csv` fileSize 85118; newest `shap_*.npz` = `shap_Transformer_0_*` 2026-12-06T18:57Z; `shap_Mamba_0_*` max 2026-11-26T02:24:22Z.
- Colab T4 (clone 3ed5c72, chronos-forecasting 2.3.2, 24 `losoW8` checkpoints): md5 `tsfm_2016.csv` 1f9c0087..., `loso8_2016.csv` 1baeadad...; `grep -ciE "error|traceback|fail" t30.log` -> 0; local copies same md5; runtime released (`runtime.unassign()`).
- Local check: tsfm 48 rows, loso 144 rows, 0 duplicate keys, origins [2016], n [34505].
- qa phase B PASS (A-E; HANDOFF checks 1, 4-10 PASS; 2-3 NOT_VERIFIED by qa); shift check in qa `63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED`; `lgbm_loso8.csv` 104 lines, 0 duplicate keys.
- `git push origin main` -> `3ed5c72..289b39e`.
- 15:11 `wc -l results/lgbm_loso8.csv` -> 105; log `final H seed=1 3h ... 1068s`.

## 3. NOT verified, risks, open findings
- Drive `runs.csv` row count (600, 15 per (model, site)) not checked: User asked to check it in a cell at the NEXT Colab session.
- LOSO died twice today by machine stop (05:35, ~10:07): keep the laptop on the charger, no sleep.
- QA-T30-B-01 info: paper must say c96 "at or below persistence (mean)" (1h c96 skill > 0 at 4/8 sites). QA-T30-B-02 info pre-existing: CRLF mix in `loso8_scaler.csv` (byte md5 only). QA-T30-B-03 info: Colab log seen only by Leader.
- Earlier T30 findings still apply to the paper: QA-T30-01 (2016 set starts 2016-01-02; first origin 2016-01-07 07:45, disclose); QA-T30-04 (never `--stats` on `loso8_2016.csv`).
- Old items unchanged: shift-check false FAIL `{s1,s2}` (R43); ~15 old worktrees (clean with `git worktree remove`, no `branch -D`, no `rm -rf`); R32/QA-T21-03, QA-T05-01, QA-T06-06, Drive `tmp_t06/`, QA-T24c-01/02 (T34); scratch `C:\Users\User\AppData\Local\Temp\claude\s\184352850242\scratchpad\t30\` (delete when done).
- Downloads folder has `tsfm_2016.csv`, `loso8_2016.csv` copies (harmless).

## 4. Files and commits touched this chat
- `6489093` merge(T30) phase A; `3ed5c72` docs(T30) merge recorded; `289b39e` exp(T30) phase B rows (`results/tsfm_2016.csv`, `results/loso8_2016.csv`, `tasks/RESULTS.md` R44, `tasks/STATUS.md`, `tasks/HANDOFF.md`).
- This handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`, `tasks/STATUS.md` (T23 relaunch line).
- Memory `wind-forecast-colab-workflow.md`: note to count `runs.csv` rows at the next Colab session.

## 5. Environment traps
- Git Bash: prefix `/`-option tools with `MSYS_NO_PATHCONV=1` (e.g. `schtasks`). While LOSO runs, check only via Bash (`ps -W`, `wc -l`, `tail`), never PowerShell process queries.
- Task `t23_loso` (IgnoreNew): start only if no LOSO python runs; delete after LOSO ends: `MSYS_NO_PATHCONV=1 schtasks /Delete /TN t23_loso /F`.
- This chat Claude could run `schtasks /Run` and `git push` (auto-mode allowed after a transient error); if refused, the User runs them with `! <command>`.
- Colab: MCP notebook opens with an empty cell; `update_cell` on that cell left it empty: delete it and use `add_code_cell`. Download results via `google.colab.files.download` (lands in `C:\Users\User\Downloads`), check md5.
- Python `py` 3.12; edit docs with the Edit tool (PowerShell 5 writes BOM).

## 6. Waiting on the User
- Director decision on T30 phase B (`/role director T30`).
- Push of this handoff commit (`! git push origin main`).

## 7. Next step
- do: (1) T23: when LOSO ends (CSV complete for fold H seeds 0-2) -> duplicate-key check, RESULTS row, `py scripts/29_lgbm.py --stats` (check argparse) on the full CSV, qa, Director; delete task `t23_loso`. (2) Director decision on T30 phase B -> T30 DONE. (3) Then T26, T34.
- done when: T23 DONE with full LOSO + qa PASS + Director APPROVE; T30 Director APPROVE.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site) (rows: count in a cell at the next Colab session).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than the T36 phase B files (2026-12-06T18:57Z); seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, `f1_stats.csv`, T36 outputs (`shap_removal.csv`, `shap_stability.csv`, `shap_importance_*`, `shap_temporal_*` s1/s2/Transformer), `tsfm_2016.csv`, `loso8_2016.csv`, + the current task's own (`lgbm_loso8.csv`, its stats file).
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` -> 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` -> no duplicate (stage, strategy, fold, test_site, model, seed, horizon, num_leaves, learning_rate, lag_step) keys; line count only grows (>= 105).
  10. `git show HEAD:results/tsfm_2016.csv | md5sum` -> 1f9c00871250c480060be8c92733ebf7 (48 rows, origins 2016); `results/loso8_2016.csv` md5 1baeadadd055ed34ad53f36d7472f8ff (144 rows).
