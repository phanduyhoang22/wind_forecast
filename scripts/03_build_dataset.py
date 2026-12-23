"""
Dung tap dac trung tren luoi 15 phut THAT (khong noi suy).

Doc pilot_8site/data_raw/*.csv  ->  ghi pilot_8site/data_v2/<Tram>_15min.csv

Nguyen tac chong ro ri: moi dac trung tai thoi diem t chi dung thong tin
tai t hoac truoc t. Rolling khong can giua (khong center). Nhan y(t+h)
KHONG nam trong file -- do code huan luyen tu sinh bang sliding window.

    py scripts/03_build_dataset.py
    py scripts/03_build_dataset.py --redesign       (T45: 10 tram, 2007-2021 -> data_redesign/<id>_15min.npz)
    py scripts/03_build_dataset.py --selftest       (chuoi tong hop, thu muc tam)
"""

import glob
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "pilot_8site", "data_raw")
OUT_DIR = os.path.join(ROOT, "pilot_8site", "data_v2")

R_SPECIFIC = 287.05      # J/(kg.K) cho khong khi kho
STEPS_PER_HOUR = 4       # luoi 15 phut

WS = {h: "wind speed at {}m (m/s)".format(h) for h in (10, 40, 80, 100, 120, 160, 200)}
WD = {h: "wind direction at {}m (deg)".format(h) for h in (10, 80, 100, 120)}
TA = {h: "air temperature at {}m (C)".format(h) for h in (10, 80, 100, 120)}
PR = {0: "surface air pressure (Pa)", 100: "air pressure at 100m (Pa)",
      200: "air pressure at 200m (Pa)"}

# --- Thiet ke lai (T45, luat M32): chi dung khi co --redesign ---
GATE = os.path.join(ROOT, "docs", "site_selection", "gate_result.csv")
REDESIGN_RAW = os.path.join(ROOT, "data_raw_sites")
REDESIGN_OUT = os.path.join(ROOT, "data_redesign")
YEARS = range(2007, 2022)
LOCK_START = pd.Timestamp("2019-01-01")     # khoa M32: tu day chi dem / moc gio / dat-hong, khong thong ke gia tri
WRAP_ROWS = 28                              # 7 h x 4: dau file that ra la 1/1 nam sau (API cuon vong UTC -> UTC+7)
LAG_ROWS = 24 * STEPS_PER_HOUR              # ws_lag_24h


