# Frozen site-selection rule (M28, T39)

Status: FROZEN by the commit that adds this file (2026-12-21), before any SEA-WTK gate download.
Any change after this commit needs a `/meeting` and is disclosed in the paper as a deviation.
Inputs: `docs/site_selection/candidates.csv` (22 rows, 20 active, 2 DROPPED). Evidence: `dossier.md`.
Reproduce the geography columns: `py docs/site_selection/site_metrics.py [--gwa <VNM_wind-speed_100m.tif>]`.

## 1. Scope

- 12 sites = 4 regimes x 3 sites: Mekong intertidal, central coast, highlands, offshore (M28 decision 2026-12-21).
- No inland-lowland regime. Pilot sites A and E have no regime under this rule and are out.
- Data source: NREL SEA-WTK v3 (modelled data). Hub height 100 m. Local time UTC+7.

## 2. Regime labels (geography only, no wind data)

Computed by `site_metrics.regime()` from the grid-cell centre:

| Regime | Rule |
|---|---|
| offshore | sea cell (global-land-mask), no land in the 3x3 block of 3 km cells (land fraction within +-4.5 km = 0), and nearest land of any kind (mainland or island) >= 15 km |
| mekong | coast distance <= 10 km (land or sea side) and the project province is a Mekong Delta coastal province (Tien Giang, Ben Tre, Tra Vinh, Soc Trang, Bac Lieu, Ca Mau, Kien Giang) |
| central_coast | land cell, coast distance <= 15 km, province not in the Mekong list |
| highlands | land cell, coast distance >= 30 km (or no coast within 1 degree), SRTM 90 m elevation at the cell centre >= 300 m |
| none | anything else -> candidate excluded |

- Coast distance = `scripts/21_coast_distance.coast_km` (radius 0.15 deg, step 0.002); if nothing is found, the same function with radius 1.0 deg, step 0.005.
- Elevation: OpenTopoData `srtm90m` API (values in `candidates.csv`, request in `dossier.md` section 1).
- The label is recomputed on the grid cell that the API actually returns (nearest cell). If the label changes, the candidate is out.

## 3. Relevance criterion (wind-energy relevance)

1. A candidate is relevant if:
   - (a) onshore / nearshore regimes: the cell centre is within 10 km of a wind project that is operating or under construction according to a public source listed in `candidates.csv`;
   - (b) offshore: the cell lies off a PDP8 offshore region (assigned by rule 3.5) with more than 0 MW of offshore wind to 2030 in the current plan (Decision 1509/QD-BCT of 2025-05-30, Bang 17: Bac Bo, Nam Trung Bo, Nam Bo; quotes in `dossier.md` section 2). A named developer project within 20 km is recorded but not required.
