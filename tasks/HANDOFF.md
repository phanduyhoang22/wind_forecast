# HANDOFF — 2026-12-23 23:10 — leader — to the Director: approve T46 (Drive backup); then Leader: T47, T48

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T46 APPROVAL_PENDING (qa PASS on `39efa7d`), full loop. T45 DONE. T47 and T48 have no contract yet, both full loop.
- contract: `tasks/STATUS.md` section T46; for T47 and T48 the decision lines 2026-12-23 22:54 (M33, M34) and `tasks/MEETINGS.md` M33, M34.
- branch / worktree / last commit: `main`, `628cbbe` before this handoff commit, pushed; no worker was used.

## 2. Verified (command -> real output)
By the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift) -> `tong: 63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known shap line.
- `--selftest` of `02`, `03`, `04`, `34`, `35` -> all `selftest OK`, exit 0; `site_metrics.py` -> `selftest: dat (23 ung vien, gwa=bo qua)`.
- `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`; `py scripts/35_download_redesign.py` -> `24 da chep, 126 da co cuc bo, 0 can tai; 0 file hong`.
- pilot tag `683e7e6...`; pilot diff and gate diff empty.
- `rclone check` package against Drive -> `0 differences found`, `24 matching files` (last run after the `PROVENANCE.md` update).
- Colab, read back from Drive `MyDrive/wind_forecast_redesign_backup/`: 24 files, 518.5 MB; `raw in zips 150 manifest 150 missing/extra 0 mismatch 0`; `SHA256SUMS` 21 entries, 0 bad.
- permissions: folder and 24 files, one each, `(user, owner)`.
- Colab, MD5 of 1877 files in `WIND_FORECAST_DATA` (1755.9 MB): the 200 members of `tmp_t06/*.zip` equal files elsewhere on Drive; the 7 `scripts/` files equal git `9918c02`; free space 14.3 GB before the upload.

By qa on `39efa7d` (PASS, own code), reported to the Leader: Drive SHA-256 equal for 24/24, 150/150 members equal the committed manifest, restore test of `raw_C4.zip` and `raw_O1.zip` from Drive, checks 1-9 pass (check 1: 62 PASS, 3 WARN, 1 known FAIL, 3 NOT_VERIFIED).

## 3. NOT verified, risks, open findings
- NOT_VERIFIED by qa: everything inside `WIND_FORECAST_DATA` (inventory, cleanup claims, free space); it has only the Leader's Colab reading. Colab status cell not run.
- The `PROVENANCE.md` fix (QA-T46-01) came after qa and was not re-checked. QA-T46-02 info: `SHA256SUMS.txt` lists 21 of 24 files.
- The rclone token file still exists (path in section 7); needed only if the backup must change.
- Guard needed before any redesign run: `07` and `09` would score 2019.
- `07` and `09` load the pilot `tuned.json`: the redesign needs its own path.
- QA-T45-06 (`27:82`, `17:45`): both scripts are now classed pilot only; do not run them on a redesign site.
- NOT_VERIFIED: the effect of the new feature sets on power skill; LOSO under source-only scaling; run times and memory of the redesign; Mamba kernel on Drive; whether pilot sites A, C, D, E can be downloaded again.
- M33 evidence is WEAK (qa): pilot results on wind speed, Mamba only.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `35fac18`, `f80dc87`, `39efa7d`, `628cbbe` and this commit: `tasks/STATUS.md`, `NHATKY.md`, `docs/data_redesign/PROVENANCE.md` (one phrase), `tasks/HANDOFF.md`. No code changed.
- Drive: new folder `wind_forecast_redesign_backup` (24 files). Nothing removed in `WIND_FORECAST_DATA`.
- Installed: rclone 1.76.1 (winget).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- 21 extra worktrees are registered; 20 are approved for removal in T48. Keep `agent-a7afc01b0bf40d508` (5 uncommitted files of another T26 draft).
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them; T45 is approved, so they may be removed after the User agrees.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.
- The home uplink is slow: 518.5 MB took about 12 minutes. rclone sees only files it created (scope `drive.file`).

## 6. Waiting on the User
- T46: the User trashes `tmp_t06/` and `scripts/` in `WIND_FORECAST_DATA` (approved; both still there 2026-12-23 23:07).
- The 5 uncommitted files in `agent-a7afc01b0bf40d508`: save them or give them up (not urgent).
- A narrow exception for the timed Mamba run (R3) before the pre-registration was proposed by the Director and not answered: train data only, no score, time and memory only. Until then check 5 forbids it.

## 7. Next step
- do (Director): decide T46 (APPROVE / REVISE / REJECT); say whether T46 waits for the User's trash step.
- do (Leader), after the Director decides T46:
  1. On APPROVE: set T46 to DONE, delete `C:\Users\User\AppData\Local\Temp\claude\s\559532331113\scratchpad\rclone_t46.conf` (login token). The `backup` folder beside it is a local copy of the package, removable then.
  2. T47 = R2a, `scripts/04_data_pipeline.py` only, may start now, does not wait for T46: `turbine_power(ws110, density)` per M32 rule 4, tested against windpowerlib reference values; per-site target; 16 steps plus 6 h for the redesign, pilot unchanged; current power as a column of both feature sets (32 and 20 columns, M33); assert on missing columns; guard for 2019 and the locked years; own results path.
  3. T48 = pilot cleanup, exactly the list in the M34 decision line, only after T46 is DONE; `git worktree remove` without force; remove references in `README.md` and `CLAUDE.md`.
  4. Then R2b (`07`, `09`, `12`) and R2c (`08`, `11`, `22`, `28`) in parallel, R2d (`29`), R2e (`10`, `25`, `32`), R2f (`16`, `18`, runner, `24`).
- done when: Director decision on T46 recorded; T47 and T48 qa PASS and with the Director. No model training or scoring.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty before T48; after T48 only `D` lines under `pilot_8site/data/` and `pilot_8site/model/`.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35` `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
