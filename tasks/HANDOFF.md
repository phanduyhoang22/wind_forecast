# HANDOFF — 2026-12-21 23:50 — director — T39 qa web-access decision (option A)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T39 READY_FOR_QA (qa round 1 NOT_VERIFIED), full loop; unblocked by the User decision below. T40 DONE, T41 DONE. T26 phase B ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` sections "## HANDOFF 2026-12-21 §7 mandatory checks", "## T39"; decision line "2026-12-21 (User, Director chat): T39 qa web access = option A" in "Approved decisions".
- branch / worktree / last commit: main `4ca80bd` (pushed) before this handoff commit. T39 work still on branch `worktree-agent-ac13e2ed9e31535d5` commit `056e757` (NOT merged; worktree `.claude/worktrees/agent-ac13e2ed9e31535d5` kept; qa worktree `.claude/worktrees/agent-a720595238a537f30` open). No worktree opened by this chat.

## 2. Verified (command -> real output)
- `git log --oneline -12` -> top `05de177 docs: leader handoff, T39 waiting on qa web-check decision` (leader handoff newer than the director one the hook first showed).
- `py <scratch>/dec.py` (adds STATUS decision line + NHATKY entry) then `git diff --stat` -> `NHATKY.md | 5 +++++`, `tasks/STATUS.md | 1 +`.
- `git commit` + `git push -q origin main` -> `4ca80bd docs(T39): qa web checks via web-fetch agent (User decision)`, no push error.

## 3. NOT verified, risks, open findings
- Not tested whether a `qa` subagent can call the `web-fetch` agent (qa tools listed as Read, Glob, Grep, Bash; it may have no Agent tool). If it cannot: Leader runs `web-fetch` itself and passes the fetched evidence to qa, or qa reports NOT_VERIFIED; tell the User which path was used.
- `py scripts/24_shift_check.py --full` not run this chat (Director role).
- Carried over from leader handoff 23:31: QA-T39-01 (web checks: PDP8 quotes 768/QD-TTg, 262/QD-TTg, 1509/QD-BCT verbatim; 5 DOIs + Crossref; live source per candidate; Mai/Tran 2026 DOI 10.36956/sms.v8i1.2774 retraction); QA-T39-02..04 (low, worker round 2); T39 risks T2-T5 67-68 km < 70, M3 coordinate unresolved, C3 near 10 km radius, Zenodo 2022 status dates, global-land-mask ~1 km; QA-T40-01..03; QA-T41-01 (`pilot_8site/notebooks/benchmark_colab.ipynb` line 54 old glob), QA-T41-02 (PROVENANCE relative links); Colab status cell, `17_backtest_2016`, `30_tsfm` not run at new paths; GIZ/ESMAP mast details; literature dossier not saved.

## 4. Files and commits touched this chat
- `4ca80bd` tasks/STATUS.md (decision line), NHATKY.md.
- This handoff commit: NHATKY.md, tasks/HANDOFF.md.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12 (`python` in Git Bash hits the Windows Store stub: use `py`).
- Pilot data under `pilot_8site/data_v2`, `pilot_8site/data_2016`, `pilot_8site/data_raw*`; root `data_raw*/` git-ignored for new redesign downloads.
- qa hook blocks curl/wget: web checks go through the `web-fetch` agent (decision above); do not edit `.claude/hooks/qa_readonly.py`.
- Commit the contract before spawning subagents (worktrees start from HEAD).
- 19 worktrees under `.claude/worktrees/`; remove only with `git worktree remove`, no `branch -D`.
- Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- Final 12-site list (after T39 merge + gate download + gate script).
- Vietnamese copy of `docs/design_rationale.md`: not asked yet.

## 7. Next step
- do (Leader): worker T39 round 2 (fix QA-T39-02..04 in `docs/site_selection/**`); qa round 2 incl. web checks via `web-fetch`; merge T39 on PASS (Director approval needed: full loop). Then contract: gate download 2016-2017 for the 15 non-pilot candidates into a new root `data_raw*` folder (NREL probe first, one site-year) + gate script (G0-G4 of rule.md) -> ranked 12 + reserves to the User. In parallel: `docs/design_rationale.md`, mast feasibility (read-only), literature dossier.
- done when: T39 qa PASS, Director APPROVE, merged; gate results committed; User approves 12 sites.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git log --format="%h %ci" -1 056e757` (rule + candidate list) is earlier than every file time in the new gate `data_raw*` folder; gate reads only 2016-2017 rows; no model training/scoring before a pre-registration commit.
  4. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no email in any new file.
  5. Every PDP8 quote verbatim vs an official/legal text, every DOI resolves, Crossref update check, Mai/Tran 2026 (10.36956/sms.v8i1.2774) retraction status with evidence; each active candidate has a live capacity/zone source; each web check names the URL fetched by `web-fetch` and the quoted line, else NOT_VERIFIED.
  6. `py docs/site_selection/site_metrics.py` -> `selftest: dat`; regime labels match rule.md thresholds.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...`; `grep -rn "0\.7\b\|0\.85\|SPLIT=" scripts/` -> empty.
  8. `py scripts/02_verify_raw.py` -> `KET LUAN: du lieu DUNG DUOC` (pilot data at new paths).
