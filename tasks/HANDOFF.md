# HANDOFF — 2026-12-15 02:25 — leader — T26 phase B stopped (Colab GPU gone)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path: T26 phase B / IN_PROGRESS (full loop). Phase A merged.
- contract: `tasks/STATUS.md` section "T24–T27" -> "T26 contract v2" + Director line 2026-12-14 (D1-D5) + Leader lines 2026-12-14/15 (merge, Drive checks, D1, D5, stop).
- branch / worktree / last commit: main; phase A merge `b259421`; docs commits `4e6d555`, `cfbbe6a`, `d9f9b81`, `13f52b8` (pushed) + this stop commit. No T26 worktree open.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (2026-12-14) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED` (FAIL = known false `{s1,s2}` line; WARN = 18 old worktrees); the 3 NOT_VERIFIED then checked on Colab Drive mount: `runs.csv 85118 B 6dfb3cbf6fa728732c026c8bedb2b2a9 600 rows [15, 15] dup 0`; `t21/loso8_scaler.csv` 1296 rows md5 27fc5a92...; `t24/tsfm_loso8.csv` 48 rows md5 5364f18e...; status cell ran.
- check 3: `shap npz: 16 | newer than 2026-12-06T18:57Z: []`; seed-0 Mamba A-D <= 2026-11-26T02:24:22Z, E-H 2026-11-25.
- D1: upstream `performance_ccblade.dat` md5 db6fa054..., 50 rows; `max|dWS| 3.6e-15`, `max|dP| kW 4.5e-13` -> PASS.
- D5: first C1 unit `[1/12] loroW fold=Inland Mamba seed=0  1363s  ep=5` -> 36 x 1363 s = 13.6 T4-h <= 15 -> C2 seeds 0-2.
- C1 units done (t26.log): 1-10 of 12, 1259-1444 s each. Drive search: 10 `loroW8_<regime>_Mamba_<seed>.pt` (Inland 0-2, Coastal 0-2, Complex 0-2, Offshore 0), last sync 2026-12-14T18:50Z.

## 3. NOT verified, risks, open findings
- Colab runtime lost ~18:50-19:05 UTC 2026-12-14 (cells return stale output; test cell hangs). Assumed GPU quota exhausted; not confirmed by a 'GPU: KHONG' print.
- Not run: C1 units 11-12 (Offshore seed 1, 2), C2 (24 units), `27 --pool loro|match` S0/S1 eval, `33_power.py` (D2 R37 check), RESULTS rows, R5 re-check (compare `t26_losoW8_snapshot.json` with Drive `losoW8_*` after phase B), qa.
- Phase B Colab cells are NOT in the repo (only in the MCP notebook and below). QA-T26-A-01 (low, optional D3) still open.
- ~18 old worktrees (WARN), S-LOSO.L conditions for T34, T30 findings: unchanged.

## 4. Files and commits touched this chat
- `b259421` merge phase A (`scripts/09_global_loso.py`, `scripts/27_loso_scaler.py`, `scripts/33_power.py`, `docs/t26_power_curve.*`).
- `4e6d555`, `cfbbe6a`, `d9f9b81`, `13f52b8`, stop commit: `tasks/STATUS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.
- Drive (Colab): `results/t26_losoW8_snapshot.json`, `results/t26_loro_train.csv`, `results/t26.log`, `results/t26_q.log`, `results/models_loso/loroW8_*`, `results/preds_loso/loroW8_*`.

## 5. Environment traps
- Auto mode may block Claude's `git push`: User runs `! git push origin main`.
- MCP Colab: a cell that returns the same printed time = not executed; check Drive modifiedTime of `results/t26.log` (sync every 5 min).
- The old setup cell in `notebooks/colab_resume.py` starts the OLD T01-T05 chain: do not use it for T26; use the cells below.
- Resume: 09 skips (strategy, fold, model, seed) keys in `--out`; setup copies `t26_*_train.csv` and `*W8_*` checkpoints from Drive. 27 resumes by key; 33 refuses an existing `--out`.
- User rule: when GPU is gone or the queue finishes -> docs, commit, push, `shutdown /s /t 600` (Git Bash: `MSYS_NO_PATHCONV=1`). User wants to stay in one chat until GPU runs out.

