# HANDOFF — 2026-12-06 19:45 (local) — leader — T35 + T33 DONE; T23 LOSO running locally; T32 running on Colab

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T23 (full loop) IN_PROGRESS: LightGBM LOSO started detached 2026-12-06 ~19:15 local, pid 10608, `py scripts/29_lgbm.py --setting loso --lag-step 4 --out results/lgbm_loso8.csv` (fresh file, default 8 sites), log `results/t23_lgbm_loso.log` / `.err`. At handoff: fold-A grid selection (`select A seed=0 3h cfg=(63, 0.03) 196s iter=2733`), no error. Expected 6-10 h CPU. No other CPU job may run meanwhile.
- After LOSO: F1 step per T35 round 2 Q4 = new `--f1` in `scripts/29_lgbm.py` -> `results/f1_stats.csv` (one-sided exact Wilcoxon on d_i + 0.010, mean over seeds, Holm m = 6, Mamba vs Transformer and vs LightGBM, E1) via worker + qa; then `--stats` (LOSO LightGBM rows secondary); then select frozen F1 sentences from `docs/preregistration_m24.md` 3.1.
- T32 (full loop) IN_PROGRESS: re-run on Colab T4 since ~09:5x Colab time (same frozen settings, batch 16), Drive `results/t32/tsfm_t5.csv`, log `t32c.log`; 0/48 rows at 12:40 Colab time (~2 h 45 min), GPU 99 %, no error. Feasibility risk recorded in STATUS T32.
- T35 DONE (merge `7ebb436` = pre-registration timestamp). T33 DONE (R40, R40c).
- contract: `tasks/STATUS.md` sections T23, T32, T33, T35; `docs/preregistration_m24.md`.
- branch / last commit: main, this handoff commit on top of `2796a0b`; origin last pushed at `7f49389` (push is blocked for Claude by the auto-mode classifier; the User pushes with `! git push origin main`).

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start of shift) -> `tong: 62 PASS, 3 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = `docs csv_paths - khong co tai may: lgbm_loso8.csv` (expected until T23 LOSO writes it).
- Drive connector: `runs.csv` fileSize 85118, modified 2026-11-26T18:31Z; newest `shap_*.npz` modifiedTime 2026-11-26T02:24:22Z; `t32b.log` stopped at "Loading weights 100%", no `tsfm_t5.csv` from the 12-01 run.
- Colab status cell 4OpwBA6vxEMV (latest) -> `12:40:23 | proc 2`, `99 %, 14393 MiB`, `rows 0 / 48`.
- T35 qa PASS on 81e595b; Leader fixes `5187895`; merge `7ebb436`.
- T33 phase A qa PASS on 5bfe91d (selftest `selftest 31: dat`; LightGBM refit best_iter 1447/1040/733 = R39); merge `032fb90`.
- T33 phase B: log `Ghi vao ...results\latency_tsfm.csv (49 phut)`; F3 table `F3.T not cheaper 0.027 0.143 4`, `F3.L not cheaper 0.009 0.080 4`, `F3.C not cheaper 1.453 26.034 4`; CSV 32 rows (30 ok, 2 ram_guard = chronos-t5-base b256). qa phase B PASS (independent recompute).
- `Get-Process -Id 10608` -> alive; log tail `select A seed=0 3h cfg=(63, 0.03) 196s iter=2733 val_mse=0.003457`.

## 3. NOT verified, risks, open findings
- T32: one (context, site) unit not finished after ~2 h 45 min (Bolt took ~55 s per unit). If still 0 rows, run an agent meeting with the Director on feasibility (options: continue across sessions with resume, fewer origins, drop c96, drop T32); no row is read before the decision. Free-T4 session limit (~12 h) likely exceeded for 16 units.
- The Colab keep-alive cron and T23 watch cron were session-only: they die with this chat. The T23 process is detached (Start-Process) and should survive; check pid 10608.
- T33 results: Mamba full-window scan is 7-110x slower per sample than Transformer/LightGBM on CPU (pure-PyTorch scan, QA-T33-04: paper must name the implementation); the "efficient" part of the M24 framing now rests on params/RAM and Mamba-step (descriptive) only. No meeting per M24 condition 6; T34 must use the frozen 3.3 "not cheaper" sentences.
- `29_lgbm.py --stats` still labels LOSO Mamba-vs-LightGBM rows `confirmatory` (old m = 6 family); the F1 step must relabel or the paper treats them as secondary (preregistration S-LOSO.L).
- `--f1` needs a one-sided Wilcoxon (`22_transfer_stats.compare` is two-sided only).
- Worktrees: ~15 agent worktrees open (all merged or qa); clean with `git worktree remove` (no `branch -D`, no `rm -rf`).
- Older open items unchanged: R32/QA-T21-03 disclosure, literature full-text check, QA-T05-01, QA-T06-06, Drive `tmp_t06/` cleanup, 2016 PROVENANCE start date, QA-T24c-01/02 (folded into T34), T29 scratch script in temp.

## 4. Files and commits touched this chat
- T35: `ec8dc35` contract, `91d6f49` Q1-Q7 decisions, worker `81e595b`, fixes `5187895`, merge `7ebb436`, `cecd729` DONE; file `docs/preregistration_m24.md`.
- T33: `85b0c2f` contract, worker `45c9912` + `5bfe91d` (`scripts/31_cost_benchmark.py`), merge `032fb90`, `87f42cc`, `7f49389`, `c1adfe7` (R40 + `results/latency_tsfm.csv`), `2796a0b` (R40c, DONE).
- T32: `97e3b77` status/feasibility note. T23: STATUS line in this handoff commit.
- Files: `tasks/STATUS.md`, `tasks/RESULTS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Python `py` 3.12. Open chats from a terminal at `D:\Project\wind_forecast`.
- `git push` is denied for Claude by the auto-mode classifier: ask the User to run `! git push origin main`.
- Colab: the MCP may show a notebook copy; cell ids this session: setup `TgWdfbtRw5Zj`, run `zmy-_aHWxDgU`, status `4OpwBA6vxEMV`. A runtime reset empties the notebook: re-add setup (mount Drive, clone, `pip install -q chronos-forecasting`) and status cells; the T32 run command must use a NEW `--out` if anything changes (QA-T32-02). `drive.mount` succeeded without an auth prompt this session.
- Drive files can be checked without Colab via the Google Drive connector (`search_files`, `read_file_content`).
- Local untracked: `paper_wind_prediction_ver2.md`, `results/*.err`, `results/*.log` (git-ignored logs incl. `t33_phaseB.log`, `t23_lgbm_loso.log`).

