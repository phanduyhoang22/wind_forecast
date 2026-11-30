# T24 — pretraining corpus of the zero-shot TSFM (contamination check)

Read 2026-11-30 by the T24 worker. Models used: Chronos-Bolt-base (M1). TTM r2 (M2) not used in phase A. WindFM not used.

## Chronos-Bolt-base (`amazon/chronos-bolt-base`, 205M params, Apache-2.0)
- Model card (https://huggingface.co/amazon/chronos-bolt-base): only "trained on nearly 100 billion time series observations"; no dataset list. It states the 27 zero-shot benchmark datasets of the Chronos paper (Benchmark II) were not seen in training.
- Maintainers (https://huggingface.co/datasets/autogluon/chronos_datasets/discussions/4, reply 2025-10-21): "Currently we are not planning to release the training data for Chronos-Bolt." So the exact Bolt corpus is **not public**.
- Closest documented corpus = original Chronos (Ansari et al. 2024, "Chronos: Learning the Language of Time Series", TMLR, https://arxiv.org/abs/2403.07815, Table 3 / Appendix B): 28 training datasets (13 pretraining-only + 15 Benchmark I), ~84B observations, plus TSMixup augmentations and KernelSynth synthetic GP series. Assumption (not confirmed by the authors): Bolt uses this corpus or a superset.

## Wind / NREL items in the documented Chronos corpus
| dataset | what | wind-related? |
|---|---|---|
| Wind Farms (Hourly, Daily) | power output of Australian wind farms (Godahewa et al. 2021, Monash repo), 1-min aggregated | **yes, wind power** (not wind speed, not Vietnam) |
| Weatherbench (Hourly, Daily, Weekly) | ERA5-based WeatherBench, 5.625 deg global grid, includes wind variables | **yes, global reanalysis incl. wind; grid covers Vietnam at very coarse resolution** |
| Solar (5 min, Hourly) | US solar power 2006, from nrel.gov solar-power-data | NREL data, but solar, not WIND Toolkit |
| Spanish Energy and Weather, KDD Cup 2018, USHCN | weather / air quality | weather incl. possibly wind, not Vietnam |

- NREL WIND Toolkit / Southeast Asia Wind Toolkit (our source): **not mentioned** in the Chronos paper; cannot be ruled out for Bolt because its corpus is unpublished.
- Our test period (2021-04..12, modelled NREL SEA Wind Toolkit v3, 100 m) is not in any listed dataset; WeatherBench is a different, much coarser reanalysis.

## Consequence for reporting
- Corpus not confirmed disjoint (Bolt corpus unpublished; wind power + global reanalysis with wind present in the documented Chronos corpus) -> T24 results stay **descriptive with a contamination disclosure**, per the T24 contract.
