# Site-finding dossier (M28, T39) — 2026-12-21

Evidence for `candidates.csv` and the frozen rule in `rule.md`. No SEA-WTK data was downloaded and no NREL data API was called in T39.
All values are from sources opened on 2026-12-21, except the Decision 262 Bang 2 province list and the OpenStreetMap borders (2026-12-23). Quotes marked "(page reader)" were extracted by the web page reader; QA re-checks them verbatim.

## 1. Data sources and methods

| Source | What it gave | How opened |
|---|---|---|
| Zenodo 6517279, "List of wind power projects in Vietnam" (M. Ha-Duong, version 2022-05-04), https://zenodo.org/records/6517279 | project names, stage (A-D), coordinates, MW, province | record page; CSV `All VN wind power projects.csv` (247,057 B, md5 f074ebe4baf53805726c2464b308e64f) downloaded to scratch, not committed |
| The Wind Power (TWP), https://www.thewindpower.net/windfarm_en_<id>.php | status + MW, coordinates with a "precise localization" flag | 71 farm pages fetched (curl); ids in `candidates.csv` |
| Global Wind Atlas country raster, https://globalwindatlas.info/api/gis/country/VNM/wind-speed/100 -> `country_tifs_v4/VNM_wind-speed_100m.tif` | 100 m mean wind (m/s), 0.0025 deg pixels | 43,695,837 B, md5 436a5cbacec63631885c2e386e1ff8a1, Last-Modified 2025-06-12; scratch only |
| OpenTopoData SRTM 90 m, `https://api.opentopodata.org/v1/srtm90m?locations=<lat,lon|...>` | elevation of the 16 land cells | one request, status OK |
| global-land-mask + `scripts/21_coast_distance.coast_km` | land/sea, coast km, land fraction, nearest land piece | `docs/site_selection/site_metrics.py` |
| OpenStreetMap wind turbines (ODbL, (c) OpenStreetMap contributors, https://www.openstreetmap.org/copyright), Overpass API | positions of the 36 Tan Phu Dong turbines -> `m3b_osm_nodes.csv` (M3B); this file is a database extract under ODbL | tag `generator:source=wind`, lat 10.05-10.32, lon 106.70-106.95, query 2026-12-23 (M29); node pages `https://www.openstreetmap.org/node/<osm_id>` |
| Decisions 768/QD-TTg, 262/QD-TTg, 1509/QD-BCT | PDP8 capacities (section 2) | URLs in section 2 |
| OpenStreetMap administrative boundaries (ODbL), Overpass API `https://overpass-api.de/api/interpreter` | coastal border points for rule 3.5 (section 2) | four small boundary queries, opened 2026-12-23; scratch only |

Licence note: the Zenodo page states CC BY 4.0; the CSV header says "Creative Commons 4.0 attribution-sharealike international". M28 wrote CC-BY-SA. Cite both until resolved.

GWA columns: `gwa_100m_ms` = pixel at the cell centre; `gwa_100m_3km_ms` = mean of the 11 x 11 pixels (~2.75 km box). GWA is a different model from SEA-WTK; the values are context only and are not used by the rule.

## 2. PDP8 quotes used

### Decision 768/QD-TTg (2025-04-15, revised PDP8; signed by Deputy PM Bui Thanh Son)
Source: https://english.luatvietnam.vn/dien-luc/circular-768-qd-ttg-2025-the-adjustment-of-national-power-development-master-plan-2021-2030-397693-d1.html (English translation, page reader)
- Art. 1, III.1(b)(i): "By 2030, the total onshore and nearshore wind power capacity will reach 26,066 - 38,029 MW"
- Art. 1, III.1(b)(i): "The spatial arrangement of onshore and nearshore projects shall be determined in the provincial master plans."
- Art. 1, III.1(b)(i): "the total offshore wind power capacity meeting the domestic electricity demand will reach around 6,000 - 17,032 MW" ... "expected to be operational in the 2030 - 2035 period."
- The decision body gives no regional split of offshore wind (page reader). The split is in the implementation plans below.

### Decision 262/QD-TTg (2024-04-01, implementation plan of the original PDP8; signed by Deputy PM Tran Hong Ha)
Source (Vietnamese): https://caselaw.vn/van-ban-phap-luat/509217-quyet-dinh-so-262-qd-ttg-ngay-01-04-2024-cua-thu-tuong-chinh-phu-phe-duyet-ke-hoach-thuc-hien-quy-hoach-phat-trien-dien-luc-quoc-gia-thoi-ky-2021-2030-tam-nhin-den-nam-2050 (page reader)
- Muc II.2: "Tổng công suất điện gió ngoài khơi là 6.000 MW."
- Phu luc II, Bang 1 "Công suất nguồn điện gió ngoài khơi theo vùng" (added 2023-2030, MW): Bac Bo 2.500; Bac Trung Bo 0; Trung Trung Bo 500; Tay Nguyen 0; Nam Trung Bo 2.000; Nam Bo 1.000; total 6.000.
- Phu luc II, Bang 2 (onshore + nearshore, cumulative 2030, MW): Bac Lieu 1.210; Tra Vinh 1.130; Tien Giang 250; Ca Mau 1.060; Soc Trang 1.613; Ninh Thuan 1.127; Binh Thuan 907; Binh Dinh 250; Quang Binh 1.130; Quang Tri 1.800; Gia Lai 1.842; Dak Lak 1.375; Dak Nong 730.
- Phu luc II, Bang 2 "Công suất nguồn điện gió trên bờ (trên đất liền và gần bờ) theo địa phương" groups the provinces by region (read verbatim 2026-12-23, same URL; coastal provinces, pre-2025). Used for rule 3.5:
  - Bắc Bộ: Quảng Ninh, TP. Hải Phòng, Thái Bình, Nam Định, Ninh Bình
  - Bắc Trung Bộ: Thanh Hóa, Nghệ An, Hà Tĩnh, Quảng Bình
  - Trung Trung Bộ: Quảng Trị, Thừa Thiên Huế, TP. Đà Nẵng, Quảng Nam, Quảng Ngãi
  - Nam Trung Bộ: Bình Định, Phú Yên, Khánh Hòa, Ninh Thuận, Bình Thuận (and Lâm Đồng, inland)
  - Nam Bộ: TP. Hồ Chí Minh, Bà Rịa - Vũng Tàu, Tiền Giang, Bến Tre, Trà Vinh, Sóc Trăng, Bạc Liêu, Cà Mau, Kiên Giang (and inland provinces)
- Coastal ends of the region borders (OpenStreetMap, 2026-12-23; `https://www.openstreetmap.org/way/<id>`; each point is within 0.7 km of the global-land-mask coast): Ninh Binh/Thanh Hoa 19.9672, 106.0251 (way 160915260); Quang Binh/Quang Tri 17.1650, 106.9921 (way 1420979680, commune border Sen Ngu/Vinh Hoang because the two provinces merged in 2025); Quang Ngai/Binh Dinh 14.5782, 109.0817 (way 1548583056, now Quang Ngai/Gia Lai); Binh Thuan/Ba Ria - Vung Tau 10.5674, 107.5704 (way 833728154, now Lam Dong/TP.HCM). Sen Ngu was formed from Hung Thuy, Sen Thuy and Ngu Thuy (https://en.wikipedia.org/wiki/Sen_Ng%C6%B0, search extract); that Vinh Hoang was in Quang Tri before 2025 is NOT_VERIFIED.
- The page lists an amendment of Decision 262: 1682/QD-TTg (2024-12-28). It was not read (NOT_VERIFIED whether it changes Bang 1 or Bang 2).
- English version (https://english.luatvietnam.vn/cong-nghiep/decision-262-qd-ttg-2024-plan-to-implement-the-national-power-development-master-plan-for-2021-2030-309182-d1.html), Part II.6: North RE centre "In Hai Phong, Quang Ninh, Thai Binh, etc." with "Offshore wind power shall be about 2,000 MW"; South Central and Southern centre "In the area of Ninh Thuan, Binh Thuan, Ba Ria - Vung Tau, Ho Chi Minh City, etc." with "Offshore wind power shall be about 2,000-2,500 MW".

### Decision 1509/QD-BCT (2025-05-30, implementation plan of the revised PDP8; signed by Vice Minister Nguyen Hoang Long)
Source: https://caselaw.vn/van-ban-phap-luat/587210-quyet-dinh-so-1509-qd-bct-ngay-30-5-2025-cua-bo-truong-bo-cong-thuong-ve-viec-phe-duyet-ke-hoach-thuc-hien-quy-hoach-phat-trien-dien-luc-quoc-gia-thoi-ky-2021-2030-tam-nhin-den-nam-2050-dieu-chinh (page reader)
- Muc II.1: "Năm 2030, tổng công suất điện gió ngoài khơi phục vụ nhu cầu điện trong nước là 6.000 MW." / "Đến năm 2035, tổng công suất điện gió ngoài khơi phục vụ nhu cầu điện trong nước đạt 17.032 MW." / "Công suất điện gió ngoài khơi theo vùng tại Bảng 17, Phụ lục II.1."
- Bang 17 (offshore projects to 2030, MW): DGNK Bac Bo 1 1500 (1.1-1.3 x 500); Bac Bo 2 500; Bac Bo 3 500; Nam Trung Bo 1 1500 (1.1-1.3 x 500); Nam Trung Bo 2 500; Nam Bo 1 500; Nam Bo 2 500; Nam Bo 3 (*) 500, note (*): moved from Trung Trung Bo to Nam Bo. -> regional totals Bac Bo 2,500, Nam Trung Bo 2,000, Nam Bo 1,500, Trung Trung Bo 0.
- Bang 20 (export potential): "Khu vực điện gió ngoài khơi TGS Duyên Hải" 2,000 MW (proposed by Tra Vinh); "Dự án nhà máy điện gió Bạc Liêu 5" 10,000 MW (proposed by Bac Lieu).
- Bang 12 provincial subtotals of onshore/nearshore projects (MW): Bac Lieu 817; Tra Vinh 632.5; Tien Giang 200; Ca Mau 860; Soc Trang 1,143.4; Ninh Thuan 337.5; Binh Thuan 497.9; Binh Dinh 143; Quang Binh 520; Quang Tri 448; Gia Lai 1,011.3; Dak Lak 862; Dak Nong 510 (the page reader did not check the rows; the named project rows of Bang 12 were not read).
- Used for: offshore relevance rule 3.1(b); O6 DROPPED; O1/O3/O4 zone-level relevance.

## 3. Candidates (coordinates, status, geography)

Geography from `site_metrics.py` (output in the T39 report). Distances are equirectangular km (gate uses haversine).

### Mekong intertidal
- M1 Bac Lieu 1-3, 9.2367, 105.8223 (TWP 16325, precise). Operational 99.2 MW + 142 MW under construction (TWP); Zenodo Bac Lieu 1 16 MW + 2 83.2 MW stage D, Bac Lieu 3 142 MW stage C. Land cell 0.4 km from the coast, elevation 0 m. GWA 6.48 m/s. Changed from M28 (Zenodo point, 2.0 km away).
- M2 Duyen Hai cluster (Tra Vinh), 9.690, 106.577 (M28, Zenodo). Han Quoc - Tra Vinh 48 MW stage D at 0.8 km, V1-2 48 MW at 1.4 km, Hiep Thanh 77.3 MW at 3.4 km (Zenodo); TWP Hiep Thanh 143 MW operational (imprecise). Coast 0.2 km. GWA 6.58.
- M3 Tan Phu Dong 1+2 (Tien Giang), 10.392, 106.779 (Zenodo, 150 MW stage D). TWP: TPD1 100 MW operational at 10.28,106.85, TPD2 50 MW at 10.24,106.83 (both imprecise). The sources disagree by 14.6-17.8 km. DROPPED on 2026-12-23 (meeting M29), after the first gate had accepted it: the Zenodo point is contradicted. OpenStreetMap has 0 wind turbines within 10 km of the returned cell (10.3896, 106.7772); the nearest is 15.1 km away, and the two Tan Phu Dong clusters are 17.4 and 24.7 km from the Zenodo point. Replaced by M3B.
- M3B Tan Phu Dong 1+2 (Tien Giang), 10.2092, 106.8621. Added on 2026-12-23 (M29, deviation in `rule.md` section 6). Point = unweighted mean of 36 OpenStreetMap turbine nodes (`m3b_osm_nodes.csv`): TPD2 12 nodes around 10.2442, 106.8326; TPD1 24 nodes around 10.1918, 106.8769. Status and capacity (150 MW, Zenodo stage D; TWP 100 + 50 MW operational) are those of M3. Nearest turbine 0.92 km, farthest of the 36 7.9 km. Sea cell, coast 7.0 km, no land in the 3x3 block, SRTM 0 m (OpenTopoData, one request 2026-12-23), label mekong. GWA 6.44 m/s. Limits:
  - The 36 nodes carry no farm name or operator in OpenStreetMap. The split into TPD1 and TPD2 is inferred from positions and counts (12 turbines / 50 MW, 24 turbines / 100 MW).
  - The other 41 turbine nodes of the query are assigned to the Ben Tre side. 31 of them are members of the OpenStreetMap wind-farm relations Binh Dai 1 phases 1-3 (15981506, 15981504, 15981473); none of the 36 is a member of these relations (checked 2026-12-23).
  - The Global Energy Monitor and 4C Offshore positions (10.2529, 106.7905 and 10.192, 106.878 for Tan Phu Dong 1) were seen only in search summaries; the pages were not opened: NOT_VERIFIED.
  - M3B is 65.6 km from M2 (< 70 km), so the two cannot both be accepted. In the first gate M2 failed G3 against M1, before the position of M3B in the queue.
- M4 Khai Long - Ca Mau phase 1, 8.567, 104.829 (Zenodo). 100 MW, groundbreaking 2026-07-01, operation planned 2028-05 (VietnamPlus 2026-07-01: "dự kiến đưa vào vận hành tháng 5/2028"). Under construction -> relevant under 3.1(a). GWA 5.49 (lowest Mekong value).
- M5 Hoa Dong 2 (Vinh Chau, Soc Trang), 9.4092, 106.0869 (Zenodo, 72 MW stage D). Added for QA-M28-02. Coast 7.9 km. It is 35 km from M1 and 62 km from M2, so it can enter only if both fail.

### Central coast
- C1 = pilot B cell, 11.7217, 109.1090. Loi Hai 2 28.8 MW stage D at 2.0 km, Trung Nam Ninh Thuan 152 MW at 9.2 km (Zenodo); TWP Loi Hai 58.9 MW operational. Coast 9.8 km (pilot value 9.83 reproduced), SRTM 571 m: the cell sits on coastal hills.
- C2 Tuy Phong, 11.220, 108.685. TWP Phu Lac I 24 MW operational (precise, 0.1 km); TWP "Binh Thuan" 30 MW operational (precise, 11.21,108.677) = Zenodo "Binh Thanh 1 phase 1 (ex Tuy Phong)" 30 MW stage D. Coast 4.0 km.
- C3 = pilot F cell, 13.8480, 109.2736. Phuong Mai 3 20.79 MW (TWP precise 13.9176,109.245) at 8.3 km; Nhon Hoi (Binh Dinh) 30 MW (TWP imprecise 13.776,109.232) at 9.2 km. Coast 3.0 km (pilot 3.03 reproduced). Within the 10 km radius with < 2 km margin.
- C4 B&T 1 (Quang Ninh district, Quang Binh), 17.3417, 106.7054 (Zenodo, 109.2 MW stage D; B&T 2 142.8 MW at 17.2455,106.8170). TWP total 252 MW operational, but its point 17.254,106.493 is ~25 km inland: error. Changed from the M28 midpoint 17.300,106.760.
- C5 Thai Hoa (Bac Binh, Binh Thuan), 11.0684, 108.3604 (TWP precise, 90 MW operational; Zenodo "Thai Hoa (Hoa Thang 4)" 90 MW stage D). Added as a reserve. 109 km from C1, 39 km from C2.

### Highlands
- T1 = pilot G cell, 16.6404, 106.6400 (Huong Hoa, Quang Tri). Lien Lap 48 MW (TWP precise 16.6202,106.6846) at 5.3 km; Huong Linh 2 30 MW (TWP imprecise) at 3.0 km; Phong Lieu 48 MW (TWP precise) at 6.5 km. SRTM 471 m, coast 64 km. M28 T1 point (16.700,106.680) replaced by the pilot cell (rule 3.2).
- T2 Ia Pet - Dak Doa 1+2 (Gia Lai), 13.8963, 108.1109 (Zenodo, 2 x 99 MW stage D). TWP page 35475 lists "Le Pet Dak Doa" 398 MW operational but at 16.714,106.777 (Quang Tri coordinates: error). SRTM 687 m, coast 125 km. Replaces the pilot C cell.
- T2P = pilot C cell, 14.0017, 108.0117: DROPPED. The nearest Zenodo project is 15.8 km away (> 10 km).
- T3 Ea Nam (Ea H'leo, Dak Lak), 13.1452, 108.2531 (TWP precise, 399.6 MW operational, Enercon). SRTM 729 m, coast 109 km.
- T4 Dak Song cluster (Dak Nong), 12.343, 107.646. Dak N'Drung 1-3, 3 x 100 MW: "đã được triển khai nhưng chưa hoàn thành", 47/81 turbines (Bao Lao Cai, 2023-12-08); Dak Hoa 50 MW operating since 2021-11 (same article), Zenodo point 12.3104,107.6720 at 4.6 km (Zenodo province field says Ninh Thuan: error, district Dak Song is in Dak Nong). SRTM 751 m.
- T5 Cuu An (An Khe, Gia Lai), 14.0212, 108.7232 (Zenodo, 46.2 MW stage D; TWP "Cuu An-Song" 46.2 MW operational, no coordinates). SRTM 446 m, coast 54 km.

### Offshore
Region of each sea cell = rule 3.5 of `rule.md` (nearest mainland coast point; column `pdp8_region` in `candidates.csv`).
- O1 = pilot H cell, 20.3038, 107.1887 (Gulf of Tonkin). PDP8 Bac Bo region (rule 3.5: mainland point 20.684, 106.799) (262 Bang 1: 2,500 MW; 1509 Bang 17: Bac Bo 1-3). No named project within 20 km; TWP "Hai Phong - Corio" 1,000 MW planned at 20.7,106.94 (imprecise, ~50 km). Nearest land: island ~3 km2 at 34.7 km (20.614,107.149). No land in the 3x3 block.
- O2 La Gan (off Binh Thuan), 10.900, 108.600. Developer project with a "potential capacity of up to 3.5GW" (MoU 2020-07-22, CIP with Asiapetro and Novasia; baochinhphu.vn); TWP 3,500 MW planned at 10.97,108.75 (imprecise, 18 km). Nam Trung Bo region. Nearest land: mainland 21.2 km. GWA 9.92 m/s.
- O3 = pilot D cell, 10.4920, 109.3011. Nam Trung Bo region, zone-level only. Nearest land: Phu Quy island (~21 km2) at 37.2 km.
- O4 Mekong shelf, 9.000, 106.400. Nam Bo region (1509 Bang 17: 1,500 MW). TWP "Tra Vinh V4" 2,000 MW planned (imprecise 9.48,106.65); 1509 Bang 20 "TGS Duyen Hai" 2,000 MW (export, no coordinates). Nearest land: islet ~1 km2 at 35.6 km (8.740,106.590, Con Dao group).
- O5 Ba Ria - Vung Tau offshore, 10.150, 107.400. TWP "Vung Tau" 3,300 MW planned is three projects (imprecise points): FECON 500 MW at 16 km, Sembcorp-PTSC 2,300 MW at 22 km, HBRE 500 MW at 31 km. Nam Bo region. Nearest land: mainland 29.8 km.
- O6 Quang Tri offshore (Con Co), 16.950, 107.450: DROPPED. Only a developer proposal (TWP "Con Co Island" 1,000 MW planned at 17.14,107.41). 1509 Bang 17 moved the only Trung Trung Bo block to Nam Bo, so its region has 0 MW to 2030. Rule 3.5 assigns it to Trung Trung Bo (nearest mainland point 16.790, 107.330, Quang Tri coast; Decision 262 Bang 2 lists Quang Tri in Trung Trung Bo). Label corrected from Bac Trung Bo on 2026-12-23 (QA-T39-05); the status does not change.

## 4. Literature using these sites or regions

All DOIs resolved at https://doi.org (HTTP 302 to the publisher). Crossref `filter=updates:<doi>` returned 0 update/retraction notices for each (2026-12-21).

| Paper | DOI | Site link | Data |
|---|---|---|---|
| Nguyen, Do, Nguyen, Pham, "Secondary decomposition-based EVMD-DWT-Transformer for wind speed prediction", AIMS Energy 14(2):335-357, 2026 | 10.3934/energy.2026015 | C5 Thai Hoa ("evaluated using data from the Thai Hoa wind farm in Binh Thuan") | farm data; period not on the page |
| Dinh, Tran, Do, "Short-term active power forecasting for wind farms using artificial neural networks", CTU JOISD 17 (ETMD), 2025 | 10.22144/ctujoisd.2025.006 | T2 Ia Pet - Dak Doa 1 ("real data from the Ia Pết Đăk Đoa 1 wind farm") | farm data, 15-min |
| Pham, Ngo, Do, "Short-Term Wind Power Forecasting under Data Loss Conditions: A Case Study in Vietnam", JESA 58(8), 2025 | 10.18280/jesa.580808 | Ninh Thuan belt (C1 region), farm not named ("SCADA ... of the Ninh Thuan Wind Farm", 2024) | SCADA, 2024 |
| Do, Tran, Dang, "Unlocking wind energy potential in data-scarce regions ... Vietnam's Central Highlands", IJCCSM 18(1):629-645, 2026 | 10.1108/IJCCSM-09-2025-0332 | highlands regime (region level) | Crossref metadata only; full text not opened |
| Pham et al., "Integrated Reanalysis-Based Metocean Characterisation for IEC-Oriented Offshore Wind Screening in the Gulf of Tonkin", Sustainability 18(17):8793, 2026 | 10.3390/su18178793 | O1 region; point CGT 20.39 N, 107.51 E is ~35 km from O1 | ERA5 1993-2024 |

Mai/Tran 2026: identified as Huong Tran Thi Mai, Tien Thanh Nguyen, Minh Thien Bui, Truong An Dang, "A Validated Assessment of Off-Shore Wind Energy Potential in Southern Vietnam Using Bias-Corrected ERA5 Data", Sustainable Marine Structures 8(1):83-93, 2026, DOI 10.36956/sms.v8i1.2774. No retraction notice was found on 2026-12-21: none on the landing page, and Crossref lists 0 updates. The journal's search page returned 404, so a notice published elsewhere on the journal site is not excluded.

## 5. Open risks

- Gate distances (same regime): M2-M3B 66 km (fails 70 km; it was 81 km with the dropped M3 point), C1-C2 72 km, T2-T5 67 km (fails 70 km; it was 77 km with the dropped pilot C cell), M1-M5 35 km, M2-M5 62 km, C2-C5 39 km, O2-O3 89 km, T2-T3 85 km.
- Cross-regime correlation (G3 applies to all pairs): O2 is 37 km from C2 and 32 km from C5; O4 is 79 km from M2; pilot r(B, D) = 0.80 on all years (M28 qa), so C1 vs O3 is at risk.
- QA-M28-02 (Bac Lieu / Soc Trang): the redesign has no mean-wind threshold; Bac Lieu is primary M1 and Soc Trang is reserve M5. The pilot rejection text stays a pilot disclosure.
- Relevance is zone-level only for O1, O3, O4 (no project coordinates in PDP8 tables). La Gan (O2) and Vung Tau (O5) project areas are not public; the TWP points are imprecise.
- C3 is 8.3 km from the nearest project (radius 10 km). C1 is on 571 m coastal hills.
- Status dates: Zenodo is from 2022; TWP pages show no date (premium); T4 status is from 2023-12-08. Operating/under-construction status in 2026 is not confirmed for every project.
- SEA-WTK returns the nearest grid cell: labels and offshore checks must be redone on the returned cell (rule G1, G2).
- Pilot cells were analysed in the pilot (QA-M28-01). One WRF domain: sites not independent.
- GWA means were seen before freezing (context only, not used). GWA and SEA-WTK can differ strongly (O2 GWA 9.92 m/s).

## 6. Sources not opened

- Global Energy Monitor wiki pages (gem.wiki): HTTP 403; not used for any coordinate (one position seen in a search summary, see M3B).
- TGS / 4C Offshore pages, offshorewind.biz (HTTP 429; one 4C Offshore position seen in a search summary, see M3B), KPMG PDP8 PDF (encrypted, unreadable), bacgiang.gov.vn PDF of Decision 262 (timeout), thuvienphapluat.vn (HTTP 403): not used.
- Global Wind Atlas terms of use page: not opened. Licence of the raster: NOT_VERIFIED (round 1 `site_metrics.py` docstring said "CC BY 4.0" without a source; changed to NOT_VERIFIED in round 2).
- The Enercon / Trungnam Ea Nam pages: seen in search results only, not opened; not cited.
