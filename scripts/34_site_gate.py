"""
T42 (M28): ap luat dong bang docs/site_selection/rule.md muc 4-5 (cong G0-G4 + chon theo vong) cho 20 ung vien.

Chi dung nam 2016-2017. Dinh nghia tinh toan d1-d5: tasks/STATUS.md muc T42.
Khong in / khong ghi gio trung binh: khong phai dau vao chon tram.

    py scripts/34_site_gate.py --selftest
    py scripts/34_site_gate.py --download [--only M1:2016]   (NREL, can NREL_API_KEY / NREL_EMAIL; tai tiep duoc)
    py scripts/34_site_gate.py --elev                        (OpenTopoData, 1 request -> gate_elev.csv)
    py scripts/34_site_gate.py                               (chay cong -> docs/site_selection/gate_{result,r,dist}.csv)
"""

import argparse
import csv
import importlib.util
import json
import math
import os
import sys
import tempfile
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs", "site_selection")
ELEV = os.path.join(DOCS, "gate_elev.csv")
YEARS = {2016: 35136, 2017: 35040}              # nam -> so dong 15 phut
REGIMES = ["mekong", "central_coast", "highlands", "offshore"]     # thu tu xet trong moi vong
PILOT = {"C1": "B", "C3": "F", "T1": "G", "O1": "H", "O3": "D"}    # o pilot da co file tho
PROJECT_KM = {"C1": 2.0, "C3": 8.3, "T1": 3.0, "M2": 0.8, "M3B": 1.0}   # d2: diem csv -> du an gan nhat (dossier.md muc 3); con lai 0
WS = "wind speed at 100m (m/s)"
STEPS = pd.date_range("2016-01-01", "2017-12-31 23:45", freq="15min")


def _load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dl = _load("dl01", "scripts", "01_download_seawtk.py")
vr = _load("vr02", "scripts", "02_verify_raw.py")
sm = _load("site_metrics", "docs", "site_selection", "site_metrics.py")


def candidates():
    c = pd.read_csv(os.path.join(DOCS, "candidates.csv")).set_index("id")
    c = c[c.pick != "DROPPED"]
    assert len(c) == 20, len(c)
    return c


def raw_path(root, cid, year):
    if cid in PILOT:
        folder = "data_raw_2016" if year == 2016 else "data_raw"
        return os.path.join(root, "pilot_8site", folder, f"{dl.SITES[PILOT[cid]]['name']}_{year}_15min.csv")
    return os.path.join(root, "data_raw_sites", f"{cid}_{year}_15min.csv")


def complete(path, year):
    if not os.path.exists(path):
        return False
    hdr, _, n = dl.sniff(path)
    return hdr is not None and n == YEARS[year]


def download(root, only, key, email, pause=2.0):
    jobs = [(i, y) for i in candidates().index if i not in PILOT for y in YEARS]
    if only:
        jobs = [j for j in jobs if f"{j[0]}:{j[1]}" == only]
        if not jobs:
            sys.exit(f"--only {only}: khong phai ung vien can tai (vd M1:2016)")
    if not key or not email:
        sys.exit("Thieu bien moi truong NREL_API_KEY / NREL_EMAIL")
    c = candidates()
    os.makedirs(os.path.join(root, "data_raw_sites"), exist_ok=True)
    for k, (cid, year) in enumerate(jobs, 1):
        dest, tag = raw_path(root, cid, year), f"[{k}/{len(jobs)}] {cid} {year}"
        if complete(dest, year):
            print(tag, "da du, bo qua")
            continue
        t0 = time.time()
        try:
            n = dl.download_one(dl.build_url(c.lat[cid], c.lon[cid], year, 15, key, email, "", ""), dest)
        except Exception as e:
            msg = str(e)
            for s in (key, email, urllib.parse.quote_plus(email)):   # may chu co the nhac lai key/email
                msg = msg.replace(s, "***")
            sys.exit(f"{tag} LOI: {msg}")       # dung ngay de khong phi ngan sach request; chay lai de tai tiep
        if not complete(dest, year):
            os.remove(dest)
            sys.exit(f"{tag} LOI: {n} byte nhung khong du {YEARS[year]} dong, da xoa file")
        print(f"{tag} OK {n} byte, {time.time() - t0:.1f} s", flush=True)
        time.sleep(pause)


