# HANDOFF — 2026-12-23 20:07 — leader — to the Director: approve T44 (data) and T45 part a (code)

Overwritten by `/handoff`. The next chat gets this file at start (hook `session_start.py`). Facts only; write "none" instead of deleting a section.

## 1. Current task
- task_id / state / path (light | full): T44 APPROVAL_PENDING (code and data, both qa PASS); T45 part a APPROVAL_PENDING (code, qa PASS round 2), part b (150-file verification and build) not started. Both full loop.
- contract: `tasks/STATUS.md` sections T44, T45 and "Mandatory checks shared by T44 and T45".
- branch / worktree / last commit: T44 is on `main` (code merge `0400c9e`, made before the Director step on the User's instruction; manifest `129efa6`). T45 is on `worktree-agent-a67cbfdbcf6ffb8d5`, `49d5b80`, not merged. `main` is pushed.

## 2. Verified (command -> real output)
Run by the Leader in this chat:
- `py scripts/24_shift_check.py --full` (start of shift) -> `tong: 64 PASS, 1 WARN, 1 FAIL, 3 NOT_VERIFIED`; FAIL = known `shap_importance_{s1,s2}`; WARN = 17 worktrees.
- `py scripts/35_download_redesign.py --selftest` -> `selftest OK: 150 tram-nam, ...`.
- `py scripts/35_download_redesign.py --copy-pilot`, then the dry listing -> `24 ban sao pilot (24 da chep), 12 da co cuc bo, 114 can tai; 0 file hong`.
- `py scripts/35_download_redesign.py --check-utc C1:2017` -> `C1 2017 utc=true cuon 7 h: DAT, 0 / 630720 o khac nhau`.
- `py scripts/35_download_redesign.py --download --only C1:2007` -> `[1/1] C1 2007 OK 5047972 byte`.
- `py scripts/35_download_redesign.py --download` -> exit 0, 113 `OK` lines, 0 error or retry lines.
- inline, non-numeric or empty fields -> `150 file; so cot {18} ; file co o trong/khong phai so: []`.
- `py scripts/35_download_redesign.py --manifest` -> `150/150 file hoan chinh -> ...manifest.csv` (126 nrel, 24 pilot_copy).
Reported by qa (own code), not rerun by the Leader:
- T44 data on `129efa6`: PASS; 150/150 hashes, rows, grids, cells; 24/24 pilot copies equal; utc comparison 0 differences; surface pressure at the wrap within 80 Pa in 150/150; no duplicated content; no key or email.
- T45 code on `49d5b80`: PASS; 36 local files built equal to qa's own build; mask equal to brute force (7.31 % of train windows lost); pilot unchanged for 8 sites; round 1 surviving mutants now killed.

## 3. NOT verified, risks, open findings
- NOT_VERIFIED: lock test of `03` with altered 2019-2021 values on real files. The auto mode check blocked that qa batch; it was not repeated. Proven on synthetic data only. Part b does not replace it.
- NOT_VERIFIED: `03 --redesign` CLI and `.npz` layout checked by qa on real files (the worker ran them on 36 files); thresholds of `02` outside 2016-2018. Colab status cell not run.
- The exact utc comparison covers one site-year; the other 149 rest on pressure continuity.
- T44 open, low: QA-T44-02 (4xx with unreadable body retried once), 03 (JSON-escaped email or plain OSError escapes the mask), 04 (two protections untested), 05 (80 Pa wrap limit alone is weak: 118 of 150 files jump more than 80 Pa at 06:45/07:00; qa suggests also requiring the last-to-first seam to be smoother than that seam). QA-T44-06: the download log exists only in the session output, not in the repo.
- T45 open: QA-T45-04 (faults `02` does not catch, documented), 05 (`03` does not require `02`: run `02` first, exit 0), 06 (`27:82` and `17:45` call `split_bounds` without a config: on a redesign site the train end falls in the locked period; fix in the model-code task), 08 (run limits of direction and temperature untested).
- Raw files exist only on this machine; the manifest cannot restore them. A private backup is not made.
- Earlier open items unchanged: T4 budget needs one timed Mamba run; Decision 67/QD-DTDL not read; dataset licence text not found; few-shot windows, `idx_locked` scoring, `run_rf` `max_samples`, LOSO RAM, checkpoints; QA-T40-01..03, QA-T39-10, QA-T39-11, QA-T41-01, QA-T41-02, QA-T42-07. `NHATKY.md` is over 500 lines (archive rule).

## 4. Files and commits touched this chat
- `760a29f` contracts, ROADMAP stage R, CLAUDE.md sections 1, 5, 7, T42 and T43 DONE; `0400c9e` merge of T44 code (`25d59cc`); `5b42524` STATUS; `129efa6` manifest; this handoff commit.
- not merged: `49d5b80` (T45: `02`, `03`, `04`, `.gitignore`, `docs/data_redesign/PROVENANCE.md`).
- data, git-ignored: `data_raw_sites/` (150 redesign files plus rejected candidates), `data_raw_utc_check/C1_2017_15min.csv`.

## 5. Environment traps
- Open chats from a terminal at `D:\Project\wind_forecast`; python = `py` 3.12.
- 21 extra worktrees are open; keep `agent-a67cbfdbcf6ffb8d5` until T45 is merged.
- About 1.2 GB of worker and qa test data in `C:\Users\User\AppData\Local\Temp\claude\s\543396004082\scratchpad` (`qa45_p7nvt975`, `raw36`, `out36b`); holds 2019-2021 values, can be removed after T45.
- `py scripts/34_site_gate.py` without flags overwrites the frozen gate files: do not run it.
- qa's hook blocks a literal `>`, script-file writes and names such as `dd`.
- Run independent slow checks in parallel (User request), none skipped. Commits carry no Claude attribution. Untracked, leave alone: `pilot_8site/paper_wind_prediction_ver2.md`, `pilot_8site/results/*.err`.

## 6. Waiting on the User
- none. The Director decides on T44 and T45 part a.

## 7. Next step
- do (Director): APPROVE / REVISE / REJECT T44 and T45 part a; say whether QA-T44-05 (stronger wrap check) and the blocked lock test on real files are required before part b.
- then (Leader): merge `49d5b80`; run `py scripts/02_verify_raw.py --redesign` (exit 0 required), then `py scripts/03_build_dataset.py --redesign`; qa of the built data; copy of the built data to the User's private Drive (M32 rule 8). A range or wrap failure is examined before a file is called bad; a file confirmed bad is downloaded once more, then stop and meet (M32 rule 7).
- done when: 150/150 site-years pass `02 --redesign`, 10 files of 525,860 rows, qa PASS, Director APPROVE. No model run.
- mandatory checks (the next worker/qa must run each one and report its real output; not run -> `NOT_VERIFIED`):
  1. `py scripts/24_shift_check.py --full` -> 0 FAIL except the known `shap_importance_{s1,s2}` line; read every WARN / NOT_VERIFIED.
  2. `git rev-parse pilot-8site` -> `683e7e6...`; `git diff -M100% --name-status pilot-8site HEAD | grep pilot_8site/ | grep -v "^R100"` -> empty.
  3. `git diff cc0ec04 HEAD -- docs/site_selection/gate_result.csv docs/site_selection/gate_r.csv docs/site_selection/gate_dist.csv docs/site_selection/candidates.csv` -> empty.
  4. `py docs/site_selection/site_metrics.py` -> `selftest: dat (23 ung vien, ...)`; `--selftest` of `34`, `35` and (after the merge) `02`, `03` -> `selftest OK ...`.
  5. No value statistic of 2019-2021 in any output, log or report; no model training or scoring before the pre-registration commit.
  6. `git status --short` shows no data files; `git grep -n -i "api_key="` shows no values; no key or email in any new file or log.
  7. `py scripts/04_data_pipeline.py --selftest` -> `selftest OK ...` with PILOT unchanged.
  8. `py scripts/02_verify_raw.py` on the pilot files -> `KET LUAN: du lieu DUNG DUOC`.
  9. `py scripts/35_download_redesign.py` -> 24 copied, 126 local, 0 to download, 0 bad; file hashes equal `docs/data_redesign/manifest.csv`.
