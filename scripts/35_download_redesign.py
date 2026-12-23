"""
T44 (M30, M32): tai du lieu tho thiet ke lai, 10 tram duoc chon x 2007-2021 -> data_raw_sites/<id>_<nam>_15min.csv.

Chi kiem tra tinh toan ven, khong tinh / khong in thong ke gia tri cua nam nao (M32 quy tac 6).
Nhan thoi gian giu nguyen nhu API tra ve; viec sua 28 dong bi cuon thuoc buoc dung du lieu (T45).

    py scripts/35_download_redesign.py                        (liet ke, khong mang)
    py scripts/35_download_redesign.py --copy-pilot           (24 file pilot -> data_raw_sites, khong mang)
    py scripts/35_download_redesign.py --check-utc C1:2017    (1 request utc=true, so voi file cuc bo)
    py scripts/35_download_redesign.py --download [--only C1:2007]   (can NREL_API_KEY / NREL_EMAIL; tai tiep duoc)
    py scripts/35_download_redesign.py --manifest             (chi ghi khi du 150/150)
    py scripts/35_download_redesign.py --selftest
"""

import argparse
import calendar
import contextlib
import csv
import hashlib
import http.client
import importlib.util
import io
import os
import re
import shutil
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("gate34", os.path.join(ROOT, "scripts", "34_site_gate.py"))
sg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sg)
dl = sg.dl

MANIFEST = os.path.join(ROOT, "docs", "data_redesign", "manifest.csv")
YEARS = range(2007, 2022)
LABELS = ["Year", "Month", "Day", "Hour", "Minute"]
NET = (urllib.error.URLError, TimeoutError, ConnectionError, ssl.SSLError, http.client.HTTPException)


def column(attr):
    """Ten thuoc tinh trong request -> ten cot trong file tra ve."""
    kind, h = attr.split("_")
    if attr == "pressure_0m":
        return "surface air pressure (Pa)"
    name, unit = {"windspeed": ("wind speed", "m/s"), "winddirection": ("wind direction", "deg"),
                  "temperature": ("air temperature", "C"), "pressure": ("air pressure", "Pa")}[kind]
    return f"{name} at {h} ({unit})"


COLUMNS = [column(a) for a in dl.ATTRIBUTES]


def sites():
    """10 tram duoc chon: toa do yeu cau (candidates.csv) + o luoi phai tra ve (gate_result.csv)."""
    g = pd.read_csv(os.path.join(sg.DOCS, "gate_result.csv")).set_index("id")
    g = g[g.decision == "accepted"]
    c = sg.candidates()
    if len(g) != 10:
        raise ValueError(f"gate_result.csv co {len(g)} tram accepted, can 10")
    return {i: dict(req=(c.lat[i], c.lon[i]), cell=(g.lat[i], g.lon[i])) for i in g.index}


def is_pilot(cid, year):
    return cid in sg.PILOT and year >= 2016


def raw(root, cid, year, folder="data_raw_sites"):
    return os.path.join(root, folder, f"{cid}_{year}_15min.csv")


def problem(path, year, cell, tz="7"):
    """Ly do file chua hoan chinh; "" = hoan chinh. tz=None: khong xet mui gio (file utc=true)."""
    if not os.path.exists(path):
        return "chua co file"
    try:
        hdr, cols, n = dl.sniff(path)
        if hdr is None:
            return "khong thay dong header"
        cols = [c.strip() for c in cols]
        missing = [c for c in LABELS + COLUMNS if c not in cols]
        if missing or cols[:5] != LABELS:
            return f"thieu hoac sai thu tu cot {missing}"
        days = 366 if calendar.isleap(year) else 365
        if n != days * 96:
            return f"{n} dong, can {days * 96}"
        with open(path, newline="", encoding="utf-8") as f:
            text = f.read()
        rows = list(csv.reader(io.StringIO(text, newline="")))
        if not text.endswith("\n") or any(len(r) != len(cols) for r in rows[hdr + 1:]):
            return "co dong bi cat cut"
        grid = pd.date_range(f"{year}-01-01", periods=n, freq="15min")
        if [tuple(map(int, r[:5])) for r in rows[hdr + 1:]] != list(zip(grid.year, grid.month, grid.day, grid.hour, grid.minute)):
            return "nhan thoi gian khac luoi 15 phut cua nam"
        meta = dict(zip(rows[0][::2], rows[0][1::2]))
        if tz is not None and meta["Data Timezone"] != tz:
            return f"Data Timezone {meta['Data Timezone']}, can {tz}"
        got = float(meta["Latitude"]), float(meta["Longitude"])
        if not np.allclose(got, cell, rtol=0, atol=1e-6):
            return f"o luoi {got}, can {tuple(map(float, cell))}"
    except (ValueError, KeyError, csv.Error) as e:
        return f"khong doc duoc: {type(e).__name__} {e}"
    return ""


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pick(only, jobs):
    if only is None:
        return jobs
    out = [j for j in jobs if f"{j[0]}:{j[1]}" == only]
    if not out:
        sys.exit(f"{only}: khong nam trong danh sach cua lenh nay (vd C1:2007)")
    return out


