# HANDOFF — 2026-12-23 20:21 — director — to the Leader: T45 part b, raw data backup, Drive cleanup

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T45, part a APPROVED by the Director, not merged; part b (150-file verification and build) not started. T44 APPROVED by the Director. Both full loop. The status lines of T44 and T45 in STATUS.md still say APPROVAL_PENDING: the Leader updates them (T44 -> DONE; T45 stays open until part b passes).
- contract: `tasks/STATUS.md` sections T44, T45, "Mandatory checks shared by T44 and T45", and the two 2026-12-23 decision lines after M32 (approval with 5 conditions; backup and Drive cleanup).
- branch / worktree / last commit: `main` at `cb4304f` before this handoff commit, pushed. T45 code on `worktree-agent-a67cbfdbcf6ffb8d5`, `49d5b80`.

## 2. Verified (command -> real output)
Run by the Director in this chat:
- inline SHA-256 of the 150 files against `docs/data_redesign/manifest.csv` -> `150 rows; hash bad: []`; origins `nrel: 126, pilot_copy: 24`.
- `py scripts/35_download_redesign.py` -> `24 ban sao pilot (24 da chep), 126 da co cuc bo, 0 can tai; 0 file hong`, exit 0.
- `py scripts/35_download_redesign.py --selftest` -> `selftest OK: 150 tram-nam, ...`, exit 0.
- on `49d5b80`: `py scripts/02_verify_raw.py --selftest` -> `selftest OK: 12 kieu hong bi bat, ...`; `py scripts/03_build_dataset.py --selftest` -> `selftest OK: 525860 hang, 28 dong cuon, khoa 2019-2021, 12 kieu file hong` (two DtypeWarning lines, no values in them); `py scripts/04_data_pipeline.py --selftest` -> `7.31% / 7.05% / 7.05% / 7.20%` windows lost, `selftest OK: ... PILOT == phan so cu tren 8 tram`; all exit 0.
- `git merge-tree --write-tree main 49d5b80` (main at `bbb1e3c`) -> exit 0, no conflict.
- After the first version of this handoff (User: run the unverified checks), on `main` `ae53013`:
  - `py scripts/24_shift_check.py --full` -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED`, exit 1; FAIL = known `shap_importance_{s1,s2}_Mamba_0.csv`; WARN = 21 worktrees; NOT_VERIFIED = `runs.csv` key table, two CSVs only on Drive, Colab status cell.
  - `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`, exit 0.
  - `git rev-parse pilot-8site` -> `683e7e6...`; pilot diff and gate diff -> empty; `api_key=` grep -> no values; `site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `34 --selftest` and `04 --selftest` -> `selftest OK`, exit 0.
  - lock test of `03` (`49d5b80`) on real files, C1 and O2, 2018-2021, all 18 variables x 0.9 from 2019-01-01 on (wrapped rows included), temporary copies: stdout/stderr and `_summary_redesign.csv` identical; control (2018 changed) differs; built rows before 2019 equal. `.npz` keys X, cols, time; float32; 31 columns.
- Read, not run: the diffs of `02`, `03`, `04`; `03 --redesign` takes its summary statistics only from rows before 2019-01-01.

## 3. NOT verified, risks, open findings
- The lock test of `03` on real files is now done by the Director, not by qa: 2 of 10 sites, `03` only, not `02`.
- NOT_VERIFIED: thresholds of `02` outside 2016-2018. Colab status cell not run.
- The exact utc comparison covers one site-year (C1 2017); the other 149 rest on pressure continuity.
- Accepted as low, no fix round: QA-T44-02, 03, 04; QA-T45-04, 08.
- QA-T44-05: extra qa check in part b (section 7). QA-T45-05: run `02` first. QA-T45-06 (`27:82`, `17:45` call `split_bounds` without a config): must be closed before any script runs on a redesign site.
- Raw files exist only on this machine until the backup is made; the manifest cannot restore them.
- Google Drive (read-only look, partial listing, nothing touched): `WIND_FORECAST_DATA` is owned by another account and shared with the connected account; items inside belong to at least three accounts. Every item seen has `canEdit` and `canTrash` = false, so the connector cannot clean it. Seen: `kernels`, `results` (with `t21`, `shapchk`, `shapchk_F-T05-01`, ...), `scripts`, `data_v2`, `tmp_t06`; more pages exist. Sizes, free space and who has access were not checked.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `7c3ea0f` approval of T44 and T45 part a; `cb4304f` backup and Drive cleanup decision; this handoff commit. Only `tasks/STATUS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.
- not merged: `49d5b80` (`02`, `03`, `04`, `.gitignore`, `docs/data_redesign/PROVENANCE.md`).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- A `cd` into a worktree moves the whole session there: use `git -C` or absolute paths. This chat ended inside the T45 worktree for that reason.
- 21 extra worktrees are open; keep `agent-a67cbfdbcf6ffb8d5` until T45 is merged.
- `--selftest` of `35` takes long: with the hashes and the listing it passed the 120 s limit; use a longer timeout.
- About 1.2 GB of worker and qa test data in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`); holds 2019-2021 values, can be removed after T45.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- The lock test left altered copies (2019-2021 values, not real data) in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`; never use them, can be removed.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel (User request), none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- Which Google account must get free space and must hold the raw backup (quota counts for the owner of each file), and whether everyone with access to the shared folder may see the raw data. Later: approval of the Drive cleanup list before any file is moved to trash (condition set by the Director), then the User empties the trash.

## 7. Next step
- do (Leader), in this order:
  1. Update the T44 and T45 status lines; merge `49d5b80` into `main`.
  2. `py scripts/02_verify_raw.py --redesign`; only on exit 0, `py scripts/03_build_dataset.py --redesign`. A range or wrap failure is examined before a file is called bad; a file confirmed bad is downloaded once more, then stop and meet (M32 rule 7).
  3. qa of the built data, including the QA-T44-05 check: in each of the 150 files the last-to-first surface pressure step is smaller than the 06:45/07:00 step; report counts and file names only; an exception is examined, not automatically a bad file.
  4. Google Drive: read-only inventory of `MyDrive/WIND_FORECAST_DATA/` (path, size, last change, why unused, verified copy elsewhere) and free space; list to the User; the User (owner accounts) moves the approved files to trash, because the connector has no right to. The User asked for the cleanup; the scope limit, the list-first rule and trash-only are Director conditions. Never list `kernels/`, data or results still needed by the pilot or the paper, or files whose only copy is on Drive.
  5. Copy the 150 raw files (about 0.75 GB, User approved) and the built data to the User's private Drive, in the account the User names; check the raw copies against the manifest.
- done when: 150/150 site-years pass `02 --redesign`, 10 files of 525,860 rows, qa PASS, Director APPROVE; backup checked; cleanup list answered by the User. No model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35` and (after the merge) `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
