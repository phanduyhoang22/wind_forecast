# HANDOFF — 2026-12-24 10:49 — leader — to the Director: approve T48 (pilot cleanup) and T50 (R2b runners); then Leader: merge both, R2c, timed Mamba run

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T48 APPROVAL_PENDING (qa PASS on `f23346d`), full loop. T50 APPROVAL_PENDING (qa PASS on `35250a3`), full loop. T47 and T49 DONE and merged.
- contract: `tasks/STATUS.md` sections T48 and T50.
- branch / worktree / last commit (both local only, NOT merged, NOT pushed):
  - T48: `f23346d` on `worktree-agent-ae78e0673f0627844`, worktree `.claude/worktrees/agent-ae78e0673f0627844`.
  - T50: `35250a3` on `worktree-agent-a4d1801fba5db06a1`, worktree `.claude/worktrees/agent-a4d1801fba5db06a1`.
  - Docs and merged code: `origin/main`.

## 2. Verified (command -> real output)
By the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift) -> 63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED; FAIL = known shap line.
- After the T47 merge on `main`: `--selftest` of `04`, `08`, `11`, `27`, `28`, `29`, `33` -> all exit 0; `04` -> `lech lon nhat 4.9e-10 % dinh muc`, PILOT unchanged.
- T48, before deleting: 16/16 pilot `*_15min.csv` equal to the `.npz` files.
- Diff of `35250a3` read in full, no defect found.

Reported by qa to the Leader (own code):
- T48 on `f23346d`: PASS on AC1-4; all 16 CSV rebuilt from raw equal the `.npz`.
- T49 on `be511b6`: PASS, both CSVs equal to the committed ones.
- T50 on `35250a3`: PASS on AC1-5. Pilot output of `07`, `09`, `12` equal to `80941ce` with RF on one thread; one real LOSO fold built (3,216,132 train windows, peak 3,121 MB commit); `--selftest` of `04`, `08`, `09`, `11`, `22`, `23`, `25`-`33` pass; mandatory checks 1-9 without a new FAIL. Details in STATUS.

## 3. NOT verified, risks, open findings
- Director must confirm at the T50 approval: LOSO source-only scaling (M31 point 5) read as one MinMax per fold, fitted on the pooled train rows of the source sites and applied to every site, target included; power fixed at 0-100.
- QA-T50-01 low, but to be fixed or worked around before R3/R5: resume keys skip a different experiment silently (`07` lacks `--features`, `09` lacks the site list; a smoke run in the default `--out` counts as done). Until fixed: one explicit `--out` per experiment.
- QA-T50-02 low: `07` finds a missing column of a later site only after earlier sites have trained.
- `09` always runs the `global` folds first, but global is extended tier (M30): a LOSO-only option is needed (R2f).
- `_calib.npz` and `_val.npz` of a fold carry no site or time index; order = source sites in `--sites` order (R2c must follow it).
- Guard limit: with the guard closed, 2019-2021 wind speed and density stay readable in `d.X`; only power is hidden (after T50). Explicit `--tuned` or `--out` paths into pilot folders are not blocked. `12` without `--sites` takes pilot A, D.
- Tuning sites for the redesign are undecided (belongs to the pre-registration).
- `05_pack_for_colab.py` needs the pilot CSVs rebuilt by `03`, which overwrites the tracked `_summary_table1.csv`.
- NOT_VERIFIED: CUDA/AMP path; training time and memory on the redesign; a real Mamba run on redesign files; `09 --pool loro/match` as a full run; `10`, `16`, `18` at full size; T48 state before deletion (only the Leader checked it); everything inside `WIND_FORECAST_DATA`; Mamba kernel on Drive; Colab status cell (not run this chat); effect of the new feature sets on skill.
- QA-T45-06 (`27:82`, `17:45`): both scripts are pilot only; do not run them on a redesign site.
- M33 evidence is WEAK (qa): pilot results on wind speed, Mamba only.
- Earlier open items unchanged: Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `run_rf` `max_samples`, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 590 lines (archive rule).