def listing(root, s):
    """Dem 150 tram-nam, khong mang. File co mat nhung hong duoc in kem ly do."""
    n = dict(copied=0, to_copy=0, local=0, todo=0, bad=0)
    for i in s:
        for y in YEARS:
            p, pilot = raw(root, i, y), is_pilot(i, y)
            here = os.path.exists(p)
            if pilot and not here:
                p = sg.raw_path(root, i, y)
            why = problem(p, y, s[i]["cell"])
            if why and os.path.exists(p):
                n["bad"] += 1
                print(f"HONG {i} {y}: {why}")
            if pilot:
                n["copied" if here and not why else "to_copy"] += 1
            else:
                n["todo" if why else "local"] += 1
    print(f"{len(s)} tram x {len(YEARS)} nam = {len(s) * len(YEARS)} tram-nam: {n['copied'] + n['to_copy']} ban sao pilot "
          f"({n['copied']} da chep), {n['local']} da co cuc bo, {n['todo']} can tai; {n['bad']} file hong")
    return n


def copy_pilot(root, s, jobs):
    os.makedirs(os.path.join(root, "data_raw_sites"), exist_ok=True)
    for i, y in jobs:
        src, dest = sg.raw_path(root, i, y), raw(root, i, y)
        why = problem(src, y, s[i]["cell"])
        if why:
            sys.exit(f"{i} {y} LOI nguon pilot: {why}")
        h = sha256(src)
        if os.path.exists(dest):
            if sha256(dest) != h:
                sys.exit(f"{i} {y} LOI: {dest} da co va khac file pilot, khong ghi de")
            print(i, y, "da chep, bo qua")
            continue
        shutil.copyfile(src, dest + ".part")
        if sha256(dest + ".part") != h:
            sys.exit(f"{i} {y} LOI: ban sao khac SHA-256 voi nguon")
        os.replace(dest + ".part", dest)
        print(i, y, "da chep", h[:12])


def fetch(url, dest, check, tag, pause):
    """Tai vao <dest>.part, dat kiem tra moi doi ten. Loi mang / 5xx va file hong: moi loai duoc tai lai 1 lan (M32 quy tac 7)."""
    left = {"mang": 1, "kiem tra": 1}
    while True:
        try:
            size = dl.download_one(url, dest + ".part")
            kind, why = "kiem tra", check(dest + ".part")
        except NET as e:
            kind, why = "mang", f"{type(e).__name__}: {e}"
        except RuntimeError as e:
            why = str(e)
            kind = "mang" if re.match(r"HTTP 5\d\d", why) else "dung" if why.startswith("HTTP") else "kiem tra"
        if not why:
            os.replace(dest + ".part", dest)
            print(f"{tag} OK {size} byte", flush=True)
            return
        why = dl.mask(url, why)
        if not left.get(kind):                  # .part (neu co) giu lai de xem loi; khong bao gio mang ten that
            sys.exit(f"{tag} LOI, dung: {why}")
        left[kind] -= 1
        print(f"{tag} loi {kind}, tai lai 1 lan: {why}", flush=True)
        time.sleep(pause)


def credentials():
    key, email = os.environ.get("NREL_API_KEY", ""), os.environ.get("NREL_EMAIL", "")
    if not key or not email:
        sys.exit("Thieu bien moi truong NREL_API_KEY / NREL_EMAIL")
    return key, email


def download(root, s, jobs, key, email, pause=2.0):
    os.makedirs(os.path.join(root, "data_raw_sites"), exist_ok=True)
    for k, (i, y) in enumerate(jobs, 1):
        dest, tag = raw(root, i, y), f"[{k}/{len(jobs)}] {i} {y}"
        if not problem(dest, y, s[i]["cell"]):
            print(tag, "da du, bo qua")
            continue
        fetch(dl.build_url(*s[i]["req"], y, 15, key, email, "", ""), dest, lambda p: problem(p, y, s[i]["cell"]), tag, pause)
        time.sleep(pause)


