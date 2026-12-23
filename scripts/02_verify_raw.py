"""
Kiem dinh du lieu tho truoc khi dung. Chay NGAY sau khi tai xong.

Muc dich: bat dung cai loi da lam hong dataset cu -- du lieu 15 phut
duoc noi suy tuyen tinh tu du lieu gio, khien 50% nhan o horizon ngan
tro thanh ham tat dinh cua input.

    py scripts/02_verify_raw.py
    py scripts/02_verify_raw.py --redesign [--partial]   (T45: 10 tram x 2007-2021, chi in dem / dat-hong)
    py scripts/02_verify_raw.py --selftest               (chuoi tong hop, thu muc tam)
"""

import glob
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "pilot_8site", "data_raw")

# 15 phut/buoc -> 1h = 4 buoc, 3h = 12 buoc, 6h = 24 buoc
HORIZONS = [(4, "1h"), (12, "3h"), (24, "6h")]
# Nguong --redesign (T45). Can cu: 56 site-nam 2016-2018 co san (24 o luoi), chi hang truoc 2019-01-01.
# nhom bien: (min, max, so buoc lien tiep bang nhau toi da)
LIMITS = {
    "wind speed": (0, 75, 24),              # m/s; thay 0-24.5, chuoi dai nhat 8; 75 = con chua cho bao manh
    "wind direction": (0, 360, 24),         # do; dinh nghia goc, chuoi dai nhat 4
    "air temperature": (-10, 50, 24),       # do C; thay 0.8-40.6, chuoi dai nhat 11
    "pressure": (80000, 107000, 48),        # Pa; thay 88910-104370; buoc luong tu 10 Pa nen chuoi dai hon (21)
}
MIN_INTERP_RESID = 0.01     # m/s; du lieu that >= 0.039, noi suy tu gio roi lam tron 2 so <= 0.0028
MIN_LEAK_RMSE = 0.2         # m/s; du lieu that >= 0.49, duong thang lam tron 2 so toi da ~0.10 (k = 24)
# Pa; cho cuon vong thay <= 10 (48 file), 99.9 % buoc thuong <= 60. Chi bat duoc phan lon file ghep nham:
# dong cuoi nam nay voi dong dau nam khac lech 10-710 Pa, 8/28 cap <= 80 nen van lot (QA-T45-03).
MAX_WRAP_STEP = 80
WS_COL_CANDIDATES = ["wind speed at 100m (m/s)", "windspeed_100m", "wind speed at 100m"]


def read_nrel_csv(path):
    """CSV cua NREL co dong metadata (it cot hon) truoc header thuc su.
    Dung module csv de do -- pandas nghen vi so cot khong deu."""
    import csv as _csv
    with open(path, newline="", encoding="utf-8") as f:
        head = [r for _, r in zip(range(8), _csv.reader(f))]
    hdr = next((i for i, r in enumerate(head) if r and r[0].strip() == "Year"), None)
    if hdr is None:
        raise ValueError("Khong tim thay dong header bat dau bang 'Year' trong " + path)
    df = pd.read_csv(path, skiprows=hdr)
    df.columns = [c.strip() for c in df.columns]
    parts = {c.lower(): c for c in df.columns}
    df["time"] = pd.to_datetime(dict(
        year=df[parts["year"]], month=df[parts["month"]], day=df[parts["day"]],
        hour=df[parts["hour"]], minute=df[parts["minute"]]))
    return df.set_index("time").drop(columns=[parts[k] for k in
                                              ("year", "month", "day", "hour", "minute")])


def pick_ws(df):
    for c in df.columns:
        lc = c.lower()
        if "wind speed" in lc and "100" in lc:
            return c
    for c in df.columns:
        if "wind speed" in c.lower():
            return c
    raise ValueError("Khong thay cot toc do gio trong: " + ", ".join(df.columns))


