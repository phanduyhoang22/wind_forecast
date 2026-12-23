# HANDOFF — 2026-12-24 00:30 — leader — to the Director: approve T47 (R2a, `04`); then Leader: merge, T49, T48, timed Mamba run

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T47 APPROVAL_PENDING (qa PASS on `c04176f`), full loop. T46 DONE. T48 has no contract yet, full loop.
- contract: `tasks/STATUS.md` section T47; T48 = the M34 decision line of 2026-12-23 22:54.
- branch / worktree / last commit: code on `worktree-agent-ae49fe2ffd426fe63`, commit `c04176f` (on `4289c62`, local only, NOT merged, NOT pushed), worktree `.claude/worktrees/agent-ae49fe2ffd426fe63`. Docs on `origin/main`.

## 2. Verified (command -> real output)
By the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift, old `04`) -> `tong: 63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known shap line.
- `--selftest` of `08`, `11`, `27`, `28`, `29`, `33` before the change -> all exit 0.
- diff of `c04176f` read in full; its `04 --selftest` -> `cong suat vs windpowerlib: lech lon nhat 4.9e-10 % dinh muc`, `selftest OK: REDESIGN moc 2018/2019/2020, PILOT == phan so cu tren 8 tram`.

By qa on `c04176f` (PASS, own code), reported to the Leader: power against windpowerlib 0.2.2, max difference 2.8e-14 % of rated; 8 pilot sites exactly equal to `43bfa26`; 10 real redesign sites 13/13 checks (357348 train, 32460 validation windows each, 17 horizons, 32 and 20 columns); every guarded read raises; selftests of `08`, `11`, `22`, `23`, `25`-`33` exit 0; mandatory checks 1-9 pass, with the known FAIL in check 1.

## 3. NOT verified, risks, open findings
- QA-T47-01 medium: `scripts/19_site_checks.py` (pilot only, finished) now crashes at line 55, because `power` is in `FEATURE_SETS["wind"]` (line 51) and pilot sites lack it. Loud, no wrong number; by reading, it would rewrite `diurnal_cycle.csv` before it stops, so do not run it. The Leader proposes a one-line fix as light task T49 (drop `dp.POWER` there).
- QA-T47-02 low: `Pooled` in `09` filters columns itself (line 76), so the missing-column stop does not cover `09` and `18`.
- QA-T47-03 low: `09` hard-codes `dp.HORIZONS`, and `--delta` subtracts the wind column, silently wrong for a power target.
- Guard limit: `d.X[:, power]` holds the 2019-2021 target and stays readable; code that builds its own indices could score it. The Leader proposes NaN in those rows of `d.X` while `PREREG_COMMIT` is None, in R2b. Any non-None `PREREG_COMMIT` opens the guard.
- `run_rf` and `run_nn` in `07` read `idx_test` before training: they stop on a redesign site, so tuning and the timed Mamba run need a path without it. `07` and `09` also pass the pilot `--data-dir` default.
- NOT_VERIFIED: `07`, `09`, `10`, `12`-`16`, `18`, `20` end to end with the new `04`; the open guard on real files; everything inside `WIND_FORECAST_DATA`; Colab status cell.
- NOT_VERIFIED: the effect of the new feature sets on power skill; LOSO under source-only scaling; run times and memory of model training on the redesign; Mamba kernel on Drive; whether pilot sites A, C, D, E can be downloaded again.
- QA-T45-06 (`27:82`, `17:45`): both scripts are pilot only; do not run them on a redesign site.
- M33 evidence is WEAK (qa): pilot results on wind speed, Mamba only.
- Earlier open items unchanged: Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 590 lines (archive rule).

## 4. Files and commits touched this chat
- `4289c62`, `1ec7567` and this commit: `tasks/STATUS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.
- `c04176f` (worker, not merged): `scripts/04_data_pipeline.py`.
- Deleted: `rclone_t46.conf` (login token); 5 uncommitted T26 draft files in `agent-a7afc01b0bf40d508` (User, 2026-12-24).
- Installed: `windpowerlib` 0.2.2 (`--no-deps`); used only to make reference values.

## 5. Environment traps
- This handoff was committed from the worktree `agent-a7afc01b0bf40d508` and pushed to `origin/main`. If `D:\Project\wind_forecast` is behind, run `git pull --ff-only` there first.
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12. `cd` into a worktree moves the whole session there: use absolute paths instead.
- 23 extra worktrees: 20 approved for removal in T48; `agent-a7afc01b0bf40d508`, now clean of drafts; `agent-ae49fe2ffd426fe63` (T47 code, keep until merged); `agent-a2361191f2a21fc53` (qa).
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them. `c8.log` in `C:\Users\User\AppData\Local\Temp\claude\s\499039682931\scratchpad` holds 2019-2021 statistics: do not quote it.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked in the main checkout, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err` (4 files, removed in T48).

## 6. Waiting on the User
- The User trashes `tmp_t06/` and `scripts/` in `WIND_FORECAST_DATA` (approved; last seen there 2026-12-23 23:51).
- Add the worktree `agent-a7afc01b0bf40d508` to the T48 removal list? Asked 2026-12-24, not answered; its drafts are gone.

## 7. Next step
- do (Director): decide T47 (APPROVE / REVISE / REJECT); say whether QA-T47-01 is fixed after the merge (T49, Leader's proposal) or before it.
- do (Leader), after APPROVE:
  1. Merge `c04176f` into `main`, rerun check 7, set T47 to DONE, remove its worktree and the qa worktree without force.
  2. T49, light task: `19_site_checks.py` ignores `power` on pilot sites.
  3. T48, pilot cleanup: exactly the M34 list; `git worktree remove` without force; remove references in `README.md` and `CLAUDE.md`. The local `backup` folder in `C:\Users\User\AppData\Local\Temp\claude\s\559532331113\scratchpad` may go too (T46 approval line).
  4. R2b (`07`, `09`, `12`), with the points of section 3, and R2c (`08`, `11`, `22`, `28`) in parallel; then R2d (`29`), R2e (`10`, `25`, `32`), R2f (`16`, `18`, runner, `24`).
  5. One timed Mamba run (User exception 2026-12-24 in STATUS): own contract, needs the merged `04` and a training path without `idx_test`.
- done when: Director decision on T47 recorded; T47 merged; T48 and T49 qa PASS.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty before T48; after T48 only `D` lines under `pilot_8site/data/` and `pilot_8site/model/`.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35`, `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit, except the one timed Mamba run the User allowed on 2026-12-24 (train rows only, time and memory only).
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged; after the merge also `cong suat vs windpowerlib: lech lon nhat 4.9e-10 % dinh muc`.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
