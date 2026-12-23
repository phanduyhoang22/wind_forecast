# HANDOFF — 2026-12-23 22:34 — director — to the Leader: close T45, start T46 (Drive inventory, cleanup, backup)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T45, Director APPROVE recorded, status line still APPROVAL_PENDING (the Leader sets DONE). T46, no contract yet, P0, full loop (it touches data and Drive).
- contract: `tasks/STATUS.md` section T45; for T46 the decision lines of 2026-12-23: User (backup and cleanup conditions), Director approval of T45 part b, User (backup account).
- branch / worktree / last commit: `main`, no worktree used in this chat; `ecbb67f` before this handoff commit, pushed.

## 2. Verified (command -> real output)
By the Director in this chat:
- own script, raw files against `docs/data_redesign/manifest.csv` -> `files 150 hash ok 150 rows ok 150`.
- own script, pressure seam -> smaller than the 06:45/07:00 step in 144, equal in 5, larger in T2_2014; `seam<=p99 of ordinary steps 150`; scaled test on 18 variables 150.
- own script, built files -> 10/10: (525860, 31) float32, strict grid 2007-01-02 07:00 to 2021-12-31 23:45, 0 non-finite; 100 m wind speed `compared 525860 diff 0`; not built: the first 96 rows (2007-01-01 07:00 to 2007-01-02 06:45).
- `--selftest` of `02`, `03`, `04`, `35` -> all `selftest OK`.
- `git rev-parse pilot-8site` -> `683e7e6297d1e3afaac7ec172be6e2a78be4a03b`; pilot and gate freeze diffs -> empty.
- `git push origin main` -> `40da058..ecbb67f  main -> main`.

## 3. NOT verified, risks, open findings
- The raw files have NO backup; they exist only on this machine. `docs/data_redesign/manifest.csv` covers the 150 raw files, not the built `.npz`.
- Not run in this chat: `24 --full`, `02` on the pilot files, `site_metrics.py`, `34 --selftest`, `35` without a flag, the `api_key=` grep, Colab status cell. The Director compared only the 100 m wind speed with raw; the other columns rest on qa.
- NOT_VERIFIED: Drive inventory, free space, who can open the shared folder; provenance statements on external facts (NREL report, WRF/sup3r chain); "56 local site-years" as threshold basis.
- Condition 2 of T45 was relaxed after seeing the result (exceptions accepted, reason in STATUS.md).
- QA-T45-06 open: `27:82` and `17:45` call `split_bounds` without a config; close before any script runs on a redesign site. QA-T45-09 wording fix read by the Director in the diff. QA-T45-10 info, no change.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `40da058` and `ecbb67f`: `tasks/STATUS.md` decision lines, `NHATKY.md`. This commit: `NHATKY.md`, `tasks/HANDOFF.md`. No code or data changed.
- Check scripts `seam.py`, `built.py` in `C:\Users\User\AppData\Local\Temp\claude\s\231277222887\scratchpad` (temporary, not committed).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Over 20 extra worktrees are open; `agent-a67cbfdbcf6ffb8d5` (T45) is merged and can be removed.
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them; T45 is approved, so they may be removed after the User agrees.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- Say when Colab is connected; Drive work starts then.
- Approve the cleanup list once the Leader has written it; the User trashes the files if the connector has no right.
- Settled: the Google account connected to Colab at that time holds the backup.
- The Director chose a new, unshared folder outside `WIND_FORECAST_DATA`; the User has been told and may change it.

## 7. Next step
- do (Leader): set T45 to DONE; write the T46 contract with the checks below. When the User says Colab is connected: read-only inventory of `MyDrive/WIND_FORECAST_DATA/` and free space on that account; list for the User; copy the 150 raw files and the built data; check the raw copies against the manifest and the built copies against local hashes.
- done when: T45 DONE in STATUS.md; both copies checked by hash and by qa; cleanup list answered by the User; Director decision on T46. T46 must be DONE before the pre-registration commit and any model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35` `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
