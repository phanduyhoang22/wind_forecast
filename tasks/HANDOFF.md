# HANDOFF — 2026-12-23 17:45 — leader — to the Director: approve T42, T43 and the final 10-site list

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T42 and T43 APPROVAL_PENDING, full loop, both qa PASS. T39 DONE. T26 phase B ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` sections "## T42", "## T43"; meeting `tasks/MEETINGS.md` "## M29" (option B, DECIDED).
- branch / worktree / last commit: everything is on `main` and pushed; result commit `cc0ec04`, then this handoff commit. T42/T43 code was merged after the qa PASS of each code part because the downloads needed it; the Director approval is still open.
- result: 10 sites = M1 Bac Lieu, M3B Tan Phu Dong (mekong); C1 Ninh Thuan, C3 Binh Dinh, C4 Quang Binh (central_coast); T1 Huong Hoa, T2 Ia Pet - Dak Doa, T4 Dak Song (highlands); O1 Gulf of Tonkin, O2 La Gan (offshore). Shortfall: mekong 1, offshore 1.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start of chat) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known `shap_importance_{s1,s2}`.
- `py scripts/34_site_gate.py --download ...` -> 30 files for T42 (31 requests, one HTTP 429 caused by 4 parallel streams), 2 files for M3B (17:41:00, 17:41:17; point merged 17:40:39).
- `py scripts/34_site_gate.py` (T42) -> `DUOC CHON (11): M1, M3, C1, C3, C4, T1, T2, T4, O1, O2, O5`; mekong short by 1.
- `py scripts/34_site_gate.py` (T43, single run) -> `DUOC CHON (10): M1, M3B, C1, C3, C4, T1, T2, T4, O1, O2`; mekong and offshore short by 1.
- Overpass query -> 0 turbines within 10 km of old M3, nearest 15.09 km; C4 30, T2 44 within 10 km.
- mean of `m3b_osm_nodes.csv` -> 36 nodes, 10.209244, 106.862110; nearest turbine 0.923 km.
- `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`; `py scripts/04_data_pipeline.py --selftest` -> `selftest OK`.
- Reported by qa, not rerun by the Leader: independent recompute from raw files, r max diff 9.1e-15, identical lists; same 10 sites with 2016 only, 2017 only and 15-min r; key and email 0 hits in 91 files.

## 3. NOT verified, risks, open findings
- `rule.md` edits of this handoff commit (QA-T43-04..06: final result line, stale text removed, sea-cell disclosure) were not seen by qa.
- The 36 turbines are attributed to Tan Phu Dong by position and count; OSM has no farm names. GEM and 4C pages could not be opened. SRTM elevations were not re-queried by qa.
- The User decided M29 with a wrong figure from the Leader (TWP point "about 5 km" from the nearest turbine, correct 3.6 km). Corrected in the minutes; the User was told before the download and did not change the choice (no explicit reply on this point).
- M29 was held after the first gate result was seen, and the loss of O5 was expected: deviation disclosed in rule.md section 6.
- Open, low: QA-T42-02 (a key fragment could be printed if the server echoes it across the 400/500-character cut), QA-T42-07 (gate_result.csv has no COORDINATE NOT_VERIFIED flag), QA-T39-10, QA-T39-11, Decision 1682/QD-TTg not read.
- Earlier open items unchanged: QA-T40-01..03, QA-T41-01, QA-T41-02, `17_backtest_2016` and `30_tsfm` not run at new paths. Colab status cell not run in this chat.
- `NHATKY.md` is over 500 lines (archive rule: > 300 lines, entries older than 30 days).

## 4. Files and commits touched this chat
- merges: `c03fdd2` (T39), `b9dc221` (T42 code), `5f66c99` (T43 point).
- results: `e4ef3e4` (first gate), `cc0ec04` (second gate). Deviation note: `0e5a0ee`. Minutes: `6209f87`, `df1b8dc`, `925b3fc`, `097087f`.
- files: `scripts/34_site_gate.py` (new), `scripts/01_download_seawtk.py` (User-Agent), `docs/site_selection/` (`rule.md`, `candidates.csv`, `dossier.md`, `site_metrics.py`, `m3b_osm_nodes.csv`, `gate_*.csv`, `gate_round1_*.csv`), `tasks/`.
- git-ignored: `data_raw_sites/` (32 files, 2016-2017; keep, incl. the old M3).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Do not `cd` into a worktree (it moves the session); use `git -C <path>`.
- NREL: at most 1 request per second; parallel streams gave one HTTP 429, so download sequentially.
- `py scripts/34_site_gate.py` without flags overwrites `gate_{result,r,dist}.csv`: do not re-run it (M29: one run only).
- qa has no web and its hook blocks a literal `>`; the Leader does web checks.
- Worktree `agent-a3b8b790fa41f4204` (T43 worker, merged) is still open; remove with `git worktree remove`.
- Commits carry no Claude attribution (User rule). Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- final site list (M28 says it returns to the User): 10 sites, shown in chat, not explicitly approved yet.
- the User asked on 2026-12-23 that the Director reviews, approves and holds the meeting on the results and problems below.

## 7. Next step
- do (Director): (1) APPROVE / REVISE / REJECT T42 and T43; (2) hold `/meeting` on:
  - a. the design change 12 -> 10 sites (3 / 3 / 2 / 2) versus the M28 framework, and its wording in the paper; adding candidates or relaxing thresholds is closed by M29;
  - b. statistics with n = 10: exact two-sided Wilcoxon minimum p 0.0020 (0.0059 after Holm x3), a floor and not power; mekong and offshore descriptive only; within-regime transfer has one pair in each of these regimes;
  - c. full download 2007-2021 for the 10 sites: 150 site-years, 36 already local (C1, C3, T1, O1 2016-2021; the other six 2016-2017), 114 requests, about 0.6 GB, estimated 0.5-1 h sequential; M27 condition 6 needs a probe of one 2007-2015 site-year first;
  - d. order of the next tasks: download, dataset build with the date split, T4-hour budget, pre-registration before any model run.
- done when: T42 and T43 have a Director decision in STATUS, the site list is approved, the meeting decision is recorded; then the Leader writes the download contract.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection scripts` -> only `rule.md` wording (section 6); no threshold, queue or candidate changed (not yet seen by qa).
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `py scripts/34_site_gate.py --selftest` -> `selftest OK ...`.
  5. No model training or scoring before a pre-registration commit; no data year other than 2016-2017 in `data_raw_sites/` until the download contract exists.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...`; `grep -rn "0\.7\b\|0\.85\|SPLIT=" scripts/` -> empty.
  8. `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`.
