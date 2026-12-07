# HANDOFF — 2026-12-07 23:50 — leader — T23 LOSO QA_PASSED; T26 draft contract awaiting Director

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T23 (full loop) QA_PASSED LOSO phase (R45), awaiting Director. F1 step already DONE (merged `2530acf`).
- T30 (full loop) QA_PASSED phase B (R44, `289b39e`), awaiting Director.
- T26 (full loop) DRAFT contract in `tasks/STATUS.md` section "T24–T27" -> T26 line, awaiting Director APPROVE / REVISE / REJECT before phase A. User asked: send to Director.
- branch / last commit: main; `bbae60e` pushed to origin (by User); this handoff commit on top (not pushed).

## 2. Verified (command -> real output)
- `MSYS_NO_PATHCONV=1 schtasks /Query /TN t23_loso /V` 22:36 -> `Status: Ready`, `Last Result: -1073741510`; CSV 106 lines, log last `final H seed=1 6h`.
- `MSYS_NO_PATHCONV=1 schtasks /Run /TN t23_loso` -> `SUCCESS`, `Status: Running`, python pid 4195800.
- `py scripts/24_shift_check.py --full` (22:37) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED` (FAIL = known `{s1,s2}`; WARN 15 worktrees).
- LOSO finished 22:59 -> schtasks `Last Result: 0`; log `final H seed=2 6h ... 414s`, `Ghi vao results/lgbm_loso8.csv`.
- pandas check -> `108 dup 0`, `{'final': 72, 'select': 36}`, 9 final rows per fold A-H, seeds [0 1 2], config [[127, 0.03]], 0 NaN RMSE; md5 `32678d1de6419d8d468904410df0a3e4`.
- `py scripts/29_lgbm.py --stats` -> `results/references_stats.csv` 174 rows, md5 `59e54d3d97431eecab609b925f70b1c9`; secondary losoW skill mean -0.0015/-0.0106/-0.0327, wins 4/3/0, p_raw 0.9453/0.3125/0.0078.
- qa (R45) PASS: own recompute max diff 7.5e-17; `--stats --out <scratch>` byte-identical; `selftest: dat`; HANDOFF checks 1, 4-10 PASS, 2-3 NOT_VERIFIED (local runs.csv 85118 B, 600 rows, 15 per (model, site)); qa shift check `63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED`.
- `git push origin main` (User) -> `940c950..bbae60e  main -> main`.

## 3. NOT verified, risks, open findings
- Drive `runs.csv` row count and `shap_*.npz` times not checked this chat (count rows at the next Colab session).
- S-LOSO.L 6h: LightGBM-W beats Mamba-W at 8/8 sites (-3.27 pp, p_raw 0.0078). Leader: no meeting (M24 condition 6, numbers only); qa called it a meeting trigger -> Director confirms.
- QA-T23-L-01 info: never quote the old `p_holm` (6h 0.047) of `secondary` rows. QA-T23-L-02 info: LOSO-W uses target-train MinMax (S0, as R21, disclosed via T28). QA-T23-L-03 info: CRLF-only diffs, use content checks.
- T26 draft: C2 dropped site q(t) chosen by `default_rng(26)` (A->H, B->D, C->E, D->B, E->D, F->A, G->D, H->F); compute for 36 T4 units unknown (rule: > 15 T4-h -> C2 seed 0 only).
- Task Scheduler task `t23_loso` still exists (delete after Director approves T23).
- Old items: T30 findings QA-T30-01/-04, QA-T30-B-01..03; shift-check false FAIL `{s1,s2}`; ~15 old worktrees; scratch `C:\Users\User\AppData\Local\Temp\claude\s\184352850242\scratchpad\t30\`.

## 4. Files and commits touched this chat
- `940c950` exp(T23): `results/lgbm_loso8.csv`, `results/references_stats.csv`, `tasks/RESULTS.md` R45, `tasks/STATUS.md`.
- `6ef1b67` docs(T26): draft contract in `tasks/STATUS.md`.
- `bbae60e` docs: `NHATKY.md`.
- This handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Git Bash: prefix `/`-option tools with `MSYS_NO_PATHCONV=1` (`schtasks`). Process check: `ps -W | grep Python312` (an escaped `Python312\python.exe` pattern failed silently this chat).
- Auto-mode blocked Claude's `git push` this chat (and a combined write+commit+push command): User runs `! git push origin main`.
- Python `py` 3.12; edit docs with the Edit tool or Python utf-8 (PowerShell 5 writes BOM).
- Laptop must stay on the charger / no sleep for long CPU jobs (LOSO died 3 times by machine stop).

## 6. Waiting on the User
- Open the Director chat: `/role director T26` (decides T23 LOSO, T30 phase B, T26 contract).
- Push of this handoff commit (`! git push origin main`).

## 7. Next step
- do: (1) Director: APPROVE/REVISE/REJECT T23 (LOSO phase, R45), T30 phase B (R44), T26 draft contract. (2) Leader after approvals: T23 and T30 -> DONE, delete `MSYS_NO_PATHCONV=1 schtasks /Delete /TN t23_loso /F`; T26 phase A worker (worktree) -> pre-check -> qa. (3) Then T34.
- done when: T23, T30 DONE; T26 contract approved and phase A QA_PASSED.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than T36 phase B files (2026-12-06T18:57Z); seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, `f1_stats.csv`, T36 outputs (`shap_removal.csv`, `shap_stability.csv`, `shap_importance_*`, `shap_temporal_*` s1/s2/Transformer), `tsfm_2016.csv`, `loso8_2016.csv`, `lgbm_loso8.csv`, `references_stats.csv` + the current task's own files.
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv | md5sum` -> 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` -> md5 32678d1de6419d8d468904410df0a3e4, 108 rows, 0 duplicate keys; `results/references_stats.csv` md5 59e54d3d97431eecab609b925f70b1c9, 174 rows.
  10. `git show HEAD:results/tsfm_2016.csv | md5sum` -> 1f9c00871250c480060be8c92733ebf7 (48 rows); `results/loso8_2016.csv` md5 1baeadadd055ed34ad53f36d7472f8ff (144 rows).