def read_nrel_csv(path):
    import csv as _csv
    with open(path, newline="", encoding="utf-8") as f:
        head = [r for _, r in zip(range(8), _csv.reader(f))]
    hdr = next((i for i, r in enumerate(head) if r and r[0].strip() == "Year"), None)
    if hdr is None:
        raise ValueError("Khong thay header 'Year' trong " + path)
    meta = dict(zip(head[0][0::2], head[0][1::2])) if hdr == 1 else {}
    df = pd.read_csv(path, skiprows=hdr)
    df.columns = [c.strip() for c in df.columns]
    df["time"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour", "Minute"]])
    return df.set_index("time").drop(columns=["Year", "Month", "Day", "Hour", "Minute"]), meta


def angdiff(a, b):
    """Hieu goc, boc ve [-180, 180]."""
    return (a - b + 180.0) % 360.0 - 180.0


def build(df):
    out = pd.DataFrame(index=df.index)

    # --- bien muc tieu: toc do gio tai do cao hub 100 m ---
    out["wind_speed"] = df[WS[100]]

    # --- trang thai khi quyen tai t ---
    out["temperature"] = df[TA[100]]
    out["pressure"] = df[PR[100]]
    tempK = df[TA[100]] + 273.15
    out["air_density"] = df[PR[100]] / (R_SPECIFIC * tempK)

    # --- huong gio dang chu ky + phan ra u/v ---
    rad = np.deg2rad(df[WD[100]])
    out["wind_sin"] = np.sin(rad)
    out["wind_cos"] = np.cos(rad)
    out["u_wind"] = -df[WS[100]] * np.sin(rad)
    out["v_wind"] = -df[WS[100]] * np.cos(rad)

    # --- trac dien dung: nhung dac trung CHI co nho du lieu nhieu do cao ---
    # so mu shear (dinh luat luy thua): alpha = ln(v2/v1) / ln(z2/z1)
    # Kep ve [-0.5, 1.5]: khi gio rat nhe ty so v2/v1 bung ra gia tri vo nghia
    # vat ly, va duoi cuc tri do se lam hong MinMaxScaler o buoc huan luyen.
    out["shear_alpha"] = (np.log(df[WS[120]] / df[WS[80]].clip(lower=0.1))
                          / np.log(120.0 / 80.0)).clip(-0.5, 1.5)
    # shear dai rong hon, bat ca lop bien phia duoi
    out["shear_alpha_wide"] = (np.log(df[WS[200]] / df[WS[10]].clip(lower=0.1))
                               / np.log(200.0 / 10.0)).clip(-0.5, 1.5)
    # veer: doi huong gio theo do cao (deg)
    out["veer_120_80"] = angdiff(df[WD[120]], df[WD[80]])
    # proxy do on dinh khi quyen: gradient nhiet thang dung
    out["dT_10_100"] = df[TA[10]] - df[TA[100]]
    # gradient ap suat thang dung
    out["dP_0_200"] = df[PR[0]] - df[PR[200]]
    # gio tai vai muc de mo ta trac dien
    out["ws_10m"] = df[WS[10]]
    out["ws_80m"] = df[WS[80]]
    out["ws_120m"] = df[WS[120]]
    out["ws_200m"] = df[WS[200]]

    # --- chu ky thoi gian ---
    hr = out.index.hour + out.index.minute / 60.0
    out["hr_sin"] = np.sin(2 * np.pi * hr / 24.0)
    out["hr_cos"] = np.cos(2 * np.pi * hr / 24.0)
    mo = out.index.month
    out["month_sin"] = np.sin(2 * np.pi * mo / 12.0)
    out["month_cos"] = np.cos(2 * np.pi * mo / 12.0)

    # --- dong hoc tu hoi quy (chi nhin ve qua khu) ---
    ws = out["wind_speed"]
    out["ws_lag_15min"] = ws.shift(1)
    out["ws_lag_1h"] = ws.shift(STEPS_PER_HOUR)
    out["ws_lag_3h"] = ws.shift(3 * STEPS_PER_HOUR)
    out["ws_lag_6h"] = ws.shift(6 * STEPS_PER_HOUR)
    out["ws_lag_24h"] = ws.shift(24 * STEPS_PER_HOUR)
    out["ws_rolling_mean_1h"] = ws.rolling(STEPS_PER_HOUR).mean()
    out["ws_rolling_std_1h"] = ws.rolling(STEPS_PER_HOUR).std()
    out["ws_rolling_mean_6h"] = ws.rolling(6 * STEPS_PER_HOUR).mean()
    out["ws_delta"] = ws.diff()
    out["ws_delta_1h"] = ws.diff(STEPS_PER_HOUR)

    return out


def redesign_files(raw_dir):
    """10 tram duoc nhan + {tram: {nam: file}} + site-nam thieu. Khong glob: thu muc con chua ung vien bi loai."""
    gate = pd.read_csv(GATE).set_index("id")
    sites = gate[gate.decision == "accepted"]
    assert len(sites) == 10, len(sites)
    path = {s: {y: os.path.join(raw_dir, "{}_{}_15min.csv".format(s, y)) for y in YEARS} for s in sites.index}
    files = {s: {y: p for y, p in d.items() if os.path.exists(p)} for s, d in path.items()}
    return sites, files, ["{}_{}".format(s, y) for s in path for y in YEARS if y not in files[s]]


def read_redesign(path, site, year):
    """Mot site-nam voi nhan gio dung: 07:00 1/1 nam Y -> 06:45 1/1 nam Y+1. Sai luoi / cot / o luoi -> ValueError.
    Thong bao loi khong bao gio chua gia tri (khoa 2019-2021)."""
    try:
        df, meta = read_nrel_csv(path)
        cell = float(meta["Latitude"]), float(meta["Longitude"])
        zone = meta["Data Timezone"]
    except Exception as e:                      # loi cua pandas co the trich gia tri -> chi giu ten loi
        raise ValueError("khong doc duoc file ({})".format(type(e).__name__)) from None
    if zone != "7" or not np.allclose(cell, (site.lat, site.lon), rtol=0, atol=1e-5):
        raise ValueError("mui gio hoac o luoi khac gate_result.csv")
    cols = [*WS.values(), *WD.values(), *TA.values(), *PR.values()]
    if sorted(df.columns) != sorted(cols):
        raise ValueError("khong dung 18 bien: {} cot, thieu {}".format(
            df.shape[1], [c for c in cols if c not in df.columns]))
    grid = pd.date_range("{}-01-01".format(year), "{}-12-31 23:45".format(year), freq="15min")
    if not df.index.equals(grid):
        raise ValueError("luoi thoi gian sai: {} dong (can {}), {} trung, {} thieu, {} ngoai luoi".format(
            len(df), len(grid), int(df.index.duplicated().sum()), len(grid.difference(df.index)),
            int((~df.index.isin(grid)).sum())))
    df = pd.concat([df.iloc[WRAP_ROWS:], df.iloc[:WRAP_ROWS]])[cols]
    df.index = grid + pd.Timedelta(minutes=15 * WRAP_ROWS)
    return df.apply(pd.to_numeric, errors="coerce")     # chu la -> NaN, de buoc sau dem


def build_redesign(files, site):
    """Dac trung cua mot tram tu {nam: file}. Bat ky dong NaN / lech luoi nao -> ValueError, khong bo dong am tham."""
    frames = []
    for y, p in files.items():
        d = read_redesign(p, site, y)
        bad = int((~np.isfinite(d.to_numpy(float))).sum())
        if bad:
            raise ValueError("{}: {} o NaN/khong phai so".format(y, bad))
        frames.append(d)
    raw = pd.concat(frames)
    raw = raw[raw.index < "2022-01-01"]                  # 7 h cuoi cua nam UTC 2021, ngoai giai doan
    if not raw.index.equals(pd.date_range(raw.index[0], raw.index[-1], freq="15min")):
        raise ValueError("cac nam khong lien tuc: {}".format(list(files)))
    with np.errstate(divide="ignore"):                   # gio = 0 -> log = -inf, build() da kep; canh bao se lo gia tri nam khoa
        feat = build(raw).iloc[LAG_ROWS:]
    bad = int((~np.isfinite(feat.to_numpy(float))).sum())
    if bad:
        raise ValueError("{} o NaN trong dac trung".format(bad))
    return feat


def main_redesign(raw_dir, out_dir, partial):
    if partial and os.path.abspath(out_dir) == REDESIGN_OUT:
        sys.exit("--partial can --out-dir rieng: ban thieu nam khong duoc nam lan trong data_redesign/")
    sites, files, missing = redesign_files(raw_dir)
    if missing and not partial or not any(files.values()):
        sys.exit("THIEU {} site-nam: {}".format(len(missing), " ".join(missing)))
    os.makedirs(out_dir, exist_ok=True)
    summary = []
    for s in [s for s in sites.index if files[s]]:
        try:
            feat = build_redesign(files[s], sites.loc[s])
        except ValueError as e:
            sys.exit("{}: DUNG, {}".format(s, e))
        dest = os.path.join(out_dir, s + "_15min.npz")
        tmp = os.path.join(out_dir, s + "_15min.tmp.npz")          # ghi xong moi doi ten: khong de lai file cut
        np.savez_compressed(tmp, X=feat.to_numpy(np.float32), time=feat.index.as_unit("ns").asi8,
                            cols=np.array(list(feat.columns), dtype="U32"))
        os.replace(tmp, dest)
        ws = feat["wind_speed"][feat.index < LOCK_START]
        summary.append({"Station": s, "Lat": sites.lat[s], "Lon": sites.lon[s],
                        "From": str(feat.index[0]), "To": str(feat.index[-1]),
                        "Samples": len(feat), "Features": feat.shape[1] - 1,
                        "Samples_to2018": len(ws), "Mean_ws_to2018": ws.mean(), "Std_ws_to2018": ws.std()})
        print("{:<4} {} nam, {} mau, {} -> {}".format(s, len(files[s]), len(feat), feat.index[0], feat.index[-1]))
    t = pd.DataFrame(summary)
    print("\nThong ke gio chi tren cac hang truoc {}:".format(LOCK_START))
    print(t.to_string(index=False, float_format=lambda x: "%.4f" % x))
    t.to_csv(os.path.join(out_dir, "_summary_redesign.csv"), index=False)
    print("\nGhi vao: {}{}".format(out_dir, "  (BAN MOT PHAN, thieu {} site-nam)".format(len(missing)) if missing else ""))


def synth_year(raw_dir, name, site, year, edit=None):
    """File tho tong hop dung kieu API: 1 dong metadata, nhan 1/1 00:00 -> 31/12 23:45, 28 dong dau la 1/1 nam sau.
    edit(df) sua chuoi THAT (chi so = gio dung) truoc khi cuon."""
    lab = pd.date_range("{}-01-01".format(year), "{}-12-31 23:45".format(year), freq="15min")
    rng, n = np.random.default_rng(year), len(lab)
    wave = np.sin(2 * np.pi * np.arange(n) / 96)
    df = pd.DataFrame(index=lab + pd.Timedelta("7h"))
    for cols, mid, amp, sd in ((WS, 8, 3, 0.3), (WD, 180, 60, 5), (TA, 25, 4, 0.2), (PR, 100000, 300, 5)):
        for c in cols.values():
            df[c] = np.round(mid + amp * wave + rng.normal(0, sd, n), 2)
    if edit:
        edit(df)
    raw = pd.concat([df.iloc[-WRAP_ROWS:], df.iloc[:-WRAP_ROWS]])
    for k, v in enumerate((lab.year, lab.month, lab.day, lab.hour, lab.minute)):
        raw.insert(k, ("Year", "Month", "Day", "Hour", "Minute")[k], np.asarray(v))
    path = os.path.join(raw_dir, "{}_{}_15min.csv".format(name, year))
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write("SiteID,1,Site Timezone,7,Data Timezone,7,Longitude,{},Latitude,{}\n".format(site.lon, site.lat))
        raw.to_csv(f, index=False)
    return df


def _selftest():
    import contextlib
    import io
    import tempfile

    def run(raw_dir, out_dir):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main_redesign(raw_dir, out_dir, True)
        with open(os.path.join(out_dir, "_summary_redesign.csv")) as f:
            return out.getvalue() + f.read()

    def fails(fn, *a):
        try:
            fn(*a)
        except (ValueError, SystemExit) as e:
            return str(e)
        raise AssertionError("phai bao loi")

    with tempfile.TemporaryDirectory() as tmp:
        sites, files, missing = redesign_files(tmp)
        assert len(missing) == 150 and "M2" not in files and "M3B" in files
        c1 = sites.loc["C1"]
        # 15 nam: dung so hang, dau, cuoi; tung gia tri nam dung gio that ke ca 28 dong bi cuon
        true = pd.concat([synth_year(tmp, "C1", c1, y) for y in YEARS])
        feat = build_redesign(redesign_files(tmp)[1]["C1"], c1)
        assert len(feat) == 525860 and not feat.isna().any().any()
        assert (str(feat.index[0]), str(feat.index[-1])) == ("2007-01-02 07:00:00", "2021-12-31 23:45:00")
        assert np.array_equal(feat["wind_speed"], true[WS[100]].reindex(feat.index))
        assert np.array_equal(feat["ws_lag_24h"], true[WS[100]].reindex(feat.index - pd.Timedelta("24h")))
        assert "THIEU 135" in fails(main_redesign, tmp, os.path.join(tmp, "o"), False)
        assert "--out-dir" in fails(main_redesign, tmp, REDESIGN_OUT, True)

        # khoa: doi moi gia tri tu 2019 -> khong doi thong ke nao; doi 2018 -> co doi (phep thu khong rong)
        raw, out = os.path.join(tmp, "raw"), os.path.join(tmp, "out")
        os.mkdir(raw)

        def change(since, until):
            def edit(d):
                d.loc[(d.index >= since) & (d.index < until), list(WS.values())] += 7.77
            for y in (2018, 2019):
                synth_year(raw, "C1", c1, y, edit)
        synth_year(raw, "M2", c1, 2018)                              # ung vien bi loai: khong duoc doc
        change("2030", "2030")
        base = run(raw, out)
        assert os.listdir(out).count("C1_15min.npz") == 1 and not any(f.startswith("M2") for f in os.listdir(out))
        with np.load(os.path.join(out, "C1_15min.npz"), allow_pickle=False) as z:
            assert z["X"].dtype == np.float32 and list(z["cols"]) == list(feat.columns)
            assert str(pd.to_datetime(z["time"])[0]) == "2018-01-02 07:00:00"
        change("2019-01-01", "2030")                                 # moc viet thang: sai LOCK_START phai bi bat
        assert run(raw, out) == base
        change("2018", "2019-01-01")
        assert run(raw, out) != base

        # luoi thoi gian / cot / NaN hong -> dung, thong bao khong lo gia tri
        p = os.path.join(raw, "C1_2019_15min.csv")
        change("2030", "2030")
        with open(p, encoding="utf-8") as f:
            good = f.read().splitlines()
        row = good[100].split(",")
        for bad, msg in ((good[:100] + good[99:], "1 trung"), (good[:100] + good[101:], "1 thieu"),
                         (good[:100] + [",".join(row[:4] + ["7"] + row[5:])] + good[101:], "1 ngoai luoi"),
                         (good[:100] + [good[101], good[100]] + good[102:], "luoi thoi gian sai"),
                         ([good[0], good[1].replace("at 40m", "at 41m")] + good[2:], "18 bien"),
                         ([good[0].replace("Timezone,7", "Timezone,0")] + good[1:], "mui gio"),
                         ([good[0].replace(str(c1.lat), str(c1.lat + 0.02))] + good[1:], "o luoi"),     # < 1 o luoi 3 km
                         ([good[0].replace(str(c1.lon), str(c1.lon + 0.02))] + good[1:], "o luoi"),
                         (good[:100] + [",".join(row[:5] + ["x43.21"] + row[6:])] + good[101:], "1 o NaN"),
                         (good[:100] + ["x43.21," + good[100]] + good[101:], "khong doc duoc"),
                         (good[:100] + [",".join(["x43.21"] + row[1:])] + good[101:], "khong doc duoc")):
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(bad) + "\n")
            got = fails(run, raw, out)
            assert msg in got and "43.21" not in got, (msg, got)
        os.remove(p)
        synth_year(raw, "C1", c1, 2020)                              # thieu nam giua
        assert "khong lien tuc" in fails(run, raw, out)
    print("selftest OK: 525860 hang, 28 dong cuon, khoa 2019-2021, 12 kieu file hong")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir")
    ap.add_argument("--out-dir")
    ap.add_argument("--redesign", action="store_true", help="10 tram, 2007-2021, luat M32")
    ap.add_argument("--partial", action="store_true", help="voi --redesign: cho phep thieu site-nam")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    if args.redesign:
        return main_redesign(args.raw_dir or REDESIGN_RAW, args.out_dir or REDESIGN_OUT, args.partial)
    args.raw_dir, args.out_dir = args.raw_dir or RAW_DIR, args.out_dir or OUT_DIR
    if not os.path.isdir(args.raw_dir):
        sys.exit("Chua co pilot_8site/data_raw/. Chay scripts/01_download_seawtk.py truoc.")
    os.makedirs(args.out_dir, exist_ok=True)

    groups = {}
    for p in sorted(glob.glob(os.path.join(args.raw_dir, "*.csv"))):
        groups.setdefault(os.path.basename(p).rsplit("_", 2)[0], []).append(p)
    if not groups:
        sys.exit("pilot_8site/data_raw/ rong.")
    if not all(g.startswith("Tram_") for g in groups):      # che do nay in thong ke ca giai doan -> pha khoa 2019-2021
        sys.exit("Co file khong phai tram pilot: dung --redesign.")

    summary = []
    for station, paths in sorted(groups.items()):
        frames, meta = [], {}
        for p in paths:
            d, m = read_nrel_csv(p)
            frames.append(d)
            meta = meta or m
        raw = pd.concat(frames).sort_index()
        raw = raw[~raw.index.duplicated(keep="first")]

        feat = build(raw)
        n_before = len(feat)
        feat = feat.dropna()                       # cat phan dau thieu lag/rolling

        step = feat.index.to_series().diff().dropna()
        gaps = int((step != pd.Timedelta("15min")).sum())

        dest = os.path.join(args.out_dir, station + "_15min.csv")
        feat.to_csv(dest, index_label="time", float_format="%.6f")

        summary.append({
            "Station": station,
            "Lat": float(meta.get("Latitude", "nan")),
            "Lon": float(meta.get("Longitude", "nan")),
            "From": str(feat.index[0]), "To": str(feat.index[-1]),
            "Samples": len(feat), "Features": feat.shape[1] - 1,
            "Mean_ws": feat["wind_speed"].mean(), "Std_ws": feat["wind_speed"].std(),
            "Gaps": gaps,
        })
        print("{:<22} {:>7} mau ({} bi cat do lag), {} dac trung + target, gap={}"
              .format(station, len(feat), n_before - len(feat), feat.shape[1] - 1, gaps))

    s = pd.DataFrame(summary)
    print("\n--- Thay the cho Table 1 cua ban thao ---")
    print(s.to_string(index=False, float_format=lambda x: "%.4f" % x))
    s.to_csv(os.path.join(args.out_dir, "_summary_table1.csv"), index=False)
    print("\nGhi vao: {}".format(args.out_dir))


if __name__ == "__main__":
    main()
