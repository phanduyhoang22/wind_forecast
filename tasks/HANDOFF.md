# HANDOFF — 2026-12-14 22:05 — director — T26 phase A APPROVE

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path: T26 phase A / QA_PASSED + Director APPROVE (full loop) -> Leader merge, then phase B.
- contract: `tasks/STATUS.md` section "T24–T27" -> "T26 contract v2 (Leader, 2026-12-13)"; Director line "2026-12-14 Director: APPROVE T26 phase A" with conditions D1-D5 (just above "- T27").
- branch / worktree / last commit: main `8bb9948` (pushed: `6d1461c..8bb9948`) + this handoff commit (not pushed). Worker commit `c33b212` on branch `worktree-agent-af4b2f012148b053f` (worktree `.claude/worktrees/agent-af4b2f012148b053f`, locked), NOT merged. qa worktree `.claude/worktrees/agent-a295a95b0487b2e48`.

## 2. Verified (command -> real output)
- `git commit ... docs(T26): Director approve phase A ...` -> `8bb9948 docs(T26): Director approve phase A with phase B conditions D1-D5`
- User `git push origin main` -> `6d1461c..8bb9948  main -> main`
- No shift check, Drive or script runs in this chat (Director relied on STATUS evidence).

## 3. NOT verified, risks, open findings
- Not re-run this chat: `24_shift_check.py --full`, selftests, Drive checks.
- Open: `runs.csv` row count (D4); `shap_Mamba_0_{E..H}` times not listed; QA-T26-A-01 (low, optional fix D3), QA-T26-A-02 (curve vs upstream, now D1, blocks power rows), QA-T26-A-03 (R37 reproduction, now D2).
- Compute for 36 T4 units unknown (> 15 T4-h -> C2 seed 0 only, R3; record projection first, D5).
- Old: S-LOSO.L conditions for T34; T30 findings; ~18 old worktrees.

## 4. Files and commits touched this chat
- `8bb9948`: `tasks/STATUS.md` (Director decision line T26 phase A + D1-D5), `NHATKY.md`.
- This handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Git Bash: `MSYS_NO_PATHCONV=1` for `schtasks`. Auto-mode blocks Claude's `git push`: User runs `! git push origin main`.
- Python `py` 3.12; edit docs with Python utf-8 (LF; git warns LF->CRLF).
- Worker worktree is locked; unlock before `git worktree remove`. Avoid `branch -D` (guard ask-pattern).
- Colab clones from origin: push the merge before phase B.

## 6. Waiting on the User
- Push of this handoff commit (`! git push origin main`).
- Open the Leader chat: `/role leader T26`.

## 7. Next step
- do: (1) Leader: merge `worktree-agent-af4b2f012148b053f` (`c33b212`) into main, record merge commit in STATUS, User pushes, remove worker + qa worktrees. (2) Phase B on free T4: setup cell of `notebooks/colab_resume.py`; D4 count `runs.csv` rows; first C1 unit, project T4-h and record in STATUS (D5); C1 + C2 + S0/S1 eval; D1 curve vs upstream IEA file before any power row; `33_power.py` with D2 R37 reproduction -> `results/t26_controls.csv`, `results/t26_power.csv`; RESULTS rows; qa recomputes tables; Director decision.
- done when: phase A merged and pushed; phase B outputs committed, QA_PASSED, D1-D5 met.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than T36 phase B files (2026-12-06T18:57Z); seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `32_shap_validate.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, `f1_stats.csv`, T36 outputs (`shap_removal.csv`, `shap_stability.csv`, `shap_importance_*`, `shap_temporal_*` s1/s2/Transformer), `tsfm_2016.csv`, `loso8_2016.csv`, `lgbm_loso8.csv`, `references_stats.csv` + T26: `scripts/09_global_loso.py`, `scripts/33_power.py`, `docs/t26_power_curve.*`, phase B `results/t26_controls.csv`, `results/t26_power.csv`.
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv | md5sum` -> 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` -> md5 32678d1de6419d8d468904410df0a3e4, 108 rows, 0 duplicate keys (key incl. num_leaves, learning_rate, lag_step); `results/references_stats.csv` md5 59e54d3d97431eecab609b925f70b1c9, 174 rows.
  10. `git show HEAD:results/tsfm_2016.csv | md5sum` -> 1f9c00871250c480060be8c92733ebf7 (48 rows); `results/loso8_2016.csv` md5 1baeadadd055ed34ad53f36d7472f8ff (144 rows).
  11. Phase B: the 24 `losoW8_*` checkpoints on Drive unchanged (name, size, modifiedTime) (R5).
  12. Phase B: D1 `docs/t26_power_curve.csv` vs upstream IEA-3.4MW-130 file -> expected: max |dP| reported, match before any `t26_power.csv` row; D2 `33_power.py` R37 reproduction -> pass on first phase-B run.