def check_utc(root, s, cid, year, key, email, pause=2.0):
    """File cuc bo phai bang file utc=true cuon vong 7 h (28 buoc): local[i] = utc[(i - 28) mod N]."""
    local, dest, cell = raw(root, cid, year), raw(root, cid, year, "data_raw_utc_check"), s[cid]["cell"]
    why = problem(local, year, cell)
    if why:
        sys.exit(f"{cid} {year} LOI file cuc bo: {why}")
    if problem(dest, year, cell, tz=None):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        fetch(dl.build_url(*s[cid]["req"], year, 15, key, email, "", "", utc="true"), dest,
              lambda p: problem(p, year, cell, tz=None), f"{cid} {year} utc=true", pause)
    a, b = (sg.vr.read_nrel_csv(p)[COLUMNS].to_numpy(float) for p in (local, dest))
    b = np.roll(b, 28, axis=0)
    bad = int(((a != b) & ~(np.isnan(a) & np.isnan(b))).sum())
    print(f"{cid} {year} utc=true cuon 7 h: {'DAT' if not bad else 'KHONG DAT'}, {bad} / {a.size} o khac nhau")
    if bad:
        sys.exit(1)


def manifest(root, s, jobs, out=MANIFEST):
    rows, bad = [], []
    for i, y in jobs:
        p = raw(root, i, y)
        why = problem(p, y, s[i]["cell"])
        if not why and is_pilot(i, y) and sha256(p) != sha256(sg.raw_path(root, i, y)):
            why = "khac file pilot goc"
        if why:
            bad.append(f"{i} {y}: {why}")
            continue
        lat, lon = sg.cell(p)
        rows.append(dict(id=i, year=y, file=f"data_raw_sites/{os.path.basename(p)}", origin="pilot_copy" if is_pilot(i, y) else "nrel",
                         rows=dl.sniff(p)[2], bytes=os.path.getsize(p), sha256=sha256(p), cell_lat=lat, cell_lon=lon))
    if bad:
        sys.exit("\n".join(bad) + f"\n{len(rows)}/{len(jobs)} file hoan chinh, khong ghi manifest")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"{len(rows)}/{len(jobs)} file hoan chinh -> {out}")