## 6. Waiting on the User
- Push of the stop commit (`! git push origin main`) if Claude's push was blocked.
- Free T4 available again (next day quota).

## 7. Next step
- do: open Colab (MCP), paste + run cell 1 (setup) then cell 2 (queue); keep-alive status cell every 15 min. Queue: C1 rest -> C2 `--pool match` -> `27 --pool loro` + `--pool match` -> `results/t26_controls.csv` -> `33_power.py` -> `results/t26_power.csv` (D2 on first run; stop if it fails). Then copy outputs to repo, RESULTS rows (one per run), R5 check, qa recomputes tables, Director.
- Cell 1 (setup): mount Drive; `GPU:` print; clone `https://github.com/phanduyhoang22/wind_forecast.git` to `/content/wind_forecast` (depth 1); copy `{R}/models_loso/*W8_*` -> `results/models_loso/`, `{R}/t26_loro_train.csv`, `{R}/t26_match_train.csv` -> `results/`; kernel `kernels/selective_scan_cuda_sm75_torch<ver>.so` -> `/content/ss_build/selective_scan_cuda.so`; start `09_global_loso.py --sites A,B,C,D,E,F,G,H --models Mamba --seeds 3 --features wind --pool loro --out results/t26_loro_train.csv; touch results/c1.done` (log `results/t26.log`) and a 5-min sync loop copying only `t26_*.csv`, `*.log`, `*.done` to `{R}/` and `loroW8_*`/`matchW8_*` of `models_loso`, `preds_loso` (never `losoW8_*`, R5). Full text is in STATUS-era notebook; rebuild from this description if the notebook is empty.
- Cell 2 (queue, after c1.done): `09 ... --pool match --out results/t26_match_train.csv; touch c2.done; 27_loso_scaler.py --pool loro --models Mamba --seeds 3 --out results/t26_controls.csv; 27_loso_scaler.py --pool match ... --out results/t26_controls.csv; touch eval.done; [ -f results/t26_power.csv ] || 33_power.py; touch all.done` (log `results/t26_q.log`), all with `PYTHONPATH=/content/ss_build`.
- done when: C1 12/12, C2 24/24 (seeds 0-2), `t26_controls.csv` S0+S1 rows, `t26_power.csv` after D2 pass, RESULTS rows, R5 unchanged, QA_PASSED, Director decision.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than 2026-12-06T18:57Z; seed-0 Mamba files <= 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only the files listed in the T26 contract v2 AC6 check 4 + phase B `results/t26_controls.csv`, `results/t26_power.csv`.
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv | md5sum` -> 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only.
  7. `results/loso8_scaler.csv` 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty.
  9. `results/lgbm_loso8.csv` md5 32678d1de6419d8d468904410df0a3e4, 108 rows, 0 duplicate keys; `results/references_stats.csv` md5 59e54d3d97431eecab609b925f70b1c9, 174 rows.
  10. `git show HEAD:results/tsfm_2016.csv | md5sum` -> 1f9c00871250c480060be8c92733ebf7 (48 rows); `results/loso8_2016.csv` md5 1baeadadd055ed34ad53f36d7472f8ff (144 rows).
  11. R5: Drive `results/models_loso/losoW8_*` (24 .pt + 24 .csv) name, size, modifiedTime identical to `results/t26_losoW8_snapshot.json`.
  12. D2: `33_power.py` R37 reproduction passes on its first phase-B run (else stop and report); D1 already PASS (2026-12-14).
  13. `t26_loro_train.csv` / `t26_match_train.csv`: 12 and 24 rows-keys (fold, seed), no duplicates; `loroW8_*` 12 .pt, `matchW8_*` 24 .pt on Drive.
