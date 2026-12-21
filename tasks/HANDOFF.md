# HANDOFF — 2026-12-21 23:31 — leader — T39 site dossier, T40 date split, T41 pilot data move

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T39 READY_FOR_QA (qa round 1 NOT_VERIFIED), full loop. T40 DONE. T41 DONE. T26 phase B ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` sections "## HANDOFF 2026-12-21 §7 mandatory checks", "## T39", "## T40", "## T41".
- branch / worktree / last commit: main; T39 work on branch `worktree-agent-ac13e2ed9e31535d5` commit `056e757` (NOT merged; worktree `.claude/worktrees/agent-ac13e2ed9e31535d5` kept; qa worktree `.claude/worktrees/agent-a720595238a537f30` also open); main last commit = this handoff commit after `833e9bc`.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start of shift) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED` (FAIL = known `shap_importance_{s1,s2}`; WARN = 16 worktrees).
- Drive connector: `t26.log` modifiedTime `2026-12-17T17:27:13.141Z`, `t26_q.log` `2026-12-17T17:27:13.114Z`; `t26_q.log` content `ep 01 train=0.01489 val=0.00410 89.9s` = `nn.MSELoss()` (`scripts/07_run_benchmark.py:118`) on [0,1]-scaled target, seconds/epoch. Drive `runs.csv` fileSize 85118; `git show pilot-8site:results/runs.csv | md5sum` -> `6dfb3cbf6fa728732c026c8bedb2b2a9`, 85118 B.
- T40: `git merge --no-ff worktree-agent-a584c3baba3b9c89a` -> `388c25a`; `py scripts/04_data_pipeline.py --selftest` on main -> `selftest OK: REDESIGN moc 2018/2019/2020, PILOT == phan so cu tren 8 tram`. qa PASS (report summarized in STATUS T40).
- T39 Leader pre-check: `py .claude/worktrees/agent-ac13e2ed9e31535d5/docs/site_selection/site_metrics.py` -> `selftest: dat (22 ung vien, gwa=bo qua)`.
- T41: merge -> `6c89401`; md5 lists of moved ignored files before/after -> `diff` empty for data_v2 CSV, data_2016 CSV, data_raw, data_raw_2016, data_raw_gate; `ls -d data_*` -> no such file; `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC`; shift check on main -> `tong: 62 PASS, 3 WARN, 1 FAIL, 3 NOT_VERIFIED` (WARN: origin ahead 2 before push, 19 worktrees, handoff age).
- `git push -q origin main` after each docs commit (557af50, a57e580, fcd9210, 0b76fbf, 19f4609, 833e9bc): no error printed.

## 3. NOT verified, risks, open findings
- T39 AC5(7) NOT_VERIFIED: qa hook `.claude/hooks/qa_readonly.py` blocks curl/wget (QA-T39-01). Open: PDP8 quotes (768/QD-TTg, 262/QD-TTg, 1509/QD-BCT) verbatim, 5 DOIs + Crossref updates, one live source per candidate, Mai/Tran et al. 2026 SMS DOI 10.36956/sms.v8i1.2774 retraction (DOI from HANDOFF commit 3af0263).
- T39 low findings to fix by worker in round 2: QA-T39-02 rule.md §6 omits `pilot_8site/data_raw_gate/` 2021 series near M1/C2 and that project distances were known when the 10 km radius was set; QA-T39-03 sea-cell to PDP8 region assignment undefined; QA-T39-04 wording (raw file 5.01 MB min, GWA licence CC BY 4.0 vs NOT_VERIFIED).
- T39 risks: T2-T5 67-68 km (< 70, T5 fails if T2 kept); M3 coordinate unresolved; C3 within 2 km of the 10 km radius; status dates old (Zenodo 2022); global-land-mask ~1 km may miss small islands.
- T40 open low: QA-T40-01 locked test only in `d.idx_locked`, nothing reads it; QA-T40-02 no CLI switch for `SPLIT_CONFIG`; QA-T40-03 tz-aware index TypeError, `assert` under -O, `17` 2016-before-train assert fails under REDESIGN, `30_tsfm` `FIRST_2016 = 511`.
- T41 open low: QA-T41-01 `pilot_8site/notebooks/benchmark_colab.ipynb` line 54 still globs `{W}/data_v2/*.npz`; QA-T41-02 `pilot_8site/data_v2/PROVENANCE.md` relative links `../scripts/...` broken.
- Drive md5 of `runs.csv` not exposed by connector (size only). Colab status cell not run this chat. `17_backtest_2016`, `30_tsfm` not run with the new `pilot_8site/data_2016` default.
- Carried over: GIZ/ESMAP mast details unchecked; literature dossier not saved; Colab runner path change not run on real Colab.