def selftest():
    def stops(fn, *a, **k):
        try:
            fn(*a, **k)
        except SystemExit as e:
            assert e.code, "thoat voi ma 0"
            return str(e.code)
        raise AssertionError(f"{fn.__name__} khong dung")

    s = sites()
    assert COLUMNS[3] == sg.WS and COLUMNS[-3:] == ["surface air pressure (Pa)", "air pressure at 100m (Pa)", "air pressure at 200m (Pa)"]
    key, email, cell = "Kq7Zp2Xw9Rt4Lm6Vb8Nc3Hs5Jd1Gf0TyUiOeAaQz", "ten.rieng+nrel@vidu.org", s["C1"]["cell"]
    enc = "ten.rieng%2Bnrel%40vidu.org"

    def lines(year, cell=cell, tz=7, shift=0):
        """File gia: gia tri = chi so dong (cuon di `shift`), khong phai du lieu that."""
        t = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:45", freq="15min")
        v = np.roll(np.arange(len(t)), shift)
        return [f"SiteID,1,Site Timezone,7,Data Timezone,{tz},Longitude,{cell[1]},Latitude,{cell[0]}", ",".join(LABELS + COLUMNS)] + [
            f"{a.year},{a.month},{a.day},{a.hour},{a.minute}," + ",".join([str(x)] * 18) for a, x in zip(t, v)]

    def body(ls):
        return ("\n".join(ls) + "\n").encode()

    def put(path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def http_error(code, text):
        return urllib.error.HTTPError("https://x", code, "loi", {}, io.BytesIO(text.encode()))

    urls, sleeps, queue, log = [], [], [], io.StringIO()

    def opener(req, timeout=None):              # thay urlopen: lay lan luot bytes hoac loi trong queue
        urls.append(req.full_url)
        x = queue.pop(0)
        if isinstance(x, BaseException):
            raise x
        return io.BytesIO(x)

    real = urllib.request.urlopen, time.sleep, dl.download_one
    try:
        urllib.request.urlopen, time.sleep = opener, sleeps.append
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(log):
            # tieu chi 6: khoa / email nam vat qua diem cat 500 va 400, tho va ma hoa URL
            url, dest = dl.build_url(1, 2, 2007, 15, key, email, "", ""), os.path.join(t, "x")
            assert "utc=false" in url and enc in url
            for secret in (key, email, enc, enc.lower()):
                for cut, wrap in ((500, lambda x: http_error(403, x)), (400, lambda x: ('{"m": "' + x).encode()),
                                  (500, lambda x: http_error(403, '{"errors": ["' + x + '"]}'))):
                    for k in range(0, len(secret) + 12, 3):
                        queue[:] = [wrap("." * (cut - k) + secret + "." * 50)]
                        try:
                            dl.download_one(url, dest)
                            raise AssertionError("download_one khong bao loi")
                        except RuntimeError as e:
                            assert not any(secret[j:j + 4] in str(e) for j in range(len(secret) - 3)), (cut, k)
            assert not os.path.exists(dest) and dl.mask("https://x?api_key=&email=", "abc") == "abc"

            # tieu chi 3: tung loi mot; file dung cua nam thuong va nam nhuan
            y17, p = lines(2017), os.path.join(t, "f.csv")

            def why(ls, year=2017, raw_bytes=None):
                return problem(put(p, raw_bytes or body(ls)), year, cell)
            assert why(y17) == "" and why(lines(2016), 2016) == "" and len(lines(2016)) == 35138
            assert problem(p + "x", 2016, cell) == "chua co file" and "dong" in why(y17, 2016)
            assert "dong" in why(y17[:20000]) and os.path.getsize(p) > 10000
            assert "cat cut" in why(None, raw_bytes=body(y17)[:-3]) and "cat cut" in why(None, raw_bytes=body(y17)[:-1])
            assert "cat cut" in why(y17[:9] + [y17[9][:-6]] + y17[10:])
            assert "header" in why(y17[:1] + y17[2:]) and "200m (Pa)" in why([y17[0], y17[1].replace("200m (Pa)", "160m (Pa)")] + y17[2:])
            assert "luoi" in why(y17[:9] + y17[8:9] + y17[10:]) and "luoi" in why(y17[:2] + y17[3:] + y17[2:3])
            assert "Timezone" in why(lines(2017, tz=0)) and "o luoi" in why(lines(2017, cell=(cell[0] + 0.03, cell[1])))

            # tieu chi 1: 150 = 24 ban sao + phan con lai
            jobs = [(i, y) for i in s for y in YEARS]
            assert len(jobs) == 150 and sum(is_pilot(*j) for j in jobs) == 24
            m1 = put(raw(t, "M1", 2016), body(lines(2016, s["M1"]["cell"])))
            assert listing(t, s) == dict(copied=0, to_copy=24, local=1, todo=125, bad=0)

            # tieu chi 2: ban sao pilot
            two = [("C1", 2016), ("C1", 2017)]
            for (i, y), b in zip(two, (body(lines(2016)), body(y17))):
                put(sg.raw_path(t, i, y), b)
            src = [sha256(sg.raw_path(t, *j)) for j in two]
            copy_pilot(t, s, two), copy_pilot(t, s, two)
            assert [sha256(raw(t, *j)) for j in two] == src
            put(raw(t, "C1", 2017), b"khac")
            assert "khong ghi de" in stops(copy_pilot, t, s, two)
            with open(raw(t, "C1", 2017), "rb") as f:
                assert f.read() == b"khac"
            assert [sha256(sg.raw_path(t, *j)) for j in two] == src and "nguon" in stops(copy_pilot, t, s, [("T1", 2016)])
            os.remove(raw(t, "C1", 2017))
            copy_pilot(t, s, two)

            # tieu chi 4-5: moi kich ban = phan hoi lan luot -> so request, dat / dung
            good, cut, j7, dest = body(lines(2007)), body(lines(2007)[:20000]), [("C1", 2007)], raw(t, "C1", 2007)

            def run(*replies):
                queue[:], n = list(replies), len(urls)
                sleeps.clear()
                try:
                    download(t, s, j7, key, email)
                    msg = ""
                except SystemExit as e:
                    msg = str(e.code)
                    assert msg and not os.path.exists(dest) and key not in msg and email not in msg and enc not in msg
                assert not queue and set(sleeps) <= {2.0}
                if not msg:
                    assert not problem(dest, 2007, cell) and not os.path.exists(dest + ".part") and len(sleeps) == len(replies)
                    os.remove(dest)
                return len(urls) - n, msg
            assert run(good) == (1, "") and run(cut, good) == (2, "") and run(b'{"a": 1}', good) == (2, "")
            for e in (TimeoutError(), urllib.error.URLError("x"), ConnectionResetError(), http.client.IncompleteRead(b""), http_error(503, f"{key} {email} {enc}")):
                assert run(e, good) == (2, "")
            assert run(TimeoutError(), cut, good) == (3, "")
            assert "dong" in run(cut, cut)[1] and "TimeoutError" in run(TimeoutError(), TimeoutError())[1]
            assert "HTTP 502" in run(http_error(502, "x"), http_error(502, "x"))[1]
            for code in (429, 403, 400):
                n, msg = run(http_error(code, f"{key} {email} {enc}"))
                assert n == 1 and f"HTTP {code}" in msg
            put(dest, cut)                       # file cut duoi ten that: tai lai; file du: khong hoi lai
            assert run(good) == (1, "")
            put(dest, good), download(t, s, j7, key, email)
            os.remove(dest)

            def broken(url, path):              # ngat giua luc ghi -> khong co file mang ten that
                put(path, good[:50000])
                raise KeyboardInterrupt
            dl.download_one = broken
            try:
                download(t, s, j7, key, email)
                raise AssertionError("KeyboardInterrupt bi nuot")
            except KeyboardInterrupt:
                assert not os.path.exists(dest) and os.path.exists(dest + ".part")
            dl.download_one = real[2]
            assert run(good) == (1, "") and "danh sach" in stops(pick, "C1:2017", j7)

            # tieu chi 7: local = utc cuon 28 buoc; may chu bo qua utc=true hoac sai 1 o -> khong dat
            utc, u17 = raw(t, "C1", 2017, "data_raw_utc_check"), lines(2017, tz=0, shift=-28)
            queue[:] = [body(u17)]
            check_utc(t, s, "C1", 2017, key, email)
            assert "utc=true" in urls[-1] and "utc=false" not in urls[-1]
            check_utc(t, s, "C1", 2017, key, email)       # da co file: khong hoi lai
            u17[100] = u17[100][:-1] + ("1" if u17[100][-1] != "1" else "2")
            for b in (body(u17), body(y17)):
                put(utc, b)
                assert stops(check_utc, t, s, "C1", 2017, key, email) == "1"

            # manifest: thieu file -> khong ghi; du -> hash dung, nguon dung
            out = os.path.join(t, "docs", "manifest.csv")
            assert "2/3" in stops(manifest, t, s, two + j7, out) and not os.path.exists(out)
            manifest(t, s, two + [("M1", 2016)], out)
            m = pd.read_csv(out)
            assert list(m.columns) == ["id", "year", "file", "origin", "rows", "bytes", "sha256", "cell_lat", "cell_lon"]
            assert list(m.origin) == ["pilot_copy", "pilot_copy", "nrel"] and list(m.sha256) == src + [sha256(m1)] and list(m.rows) == [35136, 35040, 35136]
            assert not queue and not any(x in log.getvalue() for x in (key, email, enc))
    finally:
        urllib.request.urlopen, time.sleep, dl.download_one = real
    print("selftest OK: 150 tram-nam, ban sao pilot, file hoan chinh, ghi nguyen tu, tai lai / dung, che khoa, utc, manifest")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT, help="goc repo chua du lieu tho")
    ap.add_argument("--only", help="vd C1:2007 (chi voi --download)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--copy-pilot", action="store_true")
    mode.add_argument("--download", action="store_true")
    mode.add_argument("--check-utc", metavar="ID:NAM")
    mode.add_argument("--manifest", action="store_true")
    mode.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.only and not args.download:
        ap.error("--only chi dung voi --download")
    if args.selftest:
        selftest()
        sys.exit()
    S = sites()
    ALL = [(i, y) for i in S for y in YEARS]
    if args.copy_pilot:
        copy_pilot(args.root, S, [j for j in ALL if is_pilot(*j)])
    elif args.download:
        download(args.root, S, pick(args.only, [j for j in ALL if not is_pilot(*j)]), *credentials())
    elif args.check_utc:
        check_utc(args.root, S, *pick(args.check_utc, ALL)[0], *credentials())
    elif args.manifest:
        manifest(args.root, S, ALL)
    else:
        listing(args.root, S)
