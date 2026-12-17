# HANDOFF — 2026-12-18 00:25 — director — full redesign decided, research phase next

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path: no task yet for the redesign (full loop when contracts are written). T26 phase B: ON_HOLD (Director line 2026-12-18, User decision).
- contract: `tasks/STATUS.md` "Approved decisions" line 2026-12-18 (full redesign, ~3 months, scope = everything reopened; keep by default SEA-WTK, verify gate, feature build, statistics protocol, pipeline code; new design via `/meeting`, pre-registered before any run; 8-site results = pilot) + T26 Director line 2026-12-18.
- branch / worktree / last commit: main, `57fe0f4` (pushed). No worktree opened this chat.

## 2. Verified (command -> real output)
- `git push origin main` -> `06df874..57fe0f4  main -> main`.
- `git log --oneline -3` -> `57fe0f4 docs: full redesign decision, T26 phase B on hold`, `06df874 docs: data justification notes ...`, `34fdaf9 docs(T26): phase B resumed on free T4 (C1 11/12)`.
- `docs/t25_availability.md` (read): SEA-WTK v3 serves 2007–2021 at 15 min / 100 m; CSV limit 10,000 requests/day, 1 per s, 1 site x 1 year per request.
- Web search 2026-12-17 (abstracts only): Vietnamese studies use closed one-farm SCADA (Binh Thuan Thai Hoa, Ninh Thuan, Soc Trang, Gia Lai) or ERA5/WRF for resource assessment; none found with multi-regime short-term forecasting on public data or with SEA-WTK. List in `docs/data_justification_notes.md` section 4.

## 3. NOT verified, risks, open findings
- RISK: commit `34fdaf9` (2026-12-17 23:37, another Leader chat) resumed T26 phase B on Colab (C1 11/12). The queue cell may still be running C1 unit 12 and then C2 on the old 8-site set, against the ON_HOLD decision. Not checked by this chat.
- Possible inconsistency in site selection (Section 2.2): Mekong Delta candidates (Bac Lieu, Soc Trang) rejected at "mean 5.1–5.6 m/s" while the coastal threshold was later relaxed to 5.5 m/s to accept site F. Per-candidate means not checked.
- Section 2.2 wording "first site of each regime typical of Vietnamese wind-energy zones" is false for A (Ha Noi, 4.5 m/s).
- Reason for choosing 2017–2021 (5 of 15 years) is not recorded anywhere.
- `docs/data_justification_notes.md` section 5 checks not done: full texts, DOIs, journal ranks, SEA-WTK licence/citation, NREL validation (NHAT_KY says NREL validation towers were in Bangladesh only), precedents quoted from memory (Draxl 2015, Buster 2024 Nature Energy, Pangu/GraphCast).
- No T4-hour estimate yet for any redesign option.

## 4. Files and commits touched this chat
- `06df874`: new `docs/data_justification_notes.md` (conditions for writing about modelled data, reviewer reply, Vietnamese literature, open checks); `NHATKY.md`.
- `57fe0f4`: `tasks/STATUS.md` (Approved decisions line 2026-12-18; T26 Director line ON_HOLD), `NHATKY.md`.
- this handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast` (not VS Code `d:`); python = `py` 3.12 (project override).
- Do not put new notes under `docs/paper/`: mandatory check 5 allows only 2 changed files there.
- Untracked, leave alone: `paper_wind_prediction_ver2.md`, `results/*.err`.
- Old 18 worktrees still listed (shift-check WARN).

## 6. Waiting on the User
- Discussion continues next chat (User request): remaining parts to review one by one (models, experiments, statistics, framing) before the redesign meeting.
- Approval of the pre-meeting research tasks (4 dossiers below) when the Leader writes them.

## 7. Next step
- do: (a) Leader first checks Colab: if the T26 queue is running, stop it after the current unit finishes (no C2 on the old set), sync outputs to Drive, record in STATUS. (b) Continue the User discussion (Director) or write Task Contracts (Leader) for 4 pre-meeting dossiers: (1) literature review 2023–2026 (full texts, Q1, Mamba/SSM, TSFM, transfer, Vietnam); (2) Vietnam wind-zone map (PDP8 zones, real project clusters, monsoon) -> written site criteria -> candidate list using climatology only (mean, correlation, distance), no model run; (3) time/split design using 2007–2021 with an untouched test set covering all monsoon seasons; (4) T4-hour budget per option (8/10/12 sites, seeds, model list) from measured run times in RESULTS. Then `/meeting` redesign, then pre-registration commit.
- done when: the 4 dossiers have QA PASS, the redesign meeting decision is recorded in `tasks/MEETINGS.md` and STATUS, and the new pre-registration is committed before any run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED.
  2. `grep -n "2026-12-18 (User, Director chat): full redesign" tasks/STATUS.md` -> expected: 1 line; `grep -n "T26 phase B ON_HOLD" tasks/STATUS.md` -> expected: 1 line.
  3. Colab / Drive `results/t26.log`, `results/t26_q.log` modifiedTime and last line -> expected: no C2 (`matchW8`) unit started after 2026-12-18 00:00 local; if one runs, stop the queue and record it.
  4. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty (old prereg stays as the pilot record).
  5. `git diff --stat 6d2819a HEAD -- docs/paper/` -> expected: only `section2_data_methods.md`, `section3_results_transfer.md`.
  6. Drive `results/runs.csv` -> expected: 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows, 15 per (model, site) (pilot data unchanged).
  7. Any candidate-site work: no model training or scoring on a new site before the pre-registration commit (check `git log` and Colab logs).
