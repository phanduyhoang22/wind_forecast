# HANDOFF — 2026-12-21 14:27 — director — keep SEA-WTK, NREL year check before period decision

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path: no task id yet. (a) NREL API year check: decided 2026-12-21, not started (read-only, no download; Leader to decide light vs full loop). (b) Pilot archive move to `pilot_8site/`: decided 2026-12-18, not started (full loop). (c) Period choice and external mast check (A/B/C): open. T26 phase B: ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` "Approved decisions" lines 2026-12-18 (x3) and 2026-12-21 (SEA-WTK kept, API check).
- branch / worktree / last commit: main, `75608eb` (pushed) + this handoff commit. No worktree open.

## 2. Verified (command -> real output)
- `grep data_v2/PROVENANCE.md` -> line 18 `3 km / 15 phút, 2007–2021`; source endpoint `wtk-seasiawind-v3-download`, downloaded 2026-09-11.
- `ls data_raw` -> per-site yearly files `Tram_*_2017_15min.csv` .. `_2021_15min.csv` (2017–2021 only); `data_2016/` holds 2016. 2007–2015 not downloaded.
- `git commit` + `git push -q origin main` -> `75608eb docs: keep SEA-WTK source, API year check before period decision` (2 files, 6 insertions, push printed no error).

## 3. NOT verified, risks, open findings
- Whether NREL now offers SEA-WTK years after 2021: unknown (PROVENANCE reflects 2026-09-11).
- NREL download cap and T4-hour estimate for 2007–2021 (~3x data): not checked.
- Using 2007–2015 for training would supersede M20/T25 (2007–2015 as unseen test years) and the 2016 back-test role; must be stated in the period decision.
- Current pilot test (Apr–Dec 2021) is a partial year (misses Jan–Mar NE monsoon); redesign should test on full years.
- Carried over, unchanged: Colab T26 queue (commit `34fdaf9`) may still run C2 on the old set; reason for 2017–2021 never recorded; literature reports from 2026-12-18 exist only in that chat (dossier not rebuilt); energydata.info GIZ/ESMAP datasets unchecked (403); Mai/Tran 2026 retraction unconfirmed; coastal threshold vs Bac Lieu/Soc Trang; Section 2.2 "typical" wording false for A.

## 4. Files and commits touched this chat
- `75608eb`: `tasks/STATUS.md` (decision 2026-12-21), `NHATKY.md`.
- this handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12 (project override). In Git Bash, inline `python` hits the Windows Store stub: write scripts to the scratchpad and run `py <file>`.
- NREL docs at `docs.nlr.gov`, API at `developer.nlr.gov` (`nrel.gov` hosts fail DNS for agents). Never write `NREL_API_KEY` / `NREL_EMAIL` values anywhere.
- Pilot move breaks 19 scripts' default `results/` paths and `24_shift_check.py` unless fixed in the same task; Drive `results/` stays as is. No new notes under `docs/paper/` before the move.
- Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err` (moved 2026-12-21, T38).

## 6. Waiting on the User
- Period: 2007–2021 (Director: train 2007–2018, val 2019, test 2020–2021 full years) vs 2017–2021; decide after the API result.
- External mast check: A (SEA-WTK only) / B (Director recommends: + GIZ/ESMAP feasibility, read-only) / C (B + Kelmarsh/Penmanshiel fallback).

## 7. Next step
- do: (a) Leader: read-only NREL API check of years offered by `wtk-seasiawind-v3-download` (one tiny metadata/attribute query or API docs, no bulk download), plus download-cap facts; report years and source. (b) Leader: check Colab T26 queue, stop before C2. (c) Leader: pilot archive move (full loop). (d) Director: with API result, get User decision on period and A/B/C; record in STATUS.
- done when: available years recorded with evidence; period + A/B/C decided in STATUS; pilot moved with checks passing; dossiers QA PASS; redesign `/meeting`; pre-registration committed before any run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. NREL API check: the exact request (key redacted) and the response lines naming available years -> expected: list of years; no data file saved under `data_raw*/`; `git status` shows no new data files; no key/email in any file or log (`git grep -n -i "api_key=" ` empty of values).
  2. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED (after the move: same result with new paths).
  3. `grep -c "2026-12-18 (User, Director chat)" tasks/STATUS.md` -> expected: 3; `grep -c "2026-12-21 (User, Director chat)" tasks/STATUS.md` -> expected: 1.
  4. Colab / Drive `results/t26.log`, `results/t26_q.log` modifiedTime and last line -> expected: no C2 (`matchW8`) unit started after 2026-12-18 00:00 local; if one runs, stop the queue and record it.
  5. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty before the move; after the move `git diff -M --stat 5187895 HEAD -- docs/preregistration_m24.md pilot_8site/docs/preregistration_m24.md` shows only a rename to `pilot_8site/`.
  6. `git tag -l pilot-8site` -> expected after the move: 1 tag on the commit before the move; `git diff -M100% --stat pilot-8site HEAD -- pilot_8site/results/` shows no content modification of any result CSV.
  7. Drive `results/runs.csv` -> expected: 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows.
  8. Any new-data work: no model training or scoring before the pre-registration commit (check `git log` and Colab logs).
  9. Any literature dossier: every DOI resolved by qa; retracted papers (check Mai/Tran 2026) excluded; evidence level per entry.