2. Pilot cells: if a pilot cell (B, C, D, F, G, H) passes rule 3.1, the pilot cell is used instead of the project coordinate (its 2016-2021 raw files already exist). Pilot C fails (15.8 km) and is DROPPED.
3. Project coordinate priority: The Wind Power "precise localization: Yes" point > Zenodo dataset 6517279 > The Wind Power imprecise point. Sources that disagree by more than 5 km are flagged `COORDINATE NOT_VERIFIED` in `candidates.csv`.
4. No mean-wind threshold. The relevance criterion replaces it (this resolves QA-M28-02). Mean wind is reported only.
5. Offshore region assignment (QA-T39-03). A sea cell belongs to the PDP8 region (Decision 262/QD-TTg, Phu luc II, Bang 1 regions) of its nearest mainland coast point P.
   - P = nearest land point of a land piece that touches the edge of a +-1.5 deg window around the cell (islands inside the window are skipped); `site_metrics.nearest_mainland()`, global-land-mask, 0.01 deg grid.
   - Region of P, in this order (`site_metrics.pdp8_region()`):
     1. lat >= 19.95 -> Bac Bo (coast Quang Ninh to Ninh Binh);
     2. lat >= 16.20 -> Bac Trung Bo (coast Thanh Hoa to Thua Thien Hue);
     3. lon < 107.58 -> Nam Bo (coast Ba Ria - Vung Tau to Kien Giang);
     4. lat >= 12.87 -> Trung Trung Bo (coast Da Nang to Phu Yen);
     5. lat < 11.83 -> Nam Trung Bo (coast Ninh Thuan, Binh Thuan);
     6. otherwise (Khanh Hoa coast) -> ambiguous: the cell fails rule 3.1(b) until the PDP8 region of Khanh Hoa is confirmed.
   - The thresholds are the approximate coastal borders Ninh Binh/Thanh Hoa (19.95 N), Thua Thien Hue/Da Nang (Hai Van, 16.20 N), Binh Thuan/Ba Ria - Vung Tau (107.58 E), Phu Yen/Khanh Hoa (12.87 N) and Khanh Hoa/Ninh Thuan (11.83 N). They and the province-to-region lists are worker knowledge, NOT_VERIFIED against the PDP8 region list (Decision 500/QD-TTg not opened); pre-2025 provinces are used, as in Decision 262.
   - If P lies within 10 km of a threshold, the cell is ambiguous and fails rule 3.1(b).
   - Result (`py docs/site_selection/site_metrics.py`, column `pdp8_region` in `candidates.csv`): O1 Bac Bo (P 20.684, 106.799; 58.5 km), O2 Nam Trung Bo (P 11.050, 108.480; 21.2 km), O3 Nam Trung Bo (P 11.302, 108.941; 98.1 km), O4 Nam Bo (P 9.360, 106.190; 46.1 km), O5 Nam Bo (P 10.380, 107.260; 29.8 km), O6 Bac Trung Bo (P 16.790, 107.330; 21.9 km). Smallest margin to a threshold: O5, 0.32 deg lon (~35 km) from 107.58 E. The labels used in round 1 do not change; O6 Bac Trung Bo has 0 MW in Bang 17 and stays DROPPED.

## 4. Gate (train years only)

Data: SEA-WTK v3 `windspeed_100m`, years 2016 and 2017 only, 15-min values averaged to hourly means in local time. Pilot cells reuse the existing raw files `data_raw_2016/` (2016) and `data_raw/` (2017). Other candidates are downloaded under a new git-ignored `data_raw*` folder in the next task.

A candidate passes the gate if all of these hold:
- G0 completeness: both years present, >= 99 % of the 17,544 hourly values valid.
- G1 regime: the label of section 2 holds on the returned cell, and relevance (section 3) still holds at the returned cell (within 10 km / inside the same region).
- G2 offshore cell: no land in the returned cell or its 8 neighbours, nearest land >= 15 km.
- G3 correlation: Pearson r of hourly 100 m wind over the common 2016-2017 hours < 0.80 with EVERY site already accepted (all regimes).
- G4 distance: haversine distance (R = 6371 km) >= 70 km to every site already accepted in the same regime.

Nothing else from 2016-2017 (mean, variance, skill) is used for selection.

## 5. Pre-committed pick order and algorithm

| Regime | Order (primaries 1-3, then reserves R1, R2) |
|---|---|
| mekong | M1 Bac Lieu, M2 Tra Vinh (Duyen Hai), M4 Khai Long; reserves M3 Tan Phu Dong, M5 Hoa Dong 2 (Soc Trang) |
| central_coast | C1 (pilot B, Ninh Thuan), C3 (pilot F, Binh Dinh), C4 B&T 1 (Quang Binh); reserves C2 Tuy Phong, C5 Thai Hoa |
| highlands | T1 (pilot G, Huong Hoa), T2 Ia Pet - Dak Doa, T3 Ea Nam; reserves T4 Dak Song, T5 Cuu An |
| offshore | O1 (pilot H, Gulf of Tonkin), O2 La Gan, O5 Ba Ria - Vung Tau; reserves O3 (pilot D shelf), O4 Mekong shelf |

DROPPED before the gate: T2P (pilot C cell, relevance), O6 Quang Tri offshore (rule 3.5 region Bac Trung Bo, no PDP8 offshore capacity to 2030).