## 4. Files and commits touched this chat
- On `origin/main`: `36c67da` (merge T47), `a509f79` (merge T49), docs `d0031af`, `54096ff`, `80941ce`, `f38f895` and this commit (`tasks/STATUS.md`, `NHATKY.md`, `tasks/HANDOFF.md`).
- Not merged: `f23346d` (T48: deletes 4 CSV in `pilot_8site/data/` and 4 notebooks in `pilot_8site/model/`; edits `README.md`, `CLAUDE.md`); `35250a3` (T50: `04`, `07`, `09`, `12`, `.gitignore`).
- Deleted locally under T48: 16 pilot `*_15min.csv` (git-ignored), 4 `.err` files, 23 worktrees, 13 merged branches (`git branch -d`). The T50 qa worktree was removed too.
- Deleted with the User's OK: the local T46 backup package (24 files, 495 MB); the Drive copy stays.
- Installed: none.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12. `cd` into a worktree moves the session there: use absolute paths.
- Two extra worktrees are open (section 1); keep them until merged. About 90 old local `worktree-agent-*` branches without a worktree remain; no approval to delete them.
- `scripts/19_site_checks.py` overwrites committed CSVs in `pilot_8site/results/`: do not run it directly.
- `py scripts/34_site_gate.py` without `--selftest` overwrites the frozen gate files: do not run it.
- RF comparisons are bit-equal only on one thread (`LOKY_MAX_CPU_COUNT=1`); with `n_jobs=-1` differences reach 5.3e-15.
- Some selftests take minutes on a loaded machine, and `31` can stop with `ram_guard` when RAM is full; rerun it alone.
- Old test data with 2019-2021 values in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`) and altered copies in `C:\Users\User\AppData\Local\Temp\claude\s\063319166342\scratchpad\lock`: never use them. `c8.log` in `C:\Users\User\AppData\Local\Temp\claude\s\499039682931\scratchpad` holds 2019-2021 statistics: do not quote it.
- T50 qa scratch (synthetic and pilot data only) is still in `C:\Users\User\AppData\Local\Temp\claude\s\529080888167\scratchpad\qa50`.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel, none skipped. Commits carry no Claude attribution. Untracked in the main checkout, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`.

## 6. Waiting on the User
none

## 7. Next step
- do (Director): decide T48 (`f23346d`) and T50 (`35250a3`): APPROVE / REVISE / REJECT; confirm or correct the scaling reading in section 3.
- do (Leader), after APPROVE:
  1. Merge T48; check that `pilot_8site/data/` and `pilot_8site/model/` are gone; rerun check 2; set DONE; remove its worktree without force.
  2. Merge T50; rerun `--selftest` of `04`, `09` and the callers; set DONE; remove its worktree without force.
  3. Contract R2c (`08`, `11`, `22`, `28`); then R2d (`29`, RF lags, `max_samples`), R2e (`10`, `25`, `32`), R2f (`16`, `18`, runner, `24`, checkpoints, LOSO-only option, QA-T50-01, QA-T50-02).
  4. One timed Mamba run (User exception 2026-12-24 in STATUS): own contract; train rows only; output time and memory only, no score, loss value, validation, saved weights or predictions.
  5. In that Colab session (the next one that needs Colab; none only for this): move `tmp_t06/` and `scripts/` in Drive `WIND_FORECAST_DATA` to the trash (User approved, decision line 2026-12-24 10:52 in STATUS). First check that they still hold only 8 zips and 7 files as listed in T46; anything else: stop and ask. Nothing else on Drive is approved for removal.
- done when: Director decisions on T48 and T50 recorded; both merged with the reruns above passing.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty, before and after the T48 merge. The tag predates the folder move, so after the merge the same diff without the filters shows the 8 deleted files as `D data/...` and `D model/...`.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35`, `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit, except the one timed Mamba run the User allowed on 2026-12-24 (train rows only, time and memory only).
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged and `cong suat vs windpowerlib: lech lon nhat 4.9e-10 % dinh muc`.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
