# HANDOFF — 2026-12-18 00:46 — director — pilot archive decided, data-source literature scan

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path: no task id yet. (a) Pilot archive move: decided, not started (full loop, Leader). (b) Redesign data review: data source question open (options A/B/C below). T26 phase B: ON_HOLD (unchanged).
- contract: `tasks/STATUS.md` "Approved decisions" lines 2026-12-18 (full redesign; pilot archive in `pilot_8site/`; core fixed = Mamba + SHAP).
- branch / worktree / last commit: main, `b16aafb` (pushed) + this handoff commit. No worktree opened.

## 2. Verified (command -> real output)
- `git push origin main` -> `d858d36..efdec99  main -> main` (pilot archive decision).
- `git log --oneline -1` after commit -> `b16aafb docs: redesign core fixed (Mamba + SHAP)` (push ran quiet, no error printed).
- `grep -l "results/" scripts/*.py | wc -l` -> `19`; `git ls-files results | wc -l` -> `316` (results/ 92, models 40, preds 40, preds_loso 144).
- 3 read-only research subagents (web) returned reports, chat only, no file saved. Key facts as reported (to be re-verified by qa before any paper use):
  - NREL TP-5000-85481 (full text read, docs.nlr.gov): "Observations for validation were only available to this project over Bangladesh." WRF setup test 21 days (Feb 2016), best option R = 0.230, bias 0.587 m/s, RMSE 2.070 m/s; GAN trained on US WTK, checked statistically; GAN vs 6 Bangladesh towers 2017: bias mostly ±0.5 m/s, RMSE 1.5–2.5 m/s, R mostly > 0.5. 15-min field = "one of the possible valid high-resolution fields".
  - No peer-reviewed paper found using SEA-WTK for Vietnam. No Q1 paper on short-term forecasting with measured Vietnamese data; SCADA studies are single-farm, closed data, low-tier venues (MDPI Energies 2020 10.3390/en13112873, IIETA JESA 2025 10.18280/jesa.580808, AEE 2021 10.24425/aee.2021.138274, CTU 2025).
  - All Vietnam atlases/resource papers use modelled data (AWS 2011, DTU/ESMAP, GWA BAMS 10.1175/BAMS-D-21-0075.1, SOLA 2019 10.2151/sola.2019-021, Applied Energy 2022 10.1016/j.apenergy.2021.118369, UNDP/NCHMF 2025).
  - Precedent: Zhu et al. 2020 IEEE TSTE 10.1109/TSTE.2019.2897136 trains/tests on WIND Toolkit only. Smoothing evidence: WES 2025 10.5194/wes-10-2551-2025, Vincent & Hahmann 2015 10.1175/JAMC-D-14-0047.1, Davidson & Millstein 2022 10.1002/we.2759.
  - Public measured Vietnam data (snippets only, energydata.info returned 403): GIZ/PECC3 10 masts 2012–2014 (CC-BY-4.0 per snippet; direction offset issue); World Bank/MoIT 3 masts Phan Rang, Phan Thiet, Plei Ku, Dec 2008–Feb 2009 (CC BY 4.0, WB catalog read).
  - Citation traps: Mai/Tran et al. 2026 SMS 10.36956/sms.v8i1.2774 reported RETRACTED by one agent (other agent listed it without note); Phan et al. 2021 Appl. Sci. 11:1100 uses Taiwan data, not Vietnam.

## 3. NOT verified, risks, open findings
- Research reports exist only in this chat; not saved. A formal literature dossier must be rebuilt by a worker and every citation/DOI checked by qa.
- energydata.info datasets (GIZ, ESMAP): mast heights, resolution, gaps, licence not checked (403).
- Retraction of Mai/Tran 2026 not confirmed by a second source.
- RISK carried over: T26 queue on Colab (commit `34fdaf9`) may still run C2 on the old set; not checked by this chat.
- Open from previous handoff, unchanged: reason for 2017–2021 not recorded; coastal threshold vs Bac Lieu/Soc Trang inconsistency; Section 2.2 "typical" wording false for A; no T4-hour estimate.
- Period choice (2007–2021 vs 2017–2021) asked, not answered.

## 4. Files and commits touched this chat
- `efdec99`: `tasks/STATUS.md` (decision: pilot archive in `pilot_8site/`), `NHATKY.md`.
- `b16aafb`: `tasks/STATUS.md` (decision: core = Mamba + SHAP).
- this handoff commit: `NHATKY.md`, `tasks/HANDOFF.md`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12 (project override).
- Pilot move breaks 19 scripts' default `results/` paths and `24_shift_check.py` unless fixed in the same task; Drive `results/` stays as is.
- Do not put new notes under `docs/paper/` before the move (mandatory check 5).
- Untracked, leave alone: `paper_wind_prediction_ver2.md`, `results/*.err`.
- `nrel.gov` hosts fail DNS for agents; NREL docs are at `docs.nlr.gov`. energydata.info returns 403 to automated fetch.

## 6. Waiting on the User
- Data source option: A = SEA-WTK only as "controlled benchmark" (+ 1 h re-score ablation, spectral/ramp diagnostic); B (Director recommends) = A + external check with Vietnamese GIZ/ESMAP masts after a read-only feasibility check; C = B with international public SCADA (Kelmarsh/Penmanshiel) as fallback.
- Period: 2007–2021 (Director proposal: train 2007–2018, val 2019, test 2020–2021) or keep 2017–2021.

## 7. Next step
- do: (a) Leader: check Colab T26 queue (stop before C2 if running); write the full-loop contract for the pilot archive move per STATUS decision 2026-12-18 and run worker + qa. (b) Director: get the User's answer on data source (A/B/C) and period, record as STATUS decision lines; then continue data review: split, sites, features. (c) If B/C chosen: Leader writes a read-only feasibility task for GIZ/ESMAP mast data (heights, resolution, length, gap rate, licence, overlap with SEA-WTK) and the literature dossier task (rebuild + qa citation check).
- done when: pilot moved with checks passing; data source + period decided in STATUS; dossiers QA PASS; redesign `/meeting`; pre-registration committed before any run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> expected: 0 FAIL except the known false `{s1,s2}` csv_paths line; read every WARN / NOT_VERIFIED (after the move: same result with new paths).
  2. `grep -c "2026-12-18 (User, Director chat)" tasks/STATUS.md` -> expected: 3.
  3. Colab / Drive `results/t26.log`, `results/t26_q.log` modifiedTime and last line -> expected: no C2 (`matchW8`) unit started after 2026-12-18 00:00 local; if one runs, stop the queue and record it.
  4. `git diff --stat 5187895 HEAD -- docs/preregistration_m24.md` -> expected: empty before the move; after the move `git diff -M --stat 5187895 HEAD` shows only a rename to `pilot_8site/`.
  5. `git tag -l pilot-8site` -> expected after the move: 1 tag, pointing to the commit before the move; `git diff --stat pilot-8site HEAD` shows renames plus path fixes only, no change to any result CSV content (`git diff -M100% --stat` on `pilot_8site/results/` empty of modifications).
  6. Drive `results/runs.csv` -> expected: 85118 B, md5 6dfb3cbf6fa728732c026c8bedb2b2a9, 600 rows (pilot data unchanged).
  7. Any candidate-site or new-data work: no model training or scoring before the pre-registration commit (check `git log` and Colab logs).
  8. Any literature dossier: every DOI resolved by qa; retracted papers (check Mai/Tran 2026) excluded; evidence level per entry.
