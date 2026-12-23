# HANDOFF — 2026-12-23 18:25 — director — to the Leader: contracts T44 (download) and T45 (verify and build)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T44 (download 2007-2021) and T45 (raw verification and dataset build), no contract yet, full loop, may run in parallel. T42 and T43 approved by the Director; their status fields still say APPROVAL_PENDING, the Leader sets them to DONE. T26 phase B ON_HOLD (superseded site set).
- contract: to be written from `tasks/MEETINGS.md` "## M32" (9 rules), "## M30" (conditions 1-6), "## M31" (points 1-8); decision lines in STATUS "Approved decisions".
- branch / worktree / last commit: `main`, pushed; the commit of this handoff. No code was changed in this chat.
- final sites: M1, M3B (mekong); C1, C3, C4 (central_coast); T1, T2, T4 (highlands); O1, O2 (offshore).

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known `shap_importance_{s1,s2}`; WARN = 17 extra worktrees.
- `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, gwa=bo qua)`; `py scripts/34_site_gate.py --selftest` -> `selftest OK: G0-G4, ...`.
- `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC, ...`; `py scripts/04_data_pipeline.py --selftest` -> `selftest OK: REDESIGN moc 2018/2019/2020, PILOT == phan so cu tren 8 tram`.
- `git rev-parse pilot-8site` -> `683e7e6297d1e3afaac7ec172be6e2a78be4a03b`; pilot diff except R100 -> empty.
- inline: `gate_round1_*` equal `e4ef3e4` apart from line endings; 10 accepted sites: highest r 0.7769, smallest within-regime distance 157.4 km.
- inline, year wrap, 16 candidates 2016/2017: surface pressure last row vs first row of a file 0-10 Pa apart; 06:45 to 07:00 on 1 January 520-680 Pa.
- inline, gate r on the 20 active candidates with corrected dates: old matrix reproduced (max diff 4e-16), max change 0.0008, no pair crosses 0.80.
- inline, month joins, 10 sites, 2016-2017: median 15-min wind step 0.32 m/s at UTC month starts, 0.65 at the year start, 0.12 on other days.
- Inline scripts were not saved; T45 needs committed tests for the wrap and the joins.

## 3. NOT verified, risks, open findings
- `utc=true` file against a local file; format of 2007-2015 files; NREL speed; month joins outside 2016-2017; effect of the wrap and of the month mask on pilot metrics or model ranking.
- That the download API uses rex `np.roll` is an inference from the rex source and the data.
- T4 budget: about 130 T4-h for the core tier, extrapolated from pilot timings. One timed Mamba run must fix it.
- Decision 67/QD-DTDL (4 h intraday rule) known only through a 2023 article; read its text before citing.
- `02_verify_raw.py` prints mean, SD and last-15% persistence, and exits 0 on failure; `03_build_dataset.py` writes full-period means and drops duplicates silently. Neither may run on 2019-2021 unchanged.
- `01_download_seawtk.py` does not know the new ids and accepts truncated files over 10 kB. QA-T42-02 (key fragment in the error text) must be closed in T44.
- Later code task: few-shot windows collapse to the same weeks of 2017 and assume contiguous indices (`18_fewshot.py:88,105`); nothing scores `idx_locked`; `run_rf` ignores `max_samples`; LOSO keeps every fold in RAM; weights are saved only at the end of a run; QA-T40-01..03.
- Licence text for the dataset not found.
- 4 of 10 sites (C1, C3, T1, O1) are pilot sites whose 2020-2021 data were already used: disclose, report the 6 new sites apart.
- Earlier open items unchanged: QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07, `17_backtest_2016` and `30_tsfm` not run at new paths, Colab status cell not run, Decision 1682/QD-TTg not read.
- ROADMAP has no redesign stage and CLAUDE.md sections 1, 5 and 7 still describe the pilot. `NHATKY.md` is over 500 lines (archive rule: > 300 lines, entries older than 30 days).

## 4. Files and commits touched this chat
- `d183a18` (approval T42, T43), `502063c`, `49b8874`, `5ca02a2`, `48074ab`, `3041840` (M30-M32), and this handoff commit.
- files: `tasks/STATUS.md` (decision lines), `tasks/MEETINGS.md`, `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Worktrees lack git-ignored raw data: pass absolute paths to workers.
- NREL: at most 1 request per second, sequential; stop on 429. The hosts `*.nrel.gov` did not resolve today; `developer.nlr.gov` and `docs.nlr.gov` did. Check which host `01_download_seawtk.py` calls before the probe.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa has no web and its hook blocks a literal `>` and script-file writes; run inline or from stdin.
- 17 extra worktrees are open; `agent-a3b8b790fa41f4204` (T43, merged) can go with `git worktree remove`.
- Commits carry no Claude attribution (User rule). Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- none for T44 and T45.

## 7. Next step
- do (Leader): (1) set T42 and T43 to DONE; (2) add the redesign stage to ROADMAP and update CLAUDE.md sections 1, 5, 7; (3) write the contracts T44 and T45.
  - T44: new `scripts/35_download_redesign.py` reusing functions of `01`; 24 pilot files of B, F, G, H copied as C1, C3, T1, O1 with equal hashes; atomic writes, validated resume, 2 s pause, one retry on timeout or 5xx; key and email masked; tracked SHA-256 manifest. After qa PASS: `utc=true` check on C1 2017, probe C1 2007, then the other 113 files (about 0.58 GB).
  - T45: `02`, `03`, `04`, `.gitignore`, provenance: relabelling, exact time grid, range and constant-run checks, non-zero exit on failure, only the 10 sites, month-join mask, 07:00 boundaries, lock on 2019-2021 statistics; pilot outputs and pilot indices unchanged; tests on the 36 local files first.
- done when: 150/150 site-years pass the fixed checks, the manifest is committed, the built data have 525,860 rows per site, qa PASS on both tasks. No model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `py scripts/34_site_gate.py --selftest` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`.
