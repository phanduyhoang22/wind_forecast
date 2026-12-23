# HANDOFF — 2026-12-23 22:54 — director — to the Leader: finish T46, write T47 (R2a) and T48 (pilot cleanup)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T46 IN_PROGRESS in the Leader chat (backup, qa open). T45 DONE. T47 and T48 have no contract yet, both full loop.
- contract: `tasks/STATUS.md` section T46; for T47 and T48 the decision lines 2026-12-23 22:54 (M33, M34) and `tasks/MEETINGS.md` M33, M34.
- branch / worktree / last commit: `main`; `bd62a88` before this handoff commit; no worktree used by the Director.

## 2. Verified (command -> real output)
By the Director in this chat:
- own script, raw files against the manifest -> `files 150 hash ok 150 rows ok 150`; built files 10/10 on the strict grid, 100 m speed `compared 525860 diff 0`.
- `git worktree list` -> 21 worktrees besides `main`; `git rev-list --count main..HEAD` in each -> 0; `git status --porcelain` -> only `agent-a7afc01b0bf40d508` has changes (5 paths); `agent-a19304611400d0ae5` is empty.
- `git ls-files pilot_8site/data pilot_8site/model | wc -l` -> 8. The 16 pilot CSV files -> 484M (`du`).
- code read: `04:228` passes `segs[2]` (2019) as `idx_test` for redesign sites; `07` and `09` score and save `y_raw[idx_test]`.

By qa in the meeting (own checks), reported to the Director:
- 16/16 pilot CSV equal the tracked `.npz` (after the float32 cast); 8/8 blobs of `data` and `model` under the tag, tag on origin; 24 of 48 pilot raw files have a twin in `data_raw_sites/`.
- shift check 62 PASS, 3 WARN, 1 known FAIL, 3 NOT_VERIFIED; checks 7 and 8 pass; 2 and 9 not run by qa.

## 3. NOT verified, risks, open findings
- Backup of the raw files: see T46 in STATUS.md; not checked by the Director.
- Guard needed before any redesign run: `07` and `09` would score 2019.
- `07` and `09` load the pilot `tuned.json`: the redesign needs its own path.
- QA-T45-06 (`27:82`, `17:45`): both scripts are now classed pilot only; do not run them on a redesign site.
- NOT_VERIFIED: the effect of the new feature sets on power skill; LOSO under source-only scaling; run times and memory of the redesign; Mamba kernel on Drive; whether pilot sites A, C, D, E can be downloaded again.
- M33 evidence is WEAK (qa): pilot results on wind speed, Mamba only.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `40da058`, `ecbb67f`, `2c85c07`, `bd62a88`, and this commit: `tasks/STATUS.md` decision lines, `tasks/MEETINGS.md` (M33, M34), `NHATKY.md`, `tasks/HANDOFF.md`. No code or data changed, nothing deleted.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- 21 extra worktrees are registered; 20 are approved for removal in T48. Keep `agent-a7afc01b0bf40d508` (5 uncommitted files of another T26 draft).
- The Leader chat for T46 was open while this file was written: `tasks/STATUS.md` section T46 is newer than this file. One Leader chat at a time.
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them; T45 is approved, so they may be removed after the User agrees.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- T46: the User trashes rows 1 and 2 of the Drive list.
- The 5 uncommitted files in `agent-a7afc01b0bf40d508`: save them or give them up (not urgent).
- A narrow exception for the timed Mamba run (R3) before the pre-registration was proposed by the Director and not answered: train data only, no score, time and memory only. Until then check 5 forbids it.

## 7. Next step
- do (Leader): (1) finish T46, qa, then the Director. (2) Contract T47 = R2a, `04` only, may start now: `turbine_power(ws110, density)` per M32 rule 4, tested against windpowerlib reference values; per-site target; 16 steps plus 6 h for the redesign, pilot unchanged; current power as a column of both feature sets; assert on missing columns; guard for 2019 and the locked years; own results path. (3) Contract T48 = pilot cleanup, exactly the approved list, after T46 is DONE; remove references in `README.md` and `CLAUDE.md`. (4) Then R2b (`07`, `09`, `12`) and R2c (`08`, `11`, `22`, `28`) in parallel, R2d (`29`), R2e (`10`, `25`, `32`), R2f (`16`, `18`, runner, `24`).
- done when: T46 DONE; T47 and T48 qa PASS and with the Director. No model training or scoring.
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
