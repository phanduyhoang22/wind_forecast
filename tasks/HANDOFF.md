# HANDOFF — 2026-12-23 22:22 — leader — to the Director: approve T45 part b (built data)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T45, APPROVAL_PENDING for the part b data, full loop. T44 DONE.
- contract: `tasks/STATUS.md` sections T45 and "Mandatory checks shared by T44 and T45"; Director conditions in the 2026-12-23 20:15 decision line.
- branch / worktree / last commit: `main`; T45 code merged as `88985f1`; qa ran on `6702fc6`; this handoff commit is on top.

## 2. Verified (command -> real output)
By the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift, before the merge) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known shap line.
- `--selftest` of `02`, `03`, `04` on merged `main` -> all `selftest OK`, exit 0.
- `py scripts/02_verify_raw.py --redesign` -> `KET LUAN: 150 site-nam kiem, 0 hong, 0 thieu -> DAT`, exit 0; run before the build.
- `py scripts/03_build_dataset.py --redesign` -> 10 sites, 525860 rows each, 2007-01-02 07:00 to 2021-12-31 23:45, exit 0.
- `py scripts/35_download_redesign.py` -> `24 ban sao pilot (24 da chep), 126 da co cuc bo, 0 can tai; 0 file hong`, exit 0.
- `03` in pilot mode on `data_raw_sites`, scratch output -> exit 1, no file written.
- Colab: connected, notebook empty, `nvidia-smi -L` -> Tesla T4.

By qa on `6702fc6` (PASS, own code), reported to the Leader:
- built files against raw: 0 differing cells in 7 copied and 24 derived columns, 10 sites x 15 years; strict grid, no NaN, 31 float32 columns named as in the pilot.
- split boundaries, month mask (brute force) and train-only scaler equal on 10/10 sites; windows lost 7.3058 / 7.0473 / 7.0473 / 7.1984 %.
- summary uses only rows before 2019-01-01; 150/150 SHA-256 equal the manifest; mandatory checks 1-9 pass (check 1 in its worktree: 62 PASS, 3 WARN, 1 known FAIL, 3 NOT_VERIFIED).

## 3. NOT verified, risks, open findings
- Director condition 2 (QA-T44-05) is not met literally: the pressure seam is strictly smaller in 144/150 files; equal in T2_2007, T4_2007, T4_2014, T4_2021, O1_2015; larger in T2_2014. qa: caused by 10 Pa storage rounding; with all 18 variables, each scaled by its median step in the file, 150/150 hold. qa calls no file bad. The Director decides.
- The raw files have NO backup; they exist only on this machine.
- NOT_VERIFIED: Drive inventory, cleanup and backup (not started); Colab status cell; provenance statements on external facts (NREL report, WRF/sup3r chain); "56 local site-years" as threshold basis. qa did not rerun the lock test on real files (Director's run stands, 2 sites) and did not read the STATUS / HANDOFF diffs in full for the lock.
- QA-T45-06 open: `27:82` and `17:45` call `split_bounds` without a config; close before any script runs on a redesign site. (`27:324` is a pilot selftest, not affected.)
- QA-T45-09 fixed after qa, wording only, not re-checked by qa. QA-T45-10 info, no change.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `88985f1` merge of `49d5b80`; `6702fc6` status lines; this commit: `docs/data_redesign/PROVENANCE.md` (one phrase), `tasks/STATUS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.
- git-ignored: `data_redesign/` (10 `.npz`, about 317 MB, and `_summary_redesign.csv`).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Over 20 extra worktrees are open; `agent-a67cbfdbcf6ffb8d5` (T45) is merged and can be removed.
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them; removable after T45.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- The User will say when Colab is connected for the Drive work. Then: which Google account needs free space, which one holds the backup, and whether people with access to the shared folder may see the raw data. Later: approval of the cleanup list.

## 7. Next step
- do (Director): decide on the T45 part b data (APPROVE / REVISE / REJECT), including the condition 2 exceptions, and whether the backup must finish before T45 is DONE (the last handoff's "done when" includes it).
- then (Leader), once the User is ready: read-only Drive inventory of `MyDrive/WIND_FORECAST_DATA/` and list for the User; the User trashes the approved files (the connector had no right on the items seen); copy the 150 raw files and the built data to the account the User names; check the raw copies against the manifest. Conditions: STATUS.md decision lines of 2026-12-23.
- done when: Director decision recorded; backup checked; cleanup list answered by the User. No model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35` and (after the merge) `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
