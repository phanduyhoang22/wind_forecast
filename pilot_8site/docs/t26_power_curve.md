# T26 power curve: IEA Wind Task 37 IEA-3.4MW-130 reference turbine

Used by `scripts/33_power.py` (T26 part P, descriptive only). Table: `docs/t26_power_curve.csv`.

## Source (read 2026-12-14)
- Repository: https://github.com/IEAWindTask37/IEA-3.4-130-RWT (onshore reference wind turbine, IEA Wind Task 37). Repository HEAD at reading: commit `aacff396f46b35f7104d83be095f859684013405` (2026-09-15).
- Curve file: https://raw.githubusercontent.com/IEAWindTask37/IEA-3.4-130-RWT/master/performance/performance_ccblade.dat (last changed in commit `d0e12b296d025a1c8aa99d5ba7630654837cc59e`, 2020-09-23; downloaded file md5 `db6fa0548451ea62b9a552d83aa6cab6`, 50 rows).
- Ratings: https://raw.githubusercontent.com/IEAWindTask37/IEA-3.4-130-RWT/master/yaml/IEA-3.4-130-RWT.yaml (`hub_height: 110.0`, `rated_power: 3370000.0`, `cut_in_wind_speed: 3.0`, `cut_out_wind_speed: 25.0`).
- Report (cited by the repository README): P. Bortolotti, H. Canet Tarres, K. Dykes, K. Merz, L. Sethuraman, D. Verelst, F. Zahle, "IEA Wind Task 37 on Systems Engineering in Wind Energy -- WP2.1 Reference Wind Turbines", NREL/TP-73492, International Energy Agency, 2019, https://www.nlr.gov/docs/fy19osti/73492.pdf (URL as given in the README).

## Table
- `docs/t26_power_curve.csv`: column 1 `Wind speed (m/s)` and column 4 `Rotor electrical power (W)` of `performance_ccblade.dat`, power converted to kW (divided by 1000), no other change. 50 points from 3.0 to 25.0 m/s (non-uniform steps).
- Rated power 3370 kW (yaml `rated_power`; the turbine is named "3.4 MW"). Cut-in 3.0 m/s, cut-out 25.0 m/s (yaml). Rated wind speed about 9.81 m/s: first table point at 3370 kW is 9.812675 m/s.
- Rotor diameter 129.82 m (yaml `rotor_diameter`, nominal 130 m), hub height 110 m, class III A, geared drivetrain.

## How `scripts/33_power.py` applies it
- Input: 100 m wind speed (m/s) of the observed series and of each forecast. No height correction to the 110 m hub and no air-density correction (disclosed; descriptive use only).
- Linear interpolation between table points (`np.interp`); 0 kW below cut-in (< 3.0 m/s) and above cut-out (> 25.0 m/s); 3.0 and 25.0 m/s themselves are inside the curve.
- Capped at rated power 3370 kW: the CCBlade table carries solver noise above rated (up to 3370.105 kW at 25 m/s, +0.003 %); the cap removes it (disclosed).
- No cut-out hysteresis, no availability or wake losses: a single-turbine power curve, not a plant model.
- Metrics: power RMSE / MAE as % of rated power (3370 kW) per (site, horizon, model, seed), skill vs persistence in power on the same origins.

## Disclosures for the paper
- Reference turbine curve, not a turbine installed at the sites; site data are modelled (NREL SEA Wind Toolkit v3), not measurements.
- 100 m speeds used for a 110 m hub, no shear or density correction.
- Power numbers are descriptive (T26), outside every Holm family and outside the F1-F3 claims of `docs/preregistration_m24.md`.
