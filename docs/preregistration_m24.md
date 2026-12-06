# Pre-registration of the M24 claims (T35)

- Written: 2026-12-06 (T35, worker), from the T35 contract and the Leader decisions round 1 and round 2 in `tasks/STATUS.md` (commit 91d6f49), MEETINGS M24, and RESULTS run ids.
- Timestamp: the merge commit of this file into `main` is the pre-registration time. No result of T33, T23 LOSO, the F1 step, T32, T36, T30 or T26 had been seen or read when this file was written (the T32 GPU run of 2026-12-01 produced no rows; its re-run started 2026-12-06 and no row of it was read).
- Binding rule (M24 condition 6): later results only fill the placeholders `{...}` and select one of the frozen sentences below. They never change a test, a threshold, a family or a sentence. Meetings are held only for bugs or QA invalidation.
- No number in this file is new. Each number is either a fixed threshold or design constant, or a quote with its run id (R..) or meeting id (M..).

## 1. Common rules

- Significance level: alpha = 0.05 on the Holm-adjusted p within each family (`p_Holm < 0.05`, the convention of `scripts/08_aggregate.py`).
- Summary over seeds: mean over seeds for F1. F2 is a disclosed exception (see F2 and disclosure D3). F3 has no seeds; its summary is the median of the timing repeats.
- Skill: `skill = 1 - RMSE_model / RMSE_persistence`, with RMSE in m/s on the test split (2021-04..12, local time UTC+7). Persistence RMSE comes from `results/baselines.csv` (R01). Persistence RMSE is fixed per (site, horizon), so the mean of the per-seed skills equals the skill of the seed-mean RMSE.
- Exact Wilcoxon guard: zeros, ties or NaN in the tested values trip the guard of `scripts/22_transfer_stats.py` `compare()`. If it fires, this is a bug-class event (M24 condition 6), and no wording is selected until it is fixed.
- Holm families: F1 m = 6, F2 m = 3, F3 = decision rule, no p-values. Every family has m <= 6 (M20, M24).

## 2. Claims table

### 2.1 Confirmatory

| claim id | family | test | data | unit | summary rule | threshold | script that computes it | result file |
|---|---|---|---|---|---|---|---|---|
| F1.T.1h, F1.T.3h, F1.T.6h | F1 (Holm m = 6) | Non-inferiority of Mamba vs Transformer. `d_i = skill_Mamba,i - skill_Transformer,i`. One-sided exact Wilcoxon signed-rank on `d_i + 0.010`. H0: median(d_i) <= -0.010. H1: median(d_i) > -0.010. | E1 per-site models, 31 features, 8 sites A-H, seeds 0-4 per model, test 2021-04..12. Mamba and Transformer RMSE from `results/runs.csv` (R31). | site (n = 8) | mean over the 5 seeds | NI margin -1.0 pp skill (-0.010); pass if `p_Holm < 0.05` | new `--f1` step in `scripts/29_lgbm.py`, built in the T23 LOSO + F1 step (not in T35) | `results/f1_stats.csv` |
| F1.L.1h, F1.L.3h, F1.L.6h | F1 (Holm m = 6, same family as F1.T) | Same test with LightGBM: `d_i = skill_Mamba,i - skill_LightGBM,i`, one-sided exact Wilcoxon on `d_i + 0.010`. | Same E1 setting. LightGBM from `results/lgbm_e1.csv`, rows `stage == final`, seeds 0-4, `--lag-step 4`, one config for all horizons (R34, R39). | site (n = 8) | mean over the 5 seeds | NI margin -1.0 pp skill (-0.010); pass if `p_Holm < 0.05` | new `--f1` step in `scripts/29_lgbm.py` | `results/f1_stats.csv` |
| F2.1h, F2.3h, F2.6h | F2 (Holm m = 3) | Mamba-W LOSO under scaler S1 vs persistence. Two-sided exact Wilcoxon on per-target-site skill (M21). This is the R37 statistic, unchanged. | LOSO-W 8 folds, 19 wind-only features (W), scaler S1 (MinMax fitted on the train rows of the 7 source sites), seeds 0-2, target-site test 2021-04..12. | target site (n = 8) | median seed (R37 convention; disclosed exception to the mean rule, D3) | pass if `p_Holm < 0.05` | `scripts/27_loso_scaler.py --stats` (already run) | `results/loso8_scaler_stats.csv` (R37) |
| F3.T, F3.L, F3.C | F3 (decision rule, no p-values) | Mamba is "cheaper" than comparator X only if X's per-sample CPU latency is >= 2x Mamba's in every one of the 4 settings {batch 1, batch 256} x {1 thread, 4 threads}. X = Transformer (F3.T), LightGBM (F3.L), Chronos-Bolt-base (F3.C). | Local CPU (i5-13500H). Counting: Mamba and Transformer each make 1 multi-output pass for all 3 horizons (as `scripts/07_run_benchmark.py` builds them). LightGBM = sum of its 3 per-horizon regressors, input `--lag-step 4` (R34/R39). Chronos-Bolt-base = 1 pass at context 512. Primary Mamba mode = full-window scan (matched to Transformer full window). | setting (batch x threads) | per-sample latency = median batch time / batch size, median of >= 5 timed repeats, warm-up excluded | ratio latency_X / latency_Mamba >= 2 in all 4 settings | T33 script (`scripts/15_latency.py` option or new `scripts/31_tsfm_latency.py`, per the T33 contract) | `results/latency_tsfm.csv` |

