# HANDOFF — 2026-12-01 00:45 (local) — leader — T21/T24/T28/T29 DONE, M21-M23, T32 running on Colab, LightGBM E1 done

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- T32 (full loop, M23) IN_PROGRESS: code merged `90956fe` (qa PASS); full run on Colab T4 started 2026-12-01 ~00:35 with `--models chronos-t5-base --context 512,96 --batch 16`, out Drive `results/t32/tsfm_t5.csv`, log `results/t32/t32b.log` (first attempt `t32.log`: CUDA OOM at batch 32, no rows). At handoff: process alive, GPU 99 %, 14393 MiB, 0/48 rows; per-site time unknown (T5 is sample-based, 20 samples -> slower than Bolt; may take hours).
- T23 (full loop) IN_PROGRESS: phase B E1 done (R39, `results/lgbm_e1.csv`, `3f409c3`); LOSO phase NOT started (User: later).
- T21, T24, T28, T29 DONE this chat. T33 (CPU benchmark), T34 (paper rewrite), T30 (2016), T26, T27, T31 (optional) TODO.
- contract: `tasks/STATUS.md` sections T23, T24 (incl. M22 frozen plan), T32 (frozen plan + batch decisions), T33, T34, T30, T31; decisions M21/M22/M23 in "Approved decisions"; RESULTS R37-R39; MEETINGS M21-M23.
- branch / last commit: main `3203b96` + this handoff commit, pushed.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start) -> `tong: 64 PASS, 1 WARN, 0 FAIL, 3 NOT_VERIFIED`.
- Colab status cell (2026-11-30) -> `GPU: Tesla T4 | torch 2.14.1+cu130`; `runs.csv bytes 85118 rows 600 ends_nl True | per (model,site) counts: [15]`; `shap npz newest: 2026-11-26T02:24:22`; `t21 md5 27fc5a927319d616e40ae39b2716ba00 rows 1296 models ['Mamba']`.
- T21 merge -> `2592 {'RF': 1296, 'Mamba': 1296} dup 0`; `--stats` -> RevIN trigger `Mamba ... -> BAT` (3.36/6.52/8.43 pp); qa phase B PASS.
- T24 Colab -> `results/t24/tsfm_loso8.csv` md5 5364f18e9b82c5a9fb19cf6facd67a39, 48 rows; frozen comparison script -> `c512 1h TSFM mean 0.081 | LOSO S1 0.093 TSFM wins 1/8 p 0.078 ... E1 Mamba 0.161 TSFM wins 0/8 p 0.008`; qa phase B PASS.
- Leader web check -> S3 `seasiawind_v3/` LastModified 2023-11-07; chronos-t5-base createdAt 2024-02-21 sha ad294eaa...; chronos-bolt-base createdAt 2024-11-25; `autogluon/chronos_datasets` configs contain no nrel/wtk/sup3r.
- LightGBM E1 -> log `final H seed=4 6h ... Ghi vao results/lgbm_e1.csv`, 120 final lines, 0 errors; `lgbm_e1.csv` md5 2a689a88, 156 rows (120 final + 36 select), config (31, 0.03, lag 4).
- T32 Colab check at handoff -> `1` process, `99 %, 14393 MiB`, `rows 0 / 48`.

## 3. NOT verified, risks, open findings
- T32 GPU run not finished; T5 at batch 16 uses 14.4 GB of 14.56 GB (OOM risk mid-run; if it dies, use `--batch 8` and record before any result). Resume key ignores batch (QA-T32-02): if re-run with another batch, use a NEW `--out`, never append to a partial file.
- Descriptive R39: LightGBM E1 1h skill 0.187 vs Mamba E1 0.161 -> M20 risk "Mamba loses to LightGBM"; judged only on the T23 Holm table (m = 6, needs LOSO) -> meeting if confirmed.
- T24 frozen plan: no per-site T32 lines should be read until the run ends (same rule as T24); a T32 trigger like M22 (beats LOSO on 8-site mean or >= 5/8 sites) -> meeting.
- QA-T24c-01/02 (low; missing URLs per model, ERA5 note per row in `docs/t24_tsfm_corpus.md`) folded into T34.
- T29 scratch script lives in the session temp folder (`.../scratchpad/t29_range.py`): copy into the repo if the supplement cites T29.
- Open from before: R32/QA-T21-03 test-reuse disclosure (now in Section 2.6 via T28), literature full-text check, QA-T05-01, QA-T06-06, Drive `tmp_t06/` cleanup, 2016 PROVENANCE start date 2016-01-02, git author email public.