## 6. Waiting on the User
- `! git push origin main` (origin behind by the commits after `7f49389`).
- Standing delegation (2026-11-25, 2026-11-30, re-confirmed 2026-12-06 "auto, meet with Director, decide"): agent meeting + Director decide; paid/public/irreversible still need the User.

## 7. Next step
- do: (1) check T23 pid 10608 / log; when done verify rows, RESULTS row, then worker+qa for `--f1` (T35 Q4), `--stats`, frozen F1 sentences; (2) Colab: run status cell; if T32 still 0 rows -> agent meeting (feasibility) with the Director; (3) then T36 SHAP validation contract (M24 condition 4), T30, T26, T34.
- done when: T23 DONE with F1 table + qa PASS; T32 DONE or dropped by meeting decision.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except `csv_paths lgbm_loso8.csv` while T23 LOSO runs; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 85118 B, 600 rows, 15 per (model, site).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only `27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `31_cost_benchmark.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, `latency_tsfm.csv`, + the current task's own.
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. `git show HEAD:results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows Bolt only, until T32 rows are appended.
  7. `results/loso8_scaler.csv` -> 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final); `results/latency_tsfm.csv` 32 rows (30 ok, 2 ram_guard).
  8. `git show HEAD:docs/preregistration_m24.md` unchanged since `5187895` (`git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` empty).