### 2.2 Supporting and secondary (outside every Holm family)

| id | role | what | source |
|---|---|---|---|
| S-DM.T | supporting evidence for F1.T | Per-site, per-seed DM test of Mamba vs Transformer (HAC lag max(h-1, 96), HLN), reported per site and seed. Not part of F1. | `results/dm_per_seed.csv` (R31, R31c) |
| S-DM.L | not available | No Mamba vs LightGBM DM test exists, because no LightGBM per-sample predictions were saved (T23 decision 2026-11-27). No re-run. Disclosed (D7). | none |
| S-LOSO.L | secondary | Mamba-W LOSO vs LightGBM-W LOSO, 1h/3h/6h. Reported but not confirmatory, whatever `table` label the file gives these rows. | `scripts/29_lgbm.py --stats` -> `results/references_stats.csv` (after T23 LOSO) |
| S-STEP | descriptive, named separately | Mamba-step latency (recurrent mode, one new observation per call). Never used to meet the F3 rule. | T33 output `results/latency_tsfm.csv` |
| S-SUP | descriptive | Superiority of Mamba over Transformer or LightGBM: descriptive only (mean d_i, sites with d_i > 0), no extra test. | `results/f1_stats.csv` |

## 3. Frozen paper sentences

Placeholders: `{h}` horizon; `{dT}`, `{dL}` mean d_i over the 8 sites in pp of skill; `{pT}`, `{pL}` Holm-adjusted one-sided p; `{kT}`, `{kL}` number of sites with d_i > 0. The sentence chosen for each horizon is used as written.

### 3.1 F1, chosen per horizon h

- **NI vs both** (F1.T.h and F1.L.h both pass):
  "At {h}, Mamba was non-inferior to the best of Transformer and LightGBM within a pre-registered margin of -1.0 percentage point of skill (mean skill difference {dT} pp vs Transformer, Holm-adjusted one-sided p = {pT}; {dL} pp vs LightGBM, p = {pL}; n = 8 sites)."
- **NI vs one** (only one of the two passes; X = the comparator that passes, Y = the one that fails):
  "At {h}, Mamba was non-inferior to {X} within the pre-registered margin of -1.0 percentage point of skill (mean difference {dX} pp, Holm-adjusted one-sided p = {pX}), but non-inferiority to {Y} was not shown (mean difference {dY} pp, p = {pY}; n = 8 sites); we therefore do not claim non-inferiority to the best reference model at {h}."
- **NI vs none** (neither passes):
  "At {h}, non-inferiority of Mamba within the pre-registered margin of -1.0 percentage point of skill was shown neither against Transformer (mean difference {dT} pp, Holm-adjusted one-sided p = {pT}) nor against LightGBM ({dL} pp, p = {pL}; n = 8 sites)."
- Optional descriptive clause, allowed after any of the three (S-SUP): "Descriptively, Mamba's skill was higher than {X}'s at {kX} of 8 sites (no superiority test was performed)."
- Supporting DM clause (Transformer only, S-DM.T): "Per-site Diebold-Mariano tests against Transformer (per seed) are given in {table_ref}; no such test is available against LightGBM because its per-sample forecasts were not stored."

### 3.2 F2, chosen per horizon h (R37 statistic)

Placeholders: `{s}` mean skill of Mamba-W LOSO S1 over the 8 target sites; `{w}` number of sites with positive skill; `{p}` Holm-adjusted two-sided p.
- **sig** (`p_Holm < 0.05`):
  "Without any target-site labels or target data for scaling (scaler S1), cross-site Mamba-W beat persistence at {h} (mean skill {s}, positive at {w} of 8 target sites, Holm-adjusted p = {p})."
- **not sig**:
  "Without any target-site labels or target data for scaling (scaler S1), cross-site Mamba-W did not beat persistence significantly at {h} (mean skill {s}, positive at {w} of 8 target sites, Holm-adjusted p = {p})."
- Frozen caveat, appended after the "sig" sentence at 3h and at 6h (M21 condition 1, M23 condition 7): "At 3h this result depends on a single target site (H); at 6h it is reached only through the Holm step-down; with n = 8 sites, p = {p} is close to the smallest attainable value and we do not present it as robust."
- M21 conditions still bind these sentences. The 3h result depends on one site (H). The 6h significance comes through the Holm step-down. With n = 8, p = 0.047 is never sold as robust (M23 condition 7). The R37 values are already known (D3): S1 mean skill 0.093/0.089/0.125, wins 8/7/7, Holm p 0.023/0.047/0.047 (R37).