def hourly(ws):
    """Chuoi 15 phut -> 17544 trung binh gio; gio thieu / khong huu han / am o bat ky moc nao -> NaN (d1)."""
    if not ws.index.isin(STEPS).all() or ws.index.has_duplicates:
        raise ValueError("co dong ngoai 2016-2017, lech moc 15 phut hoac trung thoi gian")
    v = pd.to_numeric(ws, errors="coerce").reindex(STEPS).to_numpy(float).reshape(-1, 4)
    ok = (np.isfinite(v) & (v >= 0)).all(axis=1)
    return np.where(ok, np.where(ok[:, None], v, 0).mean(axis=1), np.nan)


def cell(path):
    """Toa do o luoi API tra ve (dong 1 cua CSV)."""
    with open(path, newline="", encoding="utf-8") as f:
        h = next(csv.reader(f))
    h = dict(zip(h[::2], h[1::2]))
    if h["Data Timezone"] != "7":
        raise ValueError(f"{path}: Data Timezone {h['Data Timezone']}, can 7")
    return float(h["Latitude"]), float(h["Longitude"])


def cells(root, ids):
    out = {}
    for i in ids:
        a, b = (cell(raw_path(root, i, y)) for y in YEARS)
        if a != b:
            raise ValueError(f"{i}: o luoi 2016 {a} khac 2017 {b}")
        out[i] = a
    return out


def load_hourly(root, cid):
    return hourly(pd.concat([vr.read_nrel_csv(raw_path(root, cid, y))[WS] for y in YEARS]))


