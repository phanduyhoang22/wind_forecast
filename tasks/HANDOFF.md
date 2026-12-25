# HANDOFF — 2026-12-26 01:15 — director — M35 decided: option H, measured masts become the main data; next: Leader writes the H0 contract

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): H0 (mast cleaning, EDA, feasibility table): no task number and no contract yet, full loop. T51 and T52 APPROVAL_PENDING, on hold (decision lines 2026-12-26).
- contract: `tasks/MEETINGS.md` M35, option H final text; decision lines 2026-12-26 in `tasks/STATUS.md`.
- branch / worktree / last commit: `main`. Unmerged, local only: T51 `58b0bfa` in `.claude/worktrees/agent-ae1ee1137d010b251`, T52 `0aa8f55` in `.claude/worktrees/agent-a61c7285b336ff4e4`.

## 2. Verified (command -> real output)
By the Director in this chat (scripts in `C:/Users/User/AppData/Local/Temp/claude/s/317613578072/scratchpad`, not committed):
- `py eda.py` (rows before 2019) -> 420,644 rows and 0 NaN per site, 10 sites.
- `py join.py` (rows before 2018, 131 month joins) -> mean |15-min wind step| against other days: 1.67 at 60 min before the join, 2.32 / 2.66 / 2.48 at 45 / 30 / 15 min, 3.48 at the join.
- `py leak.py` -> pressure second difference 8.4-11.3 Pa at :00 UTC, about 5.0 Pa at the other minutes.
- `sha256sum` of the two mast files -> equal to the copies in Downloads (hashes in check 10).
- `py mast.py`, `py mast2.py` -> no duplicate or off-grid timestamps in 13 masts; Hai Ninh against C4 hourly r 0.50, RMSE 3.04 m/s, bias +0.13; successive hourly changes 2012-2014 -0.11 to 0.04 measured (7 masts), 0.33-0.48 modelled.

Reported by qa or worker (own code; details in M35): filled rows are off the 0.1 m/s grid; Ia Der 80 m about 99 % filled in 2015, so 8 test masts; false zeros at Kon Dong (988 rows) and Ia Der (398) before 2015; UTC+7 at all 10 masts; about 123,000 usable training origins.

## 3. NOT verified, risks, open findings
- None of the mandatory checks of section 7 was run in this chat. The diffs of T51 and T52 were not read by the Director.
- NOT_VERIFIED: false zeros from 2015 on; effect of the look-ahead on model skill, also for the pilot; whether pretraining helps; all time and T4 estimates; IEC class and 80 m hub of the V100-1.8 MW; MOIT channel heights; the claim that no forecasting paper uses these masts (limited search); most papers read in part or as abstracts.
- QA-M35-01 high: SEA-WTK :15-:45 values carry later hours; full-hour values nearly clean, not proven. `docs/data_redesign/PROVENANCE.md` still says "All features at t use data at t or earlier": wrong, to be corrected. Disclose for the pilot.
- QA-M35-02 high: false zeros in the published quality-checked mast data; H0 must flag them.
- Mast time stamps mark the START of the 10 min: a value is known only at t + 10 min. Da Loan was moved about 115 m in September 2016. Ea Drang is out. Fewer than 8 test masts after cleaning -> new meeting.
- Disclosure: the Director saw mast summary statistics for 2012-2017 before the lock.
- `CLAUDE.md` (sections 1, 5, 7), the Goal in STATUS and `tasks/ROADMAP.md` still describe the old main data.
- Earlier open items unchanged: QA-T51-01..04, QA-T50-01, QA-T50-02, QA-T52-01..03, QA-T45-06, QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 600 lines (archive rule).

## 4. Files and commits touched this chat
- `a1e692f`, `21fca72` (M35 minutes) and this commit, on `origin/main`: `tasks/MEETINGS.md`, `tasks/STATUS.md`, `tasks/HANDOFF.md`, `NHATKY.md`.
- New, git-ignored: `data_raw_masts/` (GIZ zip and its extracted folder `giz/`, MOIT CSV). The originals stay in Downloads.
- Removed without force: the clean meeting worktree `agent-adcd02bb599659e7a`. Installed: none.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12; use absolute paths, `cd` into a worktree moves the session there.
- energydata.info blocks scripted downloads (Cloudflare): the User downloads in a browser. Not downloaded: GIZ `Final Reports`, MOIT atlas report. `info_r1.pdf` in the GIZ zip has positions, periods and offsets; the World Bank coordinate list is unreliable (Da Loan about 3.7 km off).
- GIZ text files: latin-1, tab separated, dates day/month/year, header line starts with `Date/Time`; Windographer export with "Synthesized" rows included and not marked. MOIT CSV: utf-8 with BOM.
- `C:/Users/User/AppData/Local/Temp/claude/s/317613578072/scratchpad/mast.py` computes statistics up to the end of 2017: do not run it again. `mast2.py` stops before 2015.
- Do not run `scripts/19_site_checks.py` or `py scripts/34_site_gate.py` without `--selftest`. Do not paste the setup cell of `notebooks/colab_resume.py` (starts the old pilot queue).
- qa's hook blocks a literal `>`, `mkdir`, deletions and script-file writes.
- Never use as evidence: the old scratch data and fabricated predictions listed in the HANDOFF of `99ff5dd`, section 5.
- Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`.

## 6. Waiting on the User
none (GIZ `Final Reports` only if H0 needs sensor details)

## 7. Next step
- do (Leader):
  1. Update `tasks/ROADMAP.md` (stages H0-H3), the Goal in STATUS and `CLAUDE.md` for option H.
  2. Contract H0, full loop: cleaning script with flags (filled, false zero, gap) and selftest, provenance file, EDA report on rows before 2015, usable-hour counts per mast and year, descriptive feasibility table (slope, land cover, protected areas, grid; unavailable sources named).
  3. After H0: loader and split, turbine choice, pre-registration of H1-H3, then the model code. Say what of T47, T50, T51, T52 is reused.
- done when: H0 has qa PASS, at least 8 test masts remain, and the Director has the EDA report.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty; without the filters the diff shows the 8 files deleted in T48 as `D data/...` and `D model/...`.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35`, `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 (SEA-WTK), of mast rows from 2015-01-01 on, or of SEA-WTK 2015-2017 at mast cells in any output, log or report (counts, gaps and flags are allowed); no model training or scoring before the pre-registration commit. The timed run of T52 is suspended.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged and `cong suat vs windpowerlib: lech lon nhat 4.9e-10 % dinh muc`.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
  10. `sha256sum data_raw_masts/*.zip data_raw_masts/*.csv` -> GIZ zip `33fbd8a8f59fac885c04e9e236c2aa334c0eb343149931a894772d49e2458a82`, MOIT CSV `ebddc61528e1bf5c65556cf2d248cdca02d585b1f9eae5e413b845fce27a31d3`; `git check-ignore data_raw_masts/x` -> ignored.
