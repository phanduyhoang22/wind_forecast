# HANDOFF — 2026-12-08 00:10 — director — T23 LOSO + T30 phase B APPROVE; T26 REVISE

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T26 (full loop): draft contract REVISE by Director 2026-12-07 (R1-R6 in `tasks/STATUS.md` section "T24–T27" -> T26). Once the Leader folds R1-R6 into the contract unchanged in substance, it counts as approved; then phase A worker -> pre-check -> qa.
- T23 LOSO phase: Director APPROVE (STATUS T23 decision line); Leader still has to set DONE and delete the scheduled task `t23_loso`.
- T30 phase B: Director APPROVE (STATUS T30 decision line); Leader still has to set DONE.
- branch / worktree / last commit: main; `0dc4b93` pushed (User: `bbae60e..0dc4b93  main -> main`); this handoff commit on top (not pushed).

## 2. Verified (command -> real output)
- Director decision lines inserted with Python utf-8 -> `grep` found them at STATUS lines 481 (T23), 502 (T30), 636 (T26); `git diff --stat` -> `tasks/STATUS.md | 10 ++++++++++`.
- `git commit` -> `0dc4b93 docs: Director decisions T23 LOSO, T30 phase B approve; T26 revise`.
- `! git push origin main` (User) -> `bbae60e..0dc4b93  main -> main`.
- No shift check, Drive or Colab check was run in this Director chat.

## 3. NOT verified, risks, open findings
- Director chat ran no checks: shift check, Drive `runs.csv` row count, `shap_*.npz` times all NOT_VERIFIED this chat.
- T26 R1: S1 for C1/C2 needs the 6-source train MinMax; check whether `27_loso_scaler.py` S1 logic can be reused for non-LOSO pools (`loroW8`, `matchW8`) or the patch must add it (allowed_paths may need `27_loso_scaler.py`; if so, Leader adds it in the contract).
- T26 compute for 36 T4 units unknown (rule: > 15 T4-h -> C2 seed 0 only, R3 then applies).
- Open old items: S-LOSO.L conditions for T34 (STATUS T23 Director line); T30 findings QA-T30-01/-04, QA-T30-B-01..03; shift-check false FAIL `{s1,s2}`; ~15 old worktrees.
- STATUS.md and NHATKY.md written with LF endings (git warns LF->CRLF); content checks only.

## 4. Files and commits touched this chat
- `0dc4b93`: `tasks/STATUS.md` (3 Director decision blocks), `NHATKY.md`.
- This handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Git Bash: prefix `/`-option tools with `MSYS_NO_PATHCONV=1` (`schtasks`). Process check: `ps -W | grep Python312`.
- Auto-mode blocks Claude's `git push`: User runs `! git push origin main`.
- Python `py` 3.12; edit docs with the Edit tool or Python utf-8 (PowerShell 5 writes BOM).
- Laptop on the charger / no sleep for long CPU jobs.

## 6. Waiting on the User
- Push of this handoff commit (`! git push origin main`).
- Open the Leader chat: `/role leader T26`.

## 7. Next step
- do: (1) Leader: T23 and T30 -> DONE in STATUS (who/when/evidence), `MSYS_NO_PATHCONV=1 schtasks /Delete /TN t23_loso /F`. (2) Rewrite the T26 contract with R1-R6 (AC6 = the checks below verbatim; check 4 also allows `scripts/09_global_loso.py`, `scripts/33_power.py`, `docs/t26_power_curve.*`, and in phase B `results/t26_controls.csv`, `results/t26_power.csv`). (3) T26 phase A worker (worktree) -> pre-check -> qa. (4) Then phase B on free T4, then T34.
- done when: T23, T30 DONE; T26 contract carries R1-R6; T26 phase A QA_PASSED.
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