## 4. Files and commits touched this chat
- T21: `bd7cddc` (results/loso8_scaler.csv merged, loso8_scaler_stats.csv, R37), `9521791` (M21).
- T24: `481981f` contract, `614d969` merge phase A (`scripts/30_tsfm.py`, `docs/t24_tsfm_corpus.md`), `500b902` M22, `7cddf3c` R38 + `results/tsfm_loso8.csv`, `b58c6f9` M23 + T32-T34 contracts, `4734e14` T24-c merge.
- T28 `6b37d66`, T29 `cc2665a`, wording fixes `d30d115`; T32 `32708c9`, `90956fe`, `3203b96`; T23 R39 `3f409c3`; journal time fix `3b43f52`.
- Files: `tasks/STATUS.md`, `tasks/RESULTS.md`, `tasks/MEETINGS.md`, `NHATKY.md`, `docs/paper/section2_data_methods.md`, `docs/paper/section3_results_transfer.md`, `docs/t29_s2_range.md`, `docs/t24_tsfm_corpus.md`, `scripts/30_tsfm.py`, `results/{loso8_scaler,loso8_scaler_stats,tsfm_loso8,lgbm_e1}.csv`.

## 5. Environment traps
- Python `py` 3.12. Open chats from a terminal at `D:\Project\wind_forecast`.
- Colab: the MCP sometimes edits a notebook copy the User does not see; if the User says "no cell visible", add a NEW cell with `add_code_cell` and ask the User to run it. Runtime resets wipe `/content`; the setup cell (mount + clone + `pip install chronos-forecasting`) is the first cell in the notebook. HF downloads are unauthenticated (slow).
- Getting Drive CSVs local: Colab cell `files.download(path)` -> `%USERPROFILE%\Downloads`, check md5, copy into `results/`.
- Background jobs locally: `Start-Process ... -RedirectStandardOutput` (detached). The `sec` column of `tsfm_*.csv` is per (context, site), repeated on horizon rows (do not sum over horizons).
- Worktrees: ~9 agent worktrees open (all merged or qa); one locked by dead pid 16960. Clean with `git worktree remove` (no `branch -D`, no `rm -rf`).
- Untracked local only: `paper_wind_prediction_ver2.md`, `results/t21_rf.err`, `results/t23_lgbm_e1.err`, `results/t23_lgbm_e1.log`, `results/t21_rf.log`.
- Heredocs with long Python in Bash can fail to parse: write the script to the scratchpad and run it.

## 6. Waiting on the User
- none. Standing delegation (2026-11-25, re-confirmed 2026-11-30): agent meeting + Director decide; paid/public/irreversible still need the User. User: LightGBM LOSO later (not started).

## 7. Next step
- do: (1) Colab: check T32 (`results/t32/tsfm_t5.csv` rows / 48, `t32b.log` errors); when 48 rows: download, md5, append to `results/tsfm_loso8.csv` (model key `chronos-t5-base`), run the frozen comparison (same as T24, script pattern in RESULTS R38), RESULTS row, qa phase B, M22-style trigger -> meeting if fired; (2) T33 matched CPU benchmark (claim rule fixed in STATUS T33; no other CPU job); (3) T23 LightGBM LOSO when the User says so (detached, fresh `results/lgbm_loso8.csv`, default 8 sites), then `--stats` Holm m = 6, qa phase B, meeting if Mamba loses; (4) T30 2016 (patch QA-T24-03/04 first), T26 power curve, then T34 paper rewrite per M23; T27 RevIN last.
- done when: T32 DONE with qa PASS and R40; T33 DONE; T23 DONE after LOSO + Holm table.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL; read every WARN / NOT_VERIFIED.
  2. Drive `results/runs.csv` -> expected: 600 rows, 15 per (model, site), ends with newline (85118 B).
  3. Drive `results/shap_*.npz` modifiedTime -> expected: nothing newer than 2026-11-26T02:24Z.
  4. `git diff --stat 2f2d0ae HEAD -- results/ scripts/` -> expected: only task files (`27_loso_scaler.py`, `28_references.py`, `29_lgbm.py`, `30_tsfm.py`, `references.csv`, `loso8_scaler.csv`, `loso8_scaler_stats.csv`, `tsfm_loso8.csv`, `lgbm_e1.csv`, + the current task's own).
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md` (T28) unless the task edits the paper.
  6. `results/tsfm_loso8.csv` -> expected: md5 5364f18e9b82c5a9fb19cf6facd67a39 (CRLF working copy may differ; compare git blob), 48 rows Bolt only, until T32 rows are appended.
  7. `results/loso8_scaler.csv` -> expected: 2592 rows, no duplicate (fold, model, seed, variant, split, site, horizon) keys; `results/lgbm_e1.csv` 156 rows (120 final).