Algorithm (deterministic):
1. Each regime has a queue = primaries in order, then reserves in order.
2. Rounds k = 1, 2, 3. In each round, visit regimes in the fixed order mekong, central_coast, highlands, offshore.
3. For the visited regime, pop candidates from its queue until one passes G0-G4 against all sites accepted so far; accept it. A candidate that fails is out for good.
4. Tie-break: none is needed, because the order is fixed. When a pair conflicts (G3 or G4), the site accepted earlier stays and the later candidate is out.
5. If a queue runs empty before its regime has 3 sites, stop that regime and report the shortfall to the User. Do not relax any threshold and do not add candidates after this commit without a `/meeting`.
6. Output for the User: the accepted 12 sites (or fewer), every rejected candidate with the failed gate item and its value, and the r matrix and distance matrix.

## 6. Disclosures (go into the paper)

- The thresholds (10 km relevance, 10/15/30 km coast, 300 m, 15 km offshore) were set by the T39 worker on 2026-12-21. Geography (coast distance, elevation, land mask) and Global Wind Atlas means of the candidates were known at that time. No SEA-WTK value for 2016-2017 of a new candidate was known. GWA means were not used in any rule.
- Pilot cells B, D, F, G, H: their SEA-WTK series (2016-2021) were analysed in the pilot, including the pilot gate on 2021 (QA-M28-01). This rule uses train years only.
- Pilot gate files in `pilot_8site/data_raw_gate/` (git-ignored, file dates 2026-11-14, read-only `ls` and header read 2026-12-21) hold 2021 SEA-WTK series (15 min, 18 attributes) of three cells: `Tram_F_BacLieu_2021` (9.2624, 105.7896; 4.6 km from M1), `Tram_F_TuyPhong_2021` (11.2093, 108.7250; 4.5 km from C2) and `Tram_H_VungTau_2021` (9.8004, 108.5878; >= 109 km from every offshore candidate). These 2021 series, and pilot results computed on them (e.g. pilot r(B, Tuy Phong) = 0.81 on 2021, in the C2 note), were seen before this rule was frozen. They are test-period data and are not used by the gate.
- Project-to-project and project-to-cell distances (e.g. C3 8.3 km, T2P 15.8 km to the nearest project, M1-M5 35 km, C1-C2 72 km, T2-T5 67 km) were known when the 10 km relevance radius and the 70 km gate distance were set.
- All sites lie in one WRF domain. They are not independent, so n = 12 is an upper bound.
- Pilot coastal threshold change (6.0 -> 5.5 m/s) and the pilot rejection of Bac Lieu / Soc Trang stay disclosed for the pilot. The redesign has no mean threshold.

## 7. NREL size / time estimate (from API docs only, no data call)

- API docs (`https://developer.nlr.gov/docs/wind/wind-toolkit/wtk-seasiawind-v3-download/`): CSV = one location and one year per request; at most 1 request per second, 10,000 per day, 20 in flight; the nearest site to a point is used; years 2007-2021; intervals 15/30/60 min.
- Requests for the gate: 15 non-pilot active candidates x 2 years = 30 CSV requests (pilot cells C1, C3, T1, O1, O3 reuse local raw files).
- Size: local pilot raw files are 5,007,043-5,194,086 bytes (5.01-5.19 MB) per site-year, 48 files (18 attributes, 15 min; `ls -l pilot_8site/data_raw/ pilot_8site/data_raw_2016/` on 2026-12-21) -> about 30 x 5.1 MB = 150 MB if all 18 attributes are requested (lets the selected sites reuse 2016-2017 later).
- Time: pilot download timestamps show about 17-25 s per sequential request (Tram_B 2017-2021: 14:51:29 -> 14:52:37 for 4 intervals) -> about 9-13 min for 30 requests, far below the rate limits.
- Later full download for 12 sites x 15 years = 180 site-years -> about 0.9 GB and 50-75 min (same assumptions; minus the site-years that already exist).
- These are estimates from file sizes and timestamps, not measured for the new cells.
