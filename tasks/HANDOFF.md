# HANDOFF — 2026-12-21 15:08 — leader — T38 pilot archive done, NREL year check

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T38 DONE (full loop). No task open. T26 phase B: ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` section T38; decisions 2026-12-21 (User, Leader chat) scope widened; NREL year check line under the 2026-12-21 data-source decision.
- branch / worktree / last commit: main, `7abf802` (pushed; before this handoff commit). Tag `pilot-8site` = `683e7e6` (pushed) = repo state before the move.

## 2. Verified (command -> real output)
- `py scripts/24_shift_check.py --full` (start of shift, before move) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED` (WARN = 16 worktrees; FAIL = known false `shap_importance_{s1,s2}_Mamba_0.csv`).
- same command on main after merge, uncommitted fixes present -> `tong: 62 PASS, 3 WARN, 1 FAIL, 3 NOT_VERIFIED` (WARN = git origin ahead 2, git dirty 3 files, 18 worktrees; same FAIL; same 3 NOT_VERIFIED). Not re-run after commit + push.
- `grep -c "2026-12-18 (User, Director chat)" tasks/STATUS.md` -> `3` at start of shift (now 4: the T38 contract quotes it; qa confirmed decision lines 47-49 = 3).
- NREL docs page https://developer.nlr.gov/docs/wind/wind-toolkit/wtk-seasiawind-v3-download/ (web-fetch, no API call) -> `names` options "2007, 2008, ... 2020, 2021", "for the years 2007 to 2021"; intervals 15, 30, 60.
- Drive search `t26*.log` -> `t26.log` and `t26_q.log` modifiedTime `2026-12-17T17:27:13Z`; `t26_q.log` shows a unit started (ep 01-02) with no unit name.
- `git diff -M100% --name-status pilot-8site 85d34ac` -> 345 R100 into `pilot_8site/`, 32 M (scripts, colab_resume.py, .gitignore, README, CLAUDE.md, HANDOFF). qa PASS (blob lists identical; runs.csv blob `838bc74a` equal).
- `git merge --no-ff 85d34ac` -> `c8fbd56`; Leader move of leftover `results/` files -> `moved 32` (31 ignored/untracked results files + `paper_wind_prediction_ver2.md`).
- `git push origin main` -> origin/main = `7abf802`.

## 3. NOT verified, risks, open findings
- HANDOFF check 3: unit started in `t26_q.log` after 2026-12-18 00:00 local (00:27) is unnamed; could be C2 (`matchW8`). No writes since; runtime likely gone. Not confirmed.
- HANDOFF check 6: Drive `results/runs.csv` size/md5 not re-read this shift.
- Colab runner `notebooks/colab_resume.py` now writes locally to `/content/wind_forecast/pilot_8site/results` (Drive `results/` unchanged); not run on real Colab.
- qa smoke run of `07_run_benchmark.py` never finished (NOT_VERIFIED); path resolution covered by shift check + selftests.
- Carried over: reason for 2017-2021 not recorded; coastal threshold vs Bac Lieu/Soc Trang; Section 2.2 "typical" wording false for A; no T4-hour estimate; Mai/Tran 2026 retraction unconfirmed; energydata.info masts unchecked; literature dossier not saved.

## 4. Files and commits touched this chat
- `683e7e6` STATUS: NREL year check, scope decision, T38 contract (tag `pilot-8site`).
- `85d34ac` (worker) move into `pilot_8site/` + path fixes; `c8fbd56` merge.
- `7abf802` CLAUDE.md §5/6/8/9 paths, `docs/data_justification_notes.md` §6, HANDOFF §5, STATUS T38 DONE, NHATKY.
- this handoff commit: NHATKY.md, tasks/HANDOFF.md.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- All pilot outputs now under `pilot_8site/` (results, docs, model, data, old notebook); scripts default to `pilot_8site/results`. Historical paths in STATUS/RESULTS/MEETINGS/NHATKY stay as written (old `results/...` = now `pilot_8site/results/...`).
- `git diff --stat` with a `-- pilot_8site` pathspec breaks rename pairing (shows additions); use full `-M100% --name-status`.
- Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.
- Empty folder `.claude/worktrees/agent-a19304611400d0ae5` held by the old chat process; delete after it closes. ~16 old agent worktrees still registered (shift check WARN).
- `nrel.gov` fails DNS for agents; NREL docs at `developer.nlr.gov` / `docs.nlr.gov`.

## 6. Waiting on the User
- Period: 2007-2021 (Director proposal: train 2007-2018, val 2019, test 2020-2021) or 2017-2021. No year after 2021 exists.
- External mast check: option A / B (Director recommends) / C.

## 7. Next step
- do: Director: get the User's answer on period and A/B/C, record as STATUS decision lines; continue data review (split, sites, features). If B/C: Leader writes a read-only feasibility task for GIZ/ESMAP masts and the literature dossier task.
- done when: period + data-source check decided in STATUS; dossiers QA PASS; redesign `/meeting`; pre-registration committed before any run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 64 PASS level on clean pushed main; 0 FAIL except the known false `shap_importance_{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty (pilot content unchanged).
  3. Drive `results/t26.log`, `results/t26_q.log` -> modifiedTime still `2026-12-17T17:27Z` (no new GPU work on the old site set); name the unit in `t26_q.log` if needed and record it in STATUS.
  4. Drive `results/runs.csv` -> 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows.
  5. Any candidate-site or new-data work: no model training or scoring before the pre-registration commit (check `git log` and Colab logs).
  6. Any literature dossier: every DOI resolved by qa; retracted papers (check Mai/Tran 2026) excluded; evidence level per entry.
