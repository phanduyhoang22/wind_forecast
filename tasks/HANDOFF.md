# HANDOFF — 2026-12-21 21:26 — director — redesign: period, mast check B, split (M27), site framework (M28)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): no task id yet. Decisions recorded; Leader must write contracts. T26 phase B: ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` "Approved decisions" 2026-12-21 lines (period 2007-2021; option B content + 5 conditions; design_rationale file; M27 split; M28 site framework). Minutes: `tasks/MEETINGS.md` M27 (DECIDED), M28 (framework decided, site list pending).
- branch / worktree / last commit: main, `494e1f2` (pushed) before this handoff commit. No worktree opened by this chat.

## 2. Verified (command -> real output)
- `git push -q origin main` after each docs commit -> `c78271a`, `1e3c772`, `438e3a8`, `62195a1`, `494e1f2` (no error printed).
- `py <scratch scan of References/ and tailieu_rieng/ PDFs>` -> VMamba-WSP (Energy Reports 2026, ERA5) states ERA5 "is a reanalysis reference, not an in-situ observation", no mast validation; Despotovic (HAL 2025) uses 70 SiAR stations; energies-18-01155 uses SCADA of 5 farms.
- qa M27 (subagent, read-only): split = `SPLIT=(0.70,0.15)` `scripts/04_data_pipeline.py:30`; fraction copies in `04:171`, `17_backtest_2016.py:45`, `27_loso_scaler.py:82/324`, `32_shap_validate.py:373`, `28_references.py:113`.
- worker M27: pilot E1 train_s from runs.csv ~22 T4-h (8 sites x 5 seeds); option A estimate ~65 T4-h (linear assumption).
- qa M28: pilot gate r computed on 2021 (= pilot test year; PROVENANCE line 109); B-D r = 0.80 all years; Wilcoxon exact min p n=8 0.0078 (0.023 Holm x3), n=12 0.00049 (0.0015).
- worker M28: 19 candidates with coordinates and sources in MEETINGS M28 (Zenodo dataset https://zenodo.org/records/6517279; coast km via `21_coast_distance.coast_km`; scratch script `C:\Users\User\AppData\Local\Temp\claude\s\392596818677\scratchpad\coast.py`).

## 3. NOT verified, risks, open findings
- `py scripts/24_shift_check.py --full` not run this chat; Drive checks (t26_q.log unit name, runs.csv size/md5) not done.
- Candidate sites: not checked against SEA-WTK or Global Wind Atlas wind means; Zenodo coordinates have errors (Phuoc Minh, Dak Hoa); island risk O1/O3/O6 UNVERIFIED; PDP8 offshore regional split (Decision 262 numbers) not checked in the decision text; Decision 768/QD-TTg not read.
- Gate distance risks: M2-M3 81 km, C1-C2 72 km, T2-T5 77 km.
- QA-M28-01 (medium): pilot gate used test-year data (disclose in paper). QA-M28-02 (low): Bac Lieu/Soc Trang rejection reason inconsistent with 5.5 m/s threshold.
- T4-hour estimates linear; LOSO/few-shot cost and NREL download volume unmeasured.
- ENSO years (2015-16 El Nino, 2020-21 La Nina) not checked against an index.
- Carried over: Mai/Tran 2026 retraction unconfirmed; literature dossier not saved; GIZ/ESMAP mast details unchecked (403); Colab runner path change not run on real Colab.

## 4. Files and commits touched this chat
- `c78271a` STATUS + NHATKY: period 2007-2021, option B chosen.
- `1e3c772` STATUS + NHATKY: option B content/conditions, design_rationale decision.
- `438e3a8` MEETINGS M27, STATUS, NHATKY: split decision.
- `62195a1` MEETINGS M28 minutes (pending). `494e1f2` M28 framework decision in MEETINGS + STATUS.
- this handoff commit: NHATKY.md, tasks/HANDOFF.md.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- Pilot outputs under `pilot_8site/`; old paths in STATUS/RESULTS/MEETINGS stay as written.
- Subagent worktrees started at older commits than main (qa M27/M28 did not see the M27/M28 entries): commit the brief before spawning, or paste it into the prompt.
- NREL API host `developer.nlr.gov`; key/email only from env vars `NREL_API_KEY`, `NREL_EMAIL`, never in files.
- Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- Final 12-site list (after the Leader's site-finding research + gate).
- Vietnamese copy of `docs/design_rationale.md` for the committee: not asked yet (offered).

## 7. Next step
- do (Leader): write contracts and run worker + qa for: (1) site-finding task: web + literature research (Global Wind Atlas 100 m means, operating/licensed capacity sources, PDP8 Decision 768/QD-TTg text, papers) on the 19 M28 candidates and any better ones, then freeze rule + candidate list by commit, then SEA-WTK download of 2016-2017 per candidate (User OK) and gate script (r all pairs < 0.8, >= 70 km within regime, island check, mean wind) -> ranked list of 12 + reserves to the User; (2) date-split refactor (one shared helper; M27); (3) NREL size/time probe (part of 1); (4) `docs/design_rationale.md`; (5) mast feasibility (GIZ/PECC3, WB/MoIT; read-only); (6) literature dossier. Then tuning re-run on val 2018 and T4 budget (after sites fixed).
- done when: User approves the 12 sites; all dossiers qa PASS; redesign items fixed; pre-registration committed before any model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `shap_importance_{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. Drive `results/t26.log`, `results/t26_q.log` -> modifiedTime still `2026-12-17T17:27Z`; name the unit in `t26_q.log` and record in STATUS.
  4. Drive `results/runs.csv` -> 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows.
  5. Rule + candidate list commit exists BEFORE any gate download (`git log` order vs file times of downloads); gate uses only 2016-2017 rows; no model training/scoring before the pre-registration commit.
  6. Downloads: only years 2016-2017 for candidates, saved under a new `data_raw*` folder, git-ignored; `git status` shows no data files; no key/email in any file or log (`git grep -n -i "api_key="` shows no values).
  7. Every site/literature source and DOI resolved by qa; Mai/Tran 2026 retraction checked; each candidate has a capacity/zone source or is dropped.
  8. Date-split refactor: no remaining fraction literal (`grep -rn "0\.7\b\|0\.85\|SPLIT=" scripts/`), same year boundaries for all sites, purge + train-only scaler unchanged (selftest).