def test_interpolation(df, ws_col):
    """Diem giua co nam dung tren duong thang noi 2 diem ben canh khong?
    Neu co phase nao = 0.000000 -> du lieu bi noi suy, KHONG dung duoc."""
    v = df[ws_col].to_numpy(float)
    mins = df.index.minute.to_numpy()
    mid = (v[:-2] + v[2:]) / 2.0
    resid = np.abs(v[1:-1] - mid)
    out = {}
    for m in sorted(np.unique(mins)):
        sel = mins[1:-1] == m
        if sel.sum():
            out[int(m)] = float(resid[sel].mean())
    return out


def test_leak(df, ws_col):
    """Quy tac tam thuong y(t+k) = v(t) + k*(v(t)-v(t-1)).
    Neu RMSE = 0 o phase nao -> nhan bi ro ri hoan toan."""
    v = df[ws_col].to_numpy(float)
    mins = df.index.minute.to_numpy()
    rows = []
    for k, lab in HORIZONS:
        pred = v[1:-k] + k * (v[1:-k] - v[:-k - 1])
        true = v[1 + k:]
        err = true - pred
        phase = mins[1:-k]
        r = {"horizon": lab}
        for m in sorted(np.unique(mins)):
            sel = phase == m
            r[":%02d" % m] = float(np.sqrt(np.mean(err[sel] ** 2))) if sel.sum() else np.nan
        r["tong"] = float(np.sqrt(np.mean(err ** 2)))
        rows.append(r)
    return pd.DataFrame(rows).set_index("horizon")


def test_persistence(df, ws_col, frac=0.15):
    v = df[ws_col].to_numpy(float)
    s = int(len(v) * (1 - frac))
    rows = []
    for k, lab in HORIZONS:
        true, pred = v[s + k:], v[s:-k]
        rmse = float(np.sqrt(np.mean((true - pred) ** 2)))
        r2 = 1 - np.sum((true - pred) ** 2) / np.sum((true - true.mean()) ** 2)
        rows.append({"horizon": lab, "RMSE": rmse, "R2": float(r2)})
    return pd.DataFrame(rows).set_index("horizon")


def check_site_year(df, wrap_rows):
    """Loi cua mot site-nam da gan lai nhan gio (03.read_redesign). Chi tra ve dem va phase, khong gia tri (khoa 2019-2021)."""
    bad = int((~np.isfinite(df.to_numpy(float))).sum())
    if bad:
        return ["{} o NaN/khong phai so".format(bad)]
    fails = []
    for c in df.columns:
        lo, hi, max_run = next(v for k, v in LIMITS.items() if k in c)
        v = df[c].to_numpy(float)
        out = int(((v < lo) | (v > hi)).sum())
        if out:
            fails.append("{} dong ngoai khoang vat ly: {}".format(out, c))
        run = int(np.diff(np.flatnonzero(np.r_[True, v[1:] != v[:-1], True])).max())
        if run > max_run:
            fails.append("{} buoc lien tiep khong doi: {}".format(run, c))
    ws = pick_ws(df)
    phases = [m for m, r in test_interpolation(df, ws).items() if r < MIN_INTERP_RESID]
    if phases:
        fails.append("noi suy tuyen tinh o phut {}".format(phases))
    n = int((test_leak(df, ws).drop(columns=["tong"]).to_numpy() < MIN_LEAK_RMSE).sum())
    if n:
        fails.append("ro ri nhan o {} cap horizon/phase".format(n))
    p = df["surface air pressure (Pa)"].to_numpy(float)
    if abs(p[-wrap_rows] - p[-wrap_rows - 1]) > MAX_WRAP_STEP:      # dong tho dau tien ngay sau dong tho cuoi cung
        fails.append("ap suat khong lien tuc o cho cuon vong")
    return fails