## 4. Files and commits touched this chat
- `557af50` STATUS: shared §7 checks + T39, T40 contracts.
- `a57e580` STATUS: User decision pilot data move + T41 stub + Drive evidence.
- `388c25a` merge T40 (`288354e`: scripts 04, 17, 27, 32).
- `fcd9210` STATUS: T40 DONE, T41 contract. `0b76fbf` STATUS: T39 qa round 1. `19f4609` STATUS: T41 worker done.
- `6c89401` merge T41 (`764c1cb`: 19 R100 into `pilot_8site/data_v2|data_2016`, paths in .gitignore, CLAUDE.md, README.md, scripts 01-05, 09, 17, 30).
- `833e9bc` STATUS T41 DONE + NHATKY. This handoff commit: NHATKY.md, tasks/HANDOFF.md.
- Ignored data moved by plain `mv` into `pilot_8site/` (data_v2 + data_2016 CSVs, data_raw, data_raw_2016, data_raw_gate).

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Pilot data now under `pilot_8site/data_v2`, `pilot_8site/data_2016`, `pilot_8site/data_raw*`; root `data_raw*/` is git-ignored for new redesign downloads.
- qa subagents cannot use curl/wget (hook); web checks need a decision (section 6).
- Commit the contract before spawning subagents (worktrees start from HEAD).
- Worker T39 installed `tifffile`, `imagecodecs` (py -m pip). GWA raster + Zenodo CSV + TWP pages cached in scratch only (`...\scratchpad\gwa_dl`, may be cleared).
- 19 worktrees under `.claude/worktrees/` (old ones + T39 worker/qa); remove only with `git worktree remove`, no `branch -D`.
- Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- How qa verifies T39 web sources: A) qa uses the read-only `web-fetch` agent (Leader recommends); B) add a read-only GET exception to `.claude/hooks/qa_readonly.py`.
- Final 12-site list (after T39 merge + gate download + gate script).
- Vietnamese copy of `docs/design_rationale.md`: not asked yet.

## 7. Next step
- do (Leader): get the User's A/B answer; send worker T39 round 2 (fix QA-T39-02..04 in `docs/site_selection/**`); qa round 2 incl. web checks; merge T39 on PASS. Then contract: gate download 2016-2017 for the 15 non-pilot candidates into a new root `data_raw*` folder (NREL probe first, one site-year) + gate script (G0-G4 of rule.md) -> ranked 12 + reserves to the User. In parallel: `docs/design_rationale.md`, mast feasibility (read-only), literature dossier.
- done when: T39 qa PASS and merged; gate results committed; User approves 12 sites.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git log --format="%h %ci" -1 056e757` (rule + candidate list) is earlier than every file time in the new gate `data_raw*` folder; gate reads only 2016-2017 rows; no model training/scoring before a pre-registration commit.
  4. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no email in any new file.
  5. Every PDP8 quote verbatim vs an official/legal text, every DOI resolves, Crossref update check, Mai/Tran 2026 (10.36956/sms.v8i1.2774) retraction status with evidence; each active candidate has a live capacity/zone source.
  6. `py docs/site_selection/site_metrics.py` -> `selftest: dat`; regime labels match rule.md thresholds.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...`; `grep -rn "0\.7\b\|0\.85\|SPLIT=" scripts/` -> empty.
  8. `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC` (pilot data at new paths).