### 3.3 F3, chosen per comparator X in {Transformer, LightGBM, Chronos-Bolt-base}

Placeholders: `{rmin}`, `{rmax}` smallest and largest latency ratio latency_X / latency_Mamba over the 4 settings; `{nrep}` number of timed repeats; `{pM}`, `{pX}` parameter count; `{ramM}`, `{ramX}` peak RAM. For LightGBM, `{pX}` is the total number of leaves over its 3 regressors plus the serialized model size in bytes (Leader decision 2026-12-06, QA-T35-02). Other placeholders: `{X}`, `{Y}` comparator names; in 3.1 only, `{dX}`, `{pX}`, `{kX}` (and `{dY}`, `{pY}`) are the F1 values of that comparator as defined for T and L (in 3.3, `{pX}` is the size measure above); `{table_ref}` the paper table holding the per-seed DM tests; `{t_step}` Mamba-step per-sample latency in ms.
- **cheaper** (ratio >= 2 in all 4 settings):
  "On CPU, Mamba (full-window scan, all three horizons in one pass) had {rmin}-{rmax} times lower per-sample latency than {X} in every tested setting (batch 1 and 256, 1 and 4 threads; median of {nrep} repeats after warm-up)."
- **not cheaper** (ratio < 2 in at least one setting):
  "Mamba was not at least two times faster than {X} in every tested CPU setting (per-sample latency ratio {rmin}-{rmax}); we therefore claim no latency advantage over {X} and report only model size ({pM} vs {pX} parameters) and peak RAM ({ramM} vs {ramX})."
- Mamba-step (S-STEP), always named and always separate from F3: "In recurrent step mode (Mamba-step, one new 15-min observation per call), the per-sample CPU latency was {t_step} ms; this mode is reported separately and is not used for the cost claim."

## 4. Disclosure list (goes into the paper)

- D1 Post-hoc margin and families. The NI margin (-1.0 pp) and the Holm families F1-F3 were fixed after the E1 means had been seen descriptively. Transformer (R31): 0.153/0.220/0.282 vs Mamba 0.158/0.218/0.279 (R31). LightGBM (R39): median-seed skill 0.187/0.220/0.278. The framing is post hoc (M21, M23, M24).
- D2 Test reuse. The 2021 test split (2021-04..12) has been reused across M21, M23 and M24 and across all the analyses above.
- D3 F2 already computed. F2 was computed in R37 before this pre-registration. It is listed for completeness, not as a new test. It keeps the R37 statistic (median seed, two-sided exact Wilcoxon, Holm m = 3), which is an exception to the mean-over-seeds rule.
- D4 T23 table superseded. The T23 two-sided median-seed Holm table (m = 6, including LOSO LightGBM-W) is superseded by F1. Mamba-W LOSO vs LightGBM-W LOSO becomes secondary (reported, outside Holm).
- D5 Global Mamba. "Global Mamba" (globalW; trained on pooled data that include the target site's train rows) appears only as a pooled-training upper reference, never as transfer (M24 condition 3).
- D6 Summary rule. Earlier tables used the median-seed RMSE (M13, T23). M24 fixed the mean over seeds for F1 (M24 qa: Mamba 1h 0.158 mean over seeds (R31) vs 0.161 median seed (R39)).
- D7 No DM vs LightGBM. Per-site DM supports F1 only against Transformer. Against LightGBM it is unavailable because no per-sample predictions were stored (T23 decision 2026-11-27). LightGBM was not re-run.
- D8 Latency counting corrected. The T33 wording "Mamba = 3 models" is corrected: Mamba and Transformer are one multi-output model per site (one pass for all 3 horizons), LightGBM has 3 per-horizon regressors (latencies summed), and Chronos makes one pass.
- D9 Low power. With n = 8, the NI test has low power (M24 qa). Failing NI is not evidence of inferiority.
- D10 Earlier conditions still apply: M23 conditions (1)-(8) (contamination, information sets, modelled data, per-horizon wording) and M21 conditions (1)-(8).

## 5. Not claimable

- "equivalent", "on par", "indistinguishable", "as accurate as", or "outperforms" / "better than" for any pair, unless the matching pre-registered test passed. NI wording is allowed only as in 3.1. No superiority test exists, so "outperforms" is never claimable for F1 comparators.
- "Non-inferior to the best model" at a horizon where F1.T.h and F1.L.h did not both pass.
- Any cost or latency headline ("faster", "cheaper", "efficient on CPU") against a comparator without a passed F3 rule (M24 condition 2). Mamba-step numbers never meet the rule.
- Old latency numbers (R04, `results/latency.csv`) as evidence of a cost advantage over Transformer or Chronos (M24 qa).
- Transfer claims based on global Mamba (D5).
- Significance at a horizon where `p_Holm >= 0.05`, and "robust" significance from p = 0.047 at n = 8.
- "Measured" wind data (the data are modelled, M23 condition 6).
