# HANDOFF — 2026-12-23 15:49 — leader — T39 qa PASS, waiting for APPROVE; T42 contract ready

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T39 QA_PASSED, not approved, not merged, full loop. T42 (gate download + gate script) TODO, full loop, starts only after the T39 merge. T26 phase B ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` sections "## T39", "## T42", "## HANDOFF 2026-12-21 §7 mandatory checks"; decision line "2026-12-23 (User, Leader chat)" (no meeting for the rule 3.5 correction).
- branch / worktree / last commit: T39 = branch `worktree-agent-a7eaa123fac869167`, commit `aa21ad8`, worktree `.claude/worktrees/agent-a7eaa123fac869167` (contains rounds 1-3). main was `6c0be15` before this handoff commit.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (main) -> `tong: 63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known `shap_importance_{s1,s2}`; WARN = 20 worktrees, handoff age.
- `git rev-parse pilot-8site` -> `683e7e6297d1e3afaac7ec172be6e2a78be4a03b`; `pilot_8site/` diff filter -> empty.
- `py docs/site_selection/site_metrics.py` at `aa21ad8` -> `selftest: dat (22 ung vien, gwa=bo qua)`.
- csv compare before/after `aa21ad8` -> `cot doi: ['note']`.
- Haversine of the distances written in `aa21ad8` -> M3 14.68/17.80, M4 6.76 (written 6.7), C4 24.57, T2 344.4, O5 16.3/21.9/31.4 km.
- web-fetch (Leader-run) of Decision 262 Phu luc II Bang 2, verbatim -> Quang Tri..Quang Ngai = Trung Trung Bo; Binh Dinh..Binh Thuan incl. Khanh Hoa = Nam Trung Bo.
- Reported by qa, not rerun by the Leader: `04_data_pipeline.py --selftest` -> `selftest OK: REDESIGN moc 2018/2019/2020, ...`; `02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC, ...`; fraction grep empty; no root `data_raw*` folder.

## 3. NOT verified, risks, open findings
- `aa21ad8` (wording fixes QA-T39-06..09) was made after qa and was not seen by qa.
- Open, low: QA-T39-10 (dossier.md omits O4-M1 68.7 km and O4-M5 57.0 km), QA-T39-11 (dossier "Part II.6" location, NREL API limits in rule.md section 7, two Vietnamese quotes, newer Zenodo version not mentioned).
- NOT_VERIFIED: Decision 1682/QD-TTg (amends 262) not read; OSM border source and Vinh Hoang's pre-2025 province; GWA licence; project status in 2026 for rows based on 2022 Zenodo data.
- Gate risks: C1-C2 72.4 km (limit 70) may change on the returned grid cell; C3 has < 2 km relevance margin; T2-T5 67.5 km fails 70; M3 coordinate may be wrong (reserve only); C1-O3 correlation near 0.80 in pilot data (qa).
- Colab status cell not run. Earlier open items unchanged: QA-T40-01..03, QA-T41-01, QA-T41-02, `17_backtest_2016` and `30_tsfm` not run at new paths, GIZ/ESMAP mast details, literature dossier not saved.
- rule.md section 4 names `data_raw_2016/` and `data_raw/`; the real paths are `pilot_8site/data_raw_2016/` and `pilot_8site/data_raw/` (T42 contract has the real ones).
- `NHATKY.md` is ~500 lines (archive rule: > 300 lines, entries older than 30 days).

## 4. Files and commits touched this chat
- main: `9374e4f` (STATUS, T39 round 3), `6c0be15` (STATUS, T42 contract), this handoff commit (STATUS, NHATKY, HANDOFF).
- T39 branch: `e0e0de3` (worker round 3), `aa21ad8` (Leader wording fixes): `docs/site_selection/{rule.md,candidates.csv,dossier.md,site_metrics.py}`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- A `cd` into a worktree moves the session there; use `git -C <path>` from main instead.
- qa has no web and no Agent tool: the Leader runs `web-fetch` and passes the reports. Reports R1-R6: `C:/Users/User/AppData/Local/Temp/claude/s/264991898749/scratchpad/t39_webfetch_reports.md` (temp folder, may be cleared).
- The qa hook blocks commands with a literal `>`; qa runs git only in its own worktree.
- Commit the contract before spawning subagents (worktrees start from HEAD).
- T39 worktrees still open: `agent-a7eaa123fac869167`, `agent-a9a98e71ffd45c6a7`, `agent-ac13e2ed9e31535d5`, `agent-a720595238a537f30`, `agent-aedcef2634f894b3e`. Remove only with `git worktree remove`, no `branch -D`.
- Commits carry no Claude attribution (User rule). Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- APPROVE of T39 (merge `aa21ad8` into main): asked at the end of this chat, not answered.
- Later: final 12-site list (after T42); whether to make a Vietnamese copy of `docs/design_rationale.md` (not asked yet).

## 7. Next step
- do: get the APPROVE for T39 (Director chat or User); merge the T39 branch into main, record the merge commit in STATUS, push, remove T39 worktrees; then T42: worker writes `scripts/34_site_gate.py`, qa, Leader probe of one site-year, remaining downloads, gate run, qa of the result, 12 sites to the User.
- done when: T39 merged and DONE; T42 gate results committed with qa PASS; User has the ranked 12 + reserves.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff e0e0de3 aa21ad8 -- docs/site_selection` -> only the `note` column and wording; no threshold, coordinate, gate item or pick order changed (not yet seen by qa).
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (22 ung vien, ...)`.
  5. Commit times of `056e757`, `e0e0de3`, `aa21ad8` and the T39 merge are earlier than every file time in `data_raw_sites/`; gate reads only 2016-2017 rows; no model training/scoring before a pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...`; `grep -rn "0\.7\b\|0\.85\|SPLIT=" scripts/` -> empty.
  8. `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`.