def _load_build():
    import importlib.util
    spec = importlib.util.spec_from_file_location("b03", os.path.join(ROOT, "scripts", "03_build_dataset.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def verify_redesign(raw_dir, partial):
    """In dat/hong tung site-nam; tra ve so loi."""
    b = _load_build()
    sites, files, missing = b.redesign_files(raw_dir or b.REDESIGN_RAW)
    n = n_bad = 0
    for s in sites.index:
        for y, p in files[s].items():
            try:
                fails = check_site_year(b.read_redesign(p, sites.loc[s], y), b.WRAP_ROWS)
            except ValueError as e:
                fails = [str(e)]
            n += 1
            n_bad += bool(fails)
            print("{:<4} {}  {}".format(s, y, "HONG: " + "; ".join(fails) if fails else "DAT"), flush=True)
    if missing:
        print("THIEU {} site-nam{}: {}".format(len(missing), " (--partial)" if partial else "", " ".join(missing)))
    ok = n > 0 and not n_bad and (partial or not missing)
    print("KET LUAN: {} site-nam kiem, {} hong, {} thieu -> {}".format(
        n, n_bad, len(missing), ("DAT (MOT PHAN)" if missing else "DAT") if ok else "HONG"))
    return 0 if ok else 1


def _selftest():
    import contextlib
    import io
    import tempfile
    b = _load_build()
    site = b.redesign_files("")[0].loc["C1"]
    ws, ps, wd, ta = b.WS[100], b.PR[0], b.WD[100], b.TA[100]

    def run(edit=None, year=2019, partial=True):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
            b.synth_year(tmp, "C1", site, year, edit)
            b.synth_year(tmp, "M2", site, year, lambda d: d.__setitem__(ws, -5.0))     # tram bi loai: khong duoc doc
            code = verify_redesign(tmp, partial)
        return code, out.getvalue()

    def put(col, sl, val):
        return lambda d: d.__setitem__(col, np.r_[d[col][:sl.start], np.broadcast_to(val, sl.stop - sl.start), d[col][sl.stop:]])

    def hourly(d):
        d[ws] = d[ws].where(d.index.minute == 0).interpolate().round(2)

    def ramp(d):
        d[ws] = np.round(np.abs((np.arange(len(d)) + 100) % 9600 - 4800) * 0.0125, 2)

    def jump(d):
        d.iloc[-b.WRAP_ROWS:, d.columns.get_loc(ps)] += 777

    code, base = run()
    assert code == 0 and "C1   2019  DAT" in base and "M2" not in base, base
    assert run(year=2020)[0] == 0                                   # nam nhuan

    def edges(d):                                                   # dung bang nguong thi van dat
        for col, i, v in ((wd, 50, 0), (wd, 60, 360), (ta, 50, -10), (ta, 60, 50), (ps, slice(100, 148), 100000)):
            d.iloc[i, d.columns.get_loc(col)] = v
    assert run(edges)[0] == 0
    assert run(partial=False)[0] == 1                               # thieu site-nam
    for edit, msg in ((put(ws, slice(50, 51), 77.77), "1 dong ngoai khoang"), (put(ps, slice(50, 52), 777.7), "2 dong ngoai khoang"),
                      (put(ws, slice(50, 75), 7.77), "25 buoc lien tiep"), (put(ws, slice(50, 53), np.nan), "3 o NaN"),
                      (hourly, "noi suy tuyen tinh o phut [15, 30, 45]"), (ramp, "ro ri nhan"),
                      (put(wd, slice(50, 51), -1), "1 dong ngoai khoang vat ly: " + wd), (put(wd, slice(50, 51), 361), "1 dong ngoai khoang vat ly: " + wd),
                      (put(ta, slice(50, 51), -11), "1 dong ngoai khoang vat ly: " + ta), (put(ta, slice(50, 51), 51), "1 dong ngoai khoang vat ly: " + ta),
                      (put(ps, slice(100, 149), 100000), "49 buoc lien tiep khong doi: " + ps),
                      (jump, "cho cuon vong")):
        code, out = run(edit)
        assert code == 1 and msg in out and "77.7" not in out, (msg, out)
    assert run(lambda d: d.__setitem__(ws, d[ws] + 7.77))[1] == base    # khoa: doi gia tri 2019 -> output y nguyen
    print("selftest OK: 12 kieu hong bi bat, thieu site-nam -> ma thoat 1, output khong chua gia tri")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir")
    ap.add_argument("--redesign", action="store_true", help="10 tram, 2007-2021, luat M32")
    ap.add_argument("--partial", action="store_true", help="voi --redesign: cho phep thieu site-nam")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    if args.redesign:
        sys.exit(verify_redesign(args.raw_dir, args.partial))
    raw_dir = args.raw_dir or RAW_DIR
    if not os.path.isdir(raw_dir):
        sys.exit("Chua co thu muc pilot_8site/data_raw/. Chay scripts/01_download_seawtk.py truoc.")

    groups = {}
    for p in sorted(glob.glob(os.path.join(raw_dir, "*.csv"))):
        station = os.path.basename(p).rsplit("_", 2)[0]
        groups.setdefault(station, []).append(p)
    if not groups:
        sys.exit("pilot_8site/data_raw/ rong.")
    if not all(g.startswith("Tram_") for g in groups):      # che do nay in thong ke ca giai doan -> pha khoa 2019-2021
        sys.exit("Co file khong phai tram pilot: dung --redesign.")

    verdict_ok = True
    for station, paths in groups.items():
        df = pd.concat([read_nrel_csv(p) for p in paths]).sort_index()
        df = df[~df.index.duplicated(keep="first")]
        ws = pick_ws(df)

        step = df.index.to_series().diff().dropna()
        gaps = int((step != step.mode()[0]).sum())

        print("=" * 78)
        print("{}  |  {} -> {}".format(station, df.index[0], df.index[-1]))
        print("  {} dong, {} cot, buoc {} , gap={}, NaN={}"
              .format(len(df), len(df.columns), step.mode()[0], gaps, int(df.isna().sum().sum())))
        print("  cot toc do gio dung de kiem dinh: '{}'".format(ws))
        print("  mean={:.3f} m/s  std={:.3f}".format(df[ws].mean(), df[ws].std()))

        interp = test_interpolation(df, ws)
        print("\n  [1] Residual so voi noi suy tuyen tinh, theo phut:")
        bad = [m for m, r in interp.items() if r < 1e-9]
        for m, r in interp.items():
            flag = "  <-- NOI SUY!" if r < 1e-9 else ""
            print("        :{:02d}  {:.6f}{}".format(m, r, flag))
        if bad:
            verdict_ok = False
            print("      => HONG: cac phase {} la noi suy tuyen tinh.".format(bad))
        else:
            print("      => DAT: moi phase deu co bien thien that.")

        print("\n  [2] Ro ri nhan (RMSE cua quy tac ngoai suy tuyen tinh 2 diem):")
        leak = test_leak(df, ws)
        print(leak.to_string(float_format=lambda x: "%.5f" % x).replace("\n", "\n      "))
        if (leak.drop(columns=["tong"]).to_numpy() < 1e-9).any():
            verdict_ok = False
            print("      => HONG: co phase RMSE = 0, nhan bi ro ri hoan toan.")
        else:
            print("      => DAT: khong co phase nao du doan duoc chinh xac.")

        print("\n  [3] Baseline persistence tren 15% cuoi (muc san de vuot qua):")
        print(test_persistence(df, ws).to_string(
            float_format=lambda x: "%.4f" % x).replace("\n", "\n      "))
        print()

    print("=" * 78)
    print("KET LUAN: {}".format(
        "du lieu DUNG DUOC, sang buoc feature engineering."
        if verdict_ok else
        "du lieu VAN HONG -- dung lai, khong dung tap nay."))


if __name__ == "__main__":
    main()
