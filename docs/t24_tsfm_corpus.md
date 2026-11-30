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

---

# T24-c — contamination evidence across TSFMs (docs only, no model run)

Read 2026-11-30 by the T24-c worker. All dates below were read on 2026-11-30. NOT_FOUND = searched, not found; NOT_VERIFIED = source found but not readable from this machine. Note: `www.nrel.gov` / `developer.nrel.gov` / `research-hub.nrel.gov` did not resolve (DNS) from this machine on 2026-11-30; the lab now serves pages under `nlr.gov`.

## 1. Release dates of the NREL Southeast Asia wind data (our source)
| item | evidence | date |
|---|---|---|
| NREL news "Southeast Asia wind resource data set released through the RE Data Explorer" (3 km, 15 min, GAN-downscaled 9 km WRF driven by ERA5; no version label) | https://www.nlr.gov/news/program/2023/southeast-asia-wind-resource-data-set-released-through-the-renewable-energy-data-explorer | 2023-03-27 |
| Public S3 bucket `nrel-pds-wtk`, prefix `seasiawind/` (v1, 2017-2021, 120 objects) | S3 list API `https://nrel-pds-wtk.s3.amazonaws.com/?list-type=2&prefix=seasiawind/` (object `LastModified`) | 2022-10-17 .. 2022-10-22 |
| prefix `seasiawind_v2/` (2007-2021, 361 objects, includes 2016) | same API, `prefix=seasiawind_v2/` | 2023-01-16 .. 2023-01-24 |
| prefix `seasiawind_v3/` (2007-2021, 361 objects; `seasia_2016/2017/2021_windspeed_100m.h5` present) | same API, `prefix=seasiawind_v3/` | 2023-11-07 .. 2023-11-09 |
| AWS Open Data registry lists all three prefixes ("v3 (2007-2021) in HDF5"), no dates | https://registry.opendata.aws/nrel-pds-wtk | no date given |
| Download API docs: "Southeast Asia (Bias Corrected, Recommended)" = `/api/wind-toolkit/v2/wind/wtk-seasiawind-v3-download` (2007-2021, 15 min); "Southeast Asia (Original)" deprecated (2017-2021) | https://developer.nlr.gov/docs/wind/wind-toolkit/ | no release date given |
| Data DOI, formal v3 release note | NOT_FOUND | - |
| Technical report NREL/TP-5000-85481 and fact sheet 85089 (https://www.nrel.gov/docs/fy23osti/85481.pdf, .../85089.pdf) | NOT_VERIFIED (DNS failure) | - |

- S3 `LastModified` = time the current object was written; it is the best public date found for v3, not an official release date.
- Earliest public SEA wind series covering our period (2017-2021): **October 2022** (v1). v1/v2 are earlier versions of the same product, so a corpus holding v1 or v2 would be near-duplicate contamination too; the date bound to use is therefore 2022-10, not 2023-11.

## 2. TSFM release dates and pretraining corpora
Checkpoint dates = Hugging Face API `createdAt` (`https://huggingface.co/api/models/<repo>`). All are later than 2022-10, so **no model can be excluded by date alone**; only corpus inspection can exclude it.

| model | HF checkpoint created | corpus published? (source) | wind / NREL items found | NREL WTK / SEA / sup3r / Vietnam |
|---|---|---|---|---|
| Chronos T5 (`amazon/chronos-t5-*`) | 2024-02-21 (paper arXiv 2403.07815, 2024-03-12) | **Yes, full**: HF `autogluon/chronos_datasets` holds the 28 training datasets plus `training_corpus_tsmixup_10m` and `training_corpus_kernel_synth_1m` ("The training corpus used for training the Chronos models") | Wind Farms (Australia, Monash); WeatherBench ERA5 5.625 deg, hourly 1979-2018, incl. 10 m u/v wind; Solar 2006 from nrel.gov solar-power-data | none (67 configs searched for nrel/wtk/sup3r/vietnam/southeast asia) |
| Chronos-Bolt | 2024-11-25 | **No** (maintainers, see section above) | unknown | cannot check |
| Chronos-2 (`amazon/chronos-2`) | 2025-10-30 (arXiv 2510.15821, 2025-10-17) | Dataset **list** (App. A, Table 6: select Chronos + GIFT-Eval pretrain datasets) + synthetic (TSI, TCM, KernelSynth); processed snapshot not released | WeatherBench, Wind Farms, Solar, Buildings 900K, KDD Cup 2018 | none in the list |
| Moirai 1.0 / 1.1 | 2024-02-11 / 2024-06-14 (arXiv 2402.02592) | **Yes**: HF `Salesforce/lotsa_data` (174 subsets) | `wind_farms_with_missing`, `wind_power` (Monash 4 s, Australia), `kdd2022` (SDWPF wind power, China); ERA5 from ClimateLearn 2.8125 deg, files `era5_1989`..`era5_2018` | none |
| Moirai 2.0 | 2025-08-06 | **Partial**: GIFT-Eval Pretrain/Train subsets + Chronos mixup + KernelSynth + "Internal Salesforce operational data" (model card) | public part as LOTSA/GIFT-Eval (HF `Salesforce/GiftEvalPretrain`, created 2024-11-07, no NREL subset) | public part none; internal part cannot check |
| TTM r2 / r2.1 | r2: 2024-10-08 | Dataset **list** on model card (Monash, LibCity, PEMS, ...) | Wind Farms Production, Wind Power, Solar, Solar Power | none |
| TimesFM 1.0 | 2024-05-03 (arXiv 2310.10688, 2023-10-14) | **Described** (paper Table 1): synthetic, Google Trends, Wiki pageviews (own extracts, not released), M4, Electricity, Traffic, Weather 10 min, Favorita, LibCity | none wind-specific besides Weather | none |
| TimesFM 2.0 | 2024-12-24 | 1.0 corpus + LOTSA subset (model card) | `wind_power` (LOTSA) | none |
| Lag-Llama | 2024-02-07 (arXiv 2310.08278, 2023-10-12) | Dataset **list** in paper (Monash etc.) | Wind Farms (339 Australian farms), Monash Weather (Clayton, Australia, 2010-2021-05) | none |
| Toto (`Datadog/Toto-Open-Base-1.0`) | 2025-04-30 (arXiv 2505.14766, 2025-05-20) | **Partial**: Datadog observability data (private) + GIFT-Eval Pretrain + non-overlapping Chronos datasets + synthetic | public part as above | public part none; private part cannot check |
| Sundial (`thuml/sundial-base-128m`) | 2025-05-13 (arXiv 2502.00816, 2025-02-02) | **Partial**: TimeBench (Table 4): Chronos, LOTSA, ECG, synthetic, ERA5 (3h..quarterly, ~643B points) + "Finance", "IoT" marked "(Ours)" (not released) | ERA5 years and grid NOT_FOUND | cannot check private part |
| TimesFM 2.5 | 2025-09-02 | NOT_FOUND (not checked further) | - | - |

Indirect ("temporal-overlap") route: SEA WTK v3 is WRF driven by ERA5. ERA5 wind fields at 2.8-5.6 deg over Vietnam are in Chronos T5 / Chronos-2 (WeatherBench, to 2018) and Moirai 1.x (LOTSA, to 2018). Our test period (2021-04..12) is outside both ranges; our training years 2017-2018 and the 2016 back-test are inside them. Sundial's ERA5 period is NOT_FOUND.

## 3. Related work (wind / NREL + TSFM + leakage)
- "Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges", arXiv 2510.13654 (v1 2025-10-15), https://arxiv.org/abs/2510.13654 — argues that verifying train-test disjointness over opaque corpora is practically impossible, and that correlated series overlapping the test period in time leak too (sec. 3.2); requires a global post-training test period (test after the latest pretraining timestamp, Requirement 2).
- WindFM, arXiv 2509.06311 (2025-09-08), https://arxiv.org/abs/2509.06311 — wind-only TSFM pretrained on the NREL WIND Toolkit (CONUS, 126,499 sites, 2007-2012); zero-shot test on 7 held-out WTK sites in 2013 plus an Inner Mongolia set, i.e. disjointness by site and year split. US WTK, not SEA.
- Za'ter & Hodge, "Empirical Assessment of Time-Series Foundation Models For Power System Forecasting Applications", arXiv 2604.22077 (2026-04-23), https://arxiv.org/abs/2604.22077 — TimesFM, Chronos-Bolt etc. on ARPA-E PERFORM (wind power from WIND Toolkit); no contamination discussion found (text search for "contaminat"/"leak" in the HTML: no hit).

## 4. Conclusion
| model | corpus published? | NREL WTK/SEA present? | release vs SEA data (v1 2022-10, v3 2023-11) | contamination status |
|---|---|---|---|---|
| Chronos T5 | yes, full data dump | no | after | **excluded by published corpus** (direct); indirect: coarse ERA5 to 2018 only |
| Chronos-2 | list (public sources) + synthetic | no | after | excluded by published list (weaker than a data dump) |
| Moirai 1.0 / 1.1 | yes, full (LOTSA) | no | after | excluded by published corpus; indirect ERA5 to 2018 |
| TTM r2 / r2.1 | list | no | after | excluded by published list |
| Lag-Llama | list | no | after | excluded by published list |
| TimesFM 1.0 / 2.0 | described; Trends/Wiki extracts not released | no | after | excluded by described corpus (weak) |
| Chronos-Bolt (used in T24 phase A) | no | unknown | after | **cannot exclude** |
| Moirai 2.0, Toto, Sundial | partial (private parts) | public parts no | after | cannot exclude |

Recommended "verified-disjoint" arm, reusing `scripts/30_tsfm.py` (package `chronos-forecasting`, 2.3.2 installed locally):
1. **Chronos T5** (e.g. `amazon/chronos-t5-base`): only TSFM here with the full training corpus downloadable. Loads via `BaseChronosPipeline` (registry holds `ChronosPipeline`); `predict_quantiles` returns a `[B, H, Q]` tensor, so the existing `q[..., 0]` line works; config `context_length` 512 (our 512 fits exactly, 96 too), `prediction_length` 64 >= 24 (no autoregressive rollout); no frequency input, so 15 min is accepted as-is. Only change needed: one `MODELS` entry. Caveat: forecasts are sample-based (default num_samples from config), so fix `torch.manual_seed` per run.
2. **Chronos-2** (`amazon/chronos-2`) as a stronger second arm: same package, `chronos_pipeline_class` = `Chronos2Pipeline`, context 8192, max prediction 1024 (card). Its `predict_quantiles` returns a **list** of tensors, so `chronos_predictor` needs a small adapter (stack the list); input shape handling NOT_VERIFIED (no model run).
- TTM r2 (package `granite-tsfm`, 512-context variants, 15 min supported per card) and Moirai 1.1 (package `uni2ts`) also qualify on corpus grounds but need a new predictor function, not reuse.
- None of the corpora listed can be checked for timestamp-level overlap with 2021 over Vietnam beyond the dataset descriptions; under the 2510.13654 criterion only a test period after every model's training cutoff would be fully leakage-free, which our 2021 test period is not.