def km(a, b):
    """Haversine, R = 6371 km."""
    (p1, l1), (p2, l2) = np.radians(a), np.radians(b)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def fetch_elev(root):
    if os.path.exists(ELEV):
        sys.exit(f"{ELEV} da co: chi truy van mot lan (d3)")
    c = candidates()
    pts = cells(root, c.index[c.regime == "highlands"])
    url = "https://api.opentopodata.org/v1/srtm90m?locations=" + "|".join(f"{a},{o}" for a, o in pts.values())
    req = urllib.request.Request(url, headers={"User-Agent": "python-urllib/3"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)["results"]
    if len(res) != len(pts) or any(x["elevation"] is None for x in res):
        sys.exit(f"OpenTopoData tra thieu do cao: {res}")
    d = pd.DataFrame([(i, *p, x["elevation"]) for (i, p), x in zip(pts.items(), res)], columns=["id", "lat", "lon", "elev_m"])
    d.to_csv(ELEV, index=False)
    print(d.to_string(index=False))


def load_elev(pts, path=ELEV):
    """Do cao da luu; phai dung dung o luoi tra ve cua cac ung vien highlands trong pts."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"thieu {path}: chay --elev truoc")
    e = pd.read_csv(path).set_index("id")
    for i, (lat, lon) in pts.items():
        if i not in e.index or not np.allclose([e.lat[i], e.lon[i]], [lat, lon], rtol=0, atol=1e-6):
            raise ValueError(f"{path}: {i} khong khop o luoi {lat},{lon}")
    return e.elev_m.to_dict()


def describe(cid, s, lat, lon, elev, valid_frac):
    """Dai luong G0-G2 tai o luoi tra ve (s = dong candidates.csv)."""
    on_land, ck = sm.coast(lat, lon)
    lf = sm.land_frac(lat, lon, 4.5)
    d = dict(lat=lat, lon=lon, valid_frac=valid_frac, on_land=on_land, coast_km=ck, land_frac_3x3=lf, elev_m=elev,
             label=sm.regime(on_land, ck, elev, s.province, lf), shift_km=km((s.lat, s.lon), (lat, lon)))
    if s.regime == "offshore":
        d["region"] = sm.pdp8_region(*sm.nearest_mainland(lat, lon)[1:])
    else:
        d["relevance_km"] = PROJECT_KM.get(cid, 0.0) + d["shift_km"]
    return d


def static_fails(d, regime, region):
    """G0-G2 -> danh sach (muc, tram xung dot, gia tri). Can tren d2 vuot 10 km KHONG phai loai: xem needs_check."""
    f = []
    if not d["valid_frac"] >= 0.99:             # >= 99 % cua 2 nam -> ca hai nam deu co du lieu
        f.append(("G0", "", d["valid_frac"]))
    if d["label"] != regime:
        f.append(("G1", "", d["label"]))
    if regime == "offshore":
        if d["region"] != region:
            f.append(("G1", "", d["region"]))
        if d["land_frac_3x3"] != 0:
            f.append(("G2", "", d["land_frac_3x3"]))
        if d["coast_km"] is not None and d["coast_km"] < 15:   # None = khong co bo trong ~111 km
            f.append(("G2", "", d["coast_km"]))
    return f


def needs_check(desc, fails):
    """d2: can tren > 10 km -> nguoi kiem tra khoang cach truc tiep (bo qua ung vien da rot muc khac)."""
    return {i: d["relevance_km"] for i, d in desc.items() if not fails[i] and d.get("relevance_km", 0) > 10}


def make_queues(c):
    return {g: list(c[c.regime == g].sort_values("pick").index) for g in REGIMES}   # "1" < "2" < "3" < "R1" < "R2"


def select(queues, fails, r, dist):
    """Rule muc 5. fails[id] = loi G0-G2; r[a][b], dist[a][b]. Tra ve ({id: (quyet dinh, vong, loi)}, {che do: so tram thieu})."""
    regime = {i: g for g, q in queues.items() for i in q}
    left = {g: list(q) for g, q in queues.items()}
    res, accepted = {}, []
    for k in (1, 2, 3):
        for g in queues:
            while left[g]:
                i = left[g].pop(0)
                f = list(fails[i])
                if not f:
                    f = [("G3", a, r[i][a]) for a in accepted if not r[i][a] < 0.80]
                    f += [("G4", a, dist[i][a]) for a in accepted if regime[a] == g and not dist[i][a] >= 70]
                res[i] = ("rejected" if f else "accepted", k, f)
                if not f:
                    accepted.append(i)
                    break
    for i in regime:
        res.setdefault(i, ("not_reached", "", []))
    n = {g: sum(regime[a] == g for a in accepted) for g in queues}
    return res, {g: 3 - n[g] for g in queues if n[g] < 3}


def gate(root):
    c = candidates()
    pts = cells(root, c.index)
    elev = {**c.elev_m.to_dict(), **load_elev({i: pts[i] for i in c.index if c.regime[i] == "highlands"})}
    h = pd.DataFrame({i: load_hourly(root, i) for i in c.index})
    desc = {i: describe(i, c.loc[i], *pts[i], elev[i], float(h[i].notna().mean())) for i in c.index}
    fails = {i: static_fails(desc[i], c.regime[i], c.pdp8_region[i]) for i in c.index}
    check = needs_check(desc, fails)
    if check:
        sys.exit(f"CAN KIEM TRA TAY (can tren khoang cach toi du an > 10 km, chua chay chon, khong ghi file): {check}")
    r = h.corr()                                # Pearson, chi gio hop le o ca hai chuoi (d4)
    dist = pd.DataFrame({a: {b: km(pts[a], pts[b]) for b in c.index} for a in c.index})
    res, short = select(make_queues(c), fails, r, dist)
    rows = []
    for i in c.index:
        dec, k, f = res[i]
        item, conflict, value = (";".join(str(x) for x in col) for col in zip(*f)) if f else ("", "", "")
        rows.append(dict(id=i, regime=c.regime[i], pick=c.pick[i], lat=pts[i][0], lon=pts[i][1], decision=dec, round=k,
                         failed_item=item, conflict_site=conflict, value=value,
                         **{x: v for x, v in desc[i].items() if x not in ("lat", "lon")}))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(DOCS, "gate_result.csv"), index=False)
    r.to_csv(os.path.join(DOCS, "gate_r.csv"), index_label="id")
    dist.to_csv(os.path.join(DOCS, "gate_dist.csv"), index_label="id")
    print(out[["id", "regime", "pick", "decision", "round", "failed_item", "conflict_site", "value"]].to_string(index=False))
    acc = [i for i in c.index if res[i][0] == "accepted"]
    print(f"DUOC CHON ({len(acc)}): {', '.join(acc)}")
    for g, n in short.items():
        print(f"THIEU: {g} con thieu {n} tram, hang doi da het")


def selftest():
    def raises(exc, fn, *a, **k):
        try:
            fn(*a, **k)
        except exc as e:
            return str(e)
        raise AssertionError(f"{fn.__name__} khong bao loi {exc}")

    def snapshot():
        out = {}
        for n in sorted(os.listdir(DOCS)):
            if n.startswith("gate_"):
                with open(os.path.join(DOCS, n), "rb") as f:
                    out[n] = f.read()
        return out
    before = snapshot()

    # hourly: 3/4 gia tri hop le, gia tri am, dong thieu -> gio khong hop le; nam khac -> loi
    s = pd.Series(np.arange(len(STEPS)) % 4 + 1.0, index=STEPS)
    assert len(hourly(s)) == 17544 and (hourly(s) == 2.5).all()
    bad = s.copy()
    bad.iloc[1], bad.iloc[4] = np.nan, -1.0
    bad = bad.drop(STEPS[8])
    assert np.flatnonzero(np.isnan(hourly(bad))).tolist() == [0, 1, 2]
    for t in ("2015-12-31 23:45", "2018-01-01 00:00", "2016-01-01 00:07", "2016-01-01 00:00"):
        raises(ValueError, hourly, pd.concat([s, pd.Series([1.0], index=[pd.Timestamp(t)])]))

    # hang doi doc tu candidates.csv = rule.md muc 5
    c = candidates()
    assert make_queues(c) == {"mekong": ["M1", "M2", "M4", "M3B", "M5"], "central_coast": ["C1", "C3", "C4", "C2", "C5"],
                              "highlands": ["T1", "T2", "T3", "T4", "T5"], "offshore": ["O1", "O2", "O5", "O3", "O4"]}
    assert list(make_queues(c)) == ["mekong", "central_coast", "highlands", "offshore"]     # == cua dict khong xet thu tu
    osm = pd.read_csv(os.path.join(DOCS, "m3b_osm_nodes.csv"))
    near = min(km((c.lat["M3B"], c.lon["M3B"]), p) for p in zip(osm.lat, osm.lon))
    assert PROJECT_KM["M3B"] == math.ceil(near * 10) / 10                                   # tuabin gan nhat, lam tron len

    # G0-G2 tai chinh toa do csv: khong rot; roi pha tung muc
    def d(i, lat=None, lon=None, elev=None, valid=1.0):
        e = c.loc[i]
        return describe(i, e, lat or e.lat, lon or e.lon, e.elev_m if elev is None else elev, valid)

    def items(i, x):
        return [f[0] for f in static_fails(x, c.regime[i], c.pdp8_region[i])]
    good = {i: d(i) for i in c.index}
    assert all(items(i, good[i]) == [] for i in c.index) and needs_check(good, {i: [] for i in c.index}) == {}
    assert items("M1", {**good["M1"], "valid_frac": 0.9899}) == ["G0"] and items("M1", {**good["M1"], "valid_frac": 0.99}) == []
    assert items("T1", d("T1", elev=299)) == ["G1"]                     # duoi 300 m -> nhan none
    assert items("O5", {**good["O5"], "region": "Bac Bo"}) == ["G1"]
    assert items("O2", {**good["O2"], "land_frac_3x3": 0.01}) == ["G2"] and items("O2", {**good["O2"], "coast_km": 14.9}) == ["G2"]
    far = d("C3", lat=c.lat["C3"] + 0.02)                               # 8.3 + 2.2 km: vuot can tren -> kiem tra tay, khong loai
    assert items("C3", far) == [] and list(needs_check({"C3": far}, {"C3": []})) == ["C3"]
    moved = d("O1", lat=c.lat["M1"], lon=c.lon["M1"])                   # o tra ve khac diem csv: moi dai luong theo o tra ve
    assert moved["label"] == "central_coast" and abs(moved["land_frac_3x3"] - c.land_frac_3x3["M1"]) < 0.011
    assert moved["region"] == "Nam Bo" and items("O1", moved) == ["G1", "G1", "G2", "G2"]
    assert abs(km((0, 0), (0, 1)) - 6371 * math.pi / 180) < 1e-9

    # thuat toan vong: ma tran gia lap (r 0.1, cach 500 km), sua tung cap
    ids = ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4"]
    q = {"a": ids[:4], "b": ids[4:]}

    def run(r_pairs=(), d_pairs=(), fails=()):
        r = pd.DataFrame(0.1, index=ids, columns=ids)
        dist = pd.DataFrame(500.0, index=ids, columns=ids)
        for m, pairs in ((r, r_pairs), (dist, d_pairs)):
            for x, y, v in pairs:
                m.loc[x, y] = m.loc[y, x] = v
        res, short = select(q, {i: [("G0", "", 0.5)] if i in fails else [] for i in ids}, r, dist)
        return res, short, [i for i in ids if res[i][0] == "accepted"]
    res, short, acc = run()
    assert acc == ["a1", "a2", "a3", "b1", "b2", "b3"] and short == {} and res["a4"][0] == "not_reached" and res["b3"][1] == 3
    res, short, acc = run(r_pairs=[("a1", "b1", 0.80), ("a1", "b2", 0.7999)])           # G3 lien che do; bien 0.80 bi loai
    assert res["b1"] == ("rejected", 1, [("G3", "a1", 0.80)]) and acc == ["a1", "a2", "a3", "b2", "b3", "b4"] and short == {}
    res, short, acc = run(d_pairs=[("a1", "a2", 69.99), ("a1", "a3", 70.0), ("a1", "b1", 1.0)])   # G4 chi cung che do; 70.0 dat
    assert res["a2"] == ("rejected", 2, [("G4", "a1", 69.99)]) and acc == ["a1", "a3", "a4", "b1", "b2", "b3"]
    res, short, acc = run(r_pairs=[("a4", "a1", 0.9), ("a1", "b1", 0.9)], fails=["a1"])   # tram da rot khong chan tram khac
    assert res["a1"][2] == [("G0", "", 0.5)] and acc == ["a2", "a3", "a4", "b1", "b2", "b3"]
    res, short, acc = run(fails=["a1", "a3"])                                            # het hang doi -> bao thieu
    assert acc == ["a2", "a4", "b1", "b2", "b3"] and short == {"a": 1}

    # doc file, do cao, tai: thu muc tam, download_one gia (khong mang)
    real = dl.download_one
    with tempfile.TemporaryDirectory() as t:
        os.mkdir(os.path.join(t, "data_raw_sites"))

        def write(year, lat=9.5, row_year=None, n=1, path=None):
            path = path or raw_path(t, "M1", year)
            with open(path, "w") as f:
                f.write(f"SiteID,1,Site Timezone,7,Data Timezone,7,Longitude,105.5,Latitude,{lat}\nYear,Month,Day,Hour,Minute,{WS}\n")
                f.write(f"{row_year or year},1,1,0,0,5\n" * n)
        write(2016), write(2017)
        assert cells(t, ["M1"]) == {"M1": (9.5, 105.5)} and np.isnan(load_hourly(t, "M1")).all()
        write(2017, row_year=2018)
        raises(ValueError, load_hourly, t, "M1")
        write(2017, lat=9.53)
        assert "khac 2017" in raises(ValueError, cells, t, ["M1"])

        e = os.path.join(t, "e.csv")
        raises(FileNotFoundError, load_elev, {"T1": (16.0, 106.0)}, e)
        pd.DataFrame([("T1", 16.0, 106.0, 471)], columns=["id", "lat", "lon", "elev_m"]).to_csv(e, index=False)
        assert load_elev({"T1": (16.0, 106.0)}, e) == {"T1": 471}
        raises(ValueError, load_elev, {"T1": (16.03, 106.0)}, e)

        calls = []

        def fake(n):
            def f(url, dest):
                calls.append(url)
                if n is None:
                    raise RuntimeError("HTTP 403 - KEY1 x@y")
                write(2016, n=n, path=dest)
                return 1
            return f
        try:
            p = raw_path(t, "M1", 2016)
            dl.download_one = fake(3)
            assert "khong du" in raises(SystemExit, download, t, "M1:2016", "KEY1", "x@y", 0) and not os.path.exists(p)
            dl.download_one = fake(None)
            msg = raises(SystemExit, download, t, "M1:2016", "KEY1", "x@y", 0)
            assert "HTTP 403" in msg and "KEY1" not in msg and "x@y" not in msg
            dl.download_one = fake(YEARS[2016])
            download(t, "M1:2016", "KEY1", "x@y", 0)
            download(t, "M1:2016", "KEY1", "x@y", 0)                     # da du -> khong goi lai
            assert len(calls) == 3 and complete(p, 2016)
            raises(SystemExit, download, t, "C1:2016", "KEY1", "x@y", 0)  # o pilot khong tai
        finally:
            dl.download_one = real
    assert snapshot() == before
    print("selftest OK: G0-G4, bien 0.80 / 70.0, du bi, thieu tram, nam ngoai 2016-2017, gio 3/4, tai file, do cao")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT, help="goc repo chua du lieu tho")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--only", help="vd M1:2016 (chi voi --download)")
    ap.add_argument("--elev", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    elif args.download:
        download(args.root, args.only, os.environ.get("NREL_API_KEY", ""), os.environ.get("NREL_EMAIL", ""))
    elif args.elev:
        fetch_elev(args.root)
    else:
        gate(args.root)
