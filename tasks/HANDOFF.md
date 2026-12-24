# HANDOFF — 2026-12-24 13:16 — leader — to the Director: approve T51 (R2c statistics) and T52 (timing script); then Leader: merge both, Colab timing run, R2d

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T51 APPROVAL_PENDING (qa PASS on `58b0bfa`), full. T52 APPROVAL_PENDING for the script part (qa PASS on `0aa8f55`), full; its Colab run comes after the merge. T48 and T50 DONE and merged.
- contract: `tasks/STATUS.md` sections T51 and T52.
- branch / worktree / last commit (both local only, NOT merged, NOT pushed; no shared files):
  - T51: `58b0bfa` on `worktree-agent-ae1ee1137d010b251`, worktree `.claude/worktrees/agent-ae1ee1137d010b251`.
  - T52: `0aa8f55` on `worktree-agent-a61c7285b336ff4e4`, worktree `.claude/worktrees/agent-a61c7285b336ff4e4`.

## 2. Verified (command -> real output)
By the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift) -> 63 PASS, 2 WARN, 1 FAIL, 3 NOT_VERIFIED; FAIL = known shap line.
- After the T48 merge: `ls -d pilot_8site/data pilot_8site/model` -> No such file; check 2 empty; exactly 8 `D` lines.
- After the T50 merge on `main`: `--selftest` of `04`, `08`, `09`, `11`, `22`-`33` -> 16 of 16 exit 0; `10`, `16`, `18` `--help` exit 0.
- Diffs of `58b0bfa` and `0aa8f55` read in full, no defect found.

Reported by qa to the Leader (own code; details in STATUS):
- T51 on `58b0bfa`: PASS on AC1-7, mandatory checks 1-9 without a new FAIL.
- T52 on `0aa8f55`: PASS on AC1-3, mandatory checks 1-9 without a new FAIL.

## 3. NOT verified, risks, open findings
- Director must confirm at the T51 approval: (a) design 4, DM on gapped series: autocovariance at lag k from pairs exactly k steps apart, divisor n; (b) design 5, one-sided 90 % margin from the signed residual forecast - actual, lower bound max(forecast - q, 0); (c) design 7, trailing 365 days for per-site models only.
- LOSO margins are calibrated on sites the model was trained on: coverage at the target is probably below 90 % (0.85 in a toy simulation of qa). Leader's proposal: keep it, state it in the pre-registration as an empirical result. Other points for the pre-registration: STATUS T51, qa method notes.
- For R2f, before any redesign scoring: QA-T51-01 (`08` ensemble DM averages leftover seed files), QA-T51-02 (`08` lets inf RMSE and NaN persistence pass), QA-T51-03 (pilot-folder guard only beside the running script), QA-T50-01 (resume keys; until then one explicit `--out` per experiment, and `28 --out <that folder>/references.csv` for each folder), QA-T50-02, LOSO-only option of `09`. For the pre-registration: QA-T51-04 (clip forecasts to 0-100 or not).
- QA-T52-01..03: how to handle them in the Colab run is in STATUS T52.
- For R2d: `08 --runs` needs all 17 horizons; LightGBM at 1, 4, 6 h only goes to `22 --lgbm`.
- Not contracted yet, needed before the pre-registration: the sensitivities of M30 condition 4, B-lite per-year tables, excluded-window sensitivity, seed rule, tuning sites.
- NOT_VERIFIED: everything on CUDA (AMP, kernel, memory, order check on fp16 predictions); `dm_*` and `conformal.csv` on the real pilot network predictions (not on this machine); full-size time and RAM; kernel and M1 file on Drive; Colab status cell (not run this chat).
- Earlier open items unchanged: Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `run_rf` `max_samples`, checkpoints; QA-T45-06 (`27`, `17` pilot only); QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 600 lines (archive rule).

## 4. Files and commits touched this chat
- On `origin/main`: `eb3549a` (merge T48), `e90f531` (merge T50), docs `88e942c`, `7da656e`, `81d2ad1`, `bb493f7`, `7cf2b94` and this commit.
- Not merged: `58b0bfa` (T51: `08`, `11`, `22`, `28`); `0aa8f55` (T52: new `scripts/36_time_training.py`).
- Removed: the worktrees of T48 and T50 and two qa worktrees, all without force; one stray qa test file (`x_val.npz`, pilot data) in a qa worktree.
- Installed: none.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12. `cd` into a worktree moves the session there: use absolute paths.
- The PC was set to shut down after this handoff (User request). The two worktrees above stay until merged. Old local `worktree-agent-*` branches: no approval to delete them.
- Do not run `scripts/19_site_checks.py` (overwrites committed CSVs) or `py scripts/34_site_gate.py` without `--selftest` (overwrites frozen gate files).
- Do not paste the setup cell of `notebooks/colab_resume.py` for T52: it starts the old pilot queue.
- RF comparisons are bit-equal only with `LOKY_MAX_CPU_COUNT=1`. `31` can stop with `ram_guard` when RAM is full; rerun it alone.
- Never use as evidence: old test data with 2019-2021 values or altered copies in the scratchpads of sessions 543396004082, 063319166342, 499039682931 under `C:\Users\User\AppData\Local\Temp\claude\s`; fabricated predictions in `C:\Users\User\AppData\Local\Temp\claude\s\359165373677\scratchpad` (`base_fab`, `new_fab`, `qa51`).
- qa's hook blocks a literal `>`, `mkdir`, deletions, script-file writes and names such as `dd`.
- Commits carry no Claude attribution. Untracked in the main checkout, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`.

## 6. Waiting on the User
none

## 7. Next step
- do (Director): decide T51 (`58b0bfa`) and the script part of T52 (`0aa8f55`): APPROVE / REVISE / REJECT; confirm or correct the three readings in section 3.
- do (Leader), after APPROVE:
  1. Merge T51; rerun `--selftest` of `08`, `11`, `22`, `23`, `26`-`29`; set DONE; remove its worktree without force.
  2. Merge T52; rerun `py scripts/36_time_training.py --selftest`; push; remove its worktree without force.
  3. Colab run exactly as in STATUS T52 (steps a-e, order calib, random, redesign ONCE), with the Drive cleanup of `tmp_t06/` and `scripts/` (check contents first; nothing else). Then the budget, a RESULTS.md row, qa on AC4-6, Director.
  4. Contracts R2d (`29`, RF lags, `max_samples`), R2e (`10`, `25`, `32`), R2f (`16`, `18`, runner, `24`, checkpoints and the findings of section 3).
- done when: Director decisions recorded; both merged with the reruns above passing; `timing.csv` and budget in STATUS checked by qa.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty; without the filters the diff shows the 8 files deleted in T48 as `D data/...` and `D model/...`.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35`, `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit, except the one timed Mamba run the User allowed on 2026-12-24 (train rows only, time and memory only).
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged and `cong suat vs windpowerlib: lech lon nhat 4.9e-10 % dinh muc`.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`. It prints statistics that include 2019-2021 for C1, C3, T1, O1: show only the count and verdict lines.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
