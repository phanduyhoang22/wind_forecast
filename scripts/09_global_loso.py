"""
Tong quat hoa giua cac vung: Global pooled va Leave-One-Site-Out (LOSO).

  global : 1 model hoc tren train cua CA 4 tram, cham tren test tung tram
  loso   : 4 fold; hoc tren train cua 3 tram (val cua 3 tram do de early stop),
           cham tren test tram con lai
           (khong fine-tune, khong thay mot nhan nao cua tram bi giu lai)

Ca hai KHONG dung site ID: model khong biet mau den tu tram nao, nen khoang
cach LOSO - global la chi phi chuyen giao thuan tuy.

Chuan hoa: moi tram dung MinMax fit tren doan train cua chinh no (04). Voi
tram bi giu lai, dieu nay chi dung thong ke khi hau (min/max toc do gio lich su),
khong dung nhan cua giai doan test -- tuong duong mot tram moi co du lieu NWP/
reanalysis lich su nhung chua co mo hinh.
Tram thiet ke lai (M31): moi fold MOT MinMax fit tren hang train cua cac tram nguon, ap cho ca tram dich.

Dung lai nguyen run_nn cua 07: lop Pooled gia lap giao dien SiteData.

    py scripts/09_global_loso.py --models Mamba,LSTM --seeds 3
    py scripts/09_global_loso.py --models Mamba --seeds 1 --epochs 1 --max-batches 3   # chay thu
    py scripts/09_global_loso.py --selftest     # tram thiet ke lai tong hop: 07, 09, 12

T26 (doi chung mo ta, 8 tram, --features wind): --pool loro = 4 fold bo ca che do (C1, loroW8_*),
--pool match = 8 fold, 6 nguon: bo tram dich va q(t), giu ban cung che do (C2, matchW8_*).
    py scripts/09_global_loso.py --pool loro --sites A,B,C,D,E,F,G,H --models Mamba --seeds 3 --features wind --out <csv>
"""

import argparse
import importlib.util
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "pilot_8site", "results")


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dp = _load("dp", "04_data_pipeline.py")
bm = _load("bm", "07_run_benchmark.py")


FEATURE_SETS = dp.FEATURE_SETS   # E7, dinh nghia trong 04 (07/16 cung dung)


class RowScaler:
    """Dao chuan hoa theo tung dong test -- moi dong thuoc mot tram khac nhau.
    run_nn goi inverse(p.reshape(-1, 1)) dung mot lan tren du doan test."""

    def __init__(self, lo, span, base=None):
        self.lo, self.span, self.base = lo, span, base

    def inverse(self, a):
        if self.base is not None:                    # delta: cong lai v(t) truoc khi doi ve m/s
            a = a + self.base
        return a * self.span + self.lo


class Pooled:
    """Ghep nhieu SiteData thanh mot khoi. Chi so cua moi tram duoc cong offset
    nen cua so khong bao gio vat qua ranh gioi giua hai tram."""

    idx_test, idx_calib = dp.SiteData.idx_test, dp.SiteData.idx_calib       # cung khoa 2019-2021 nhu SiteData

    def __init__(self, sites, train_sites, test_sites, delta=False, features="all"):
        ds = {s: sites[s] for s in sites}
        order = list(ds)
        f0 = ds[order[0]].features
        assert all(ds[s].features == f0 for s in order), "dac trung cac tram khong cung thu tu"
        self.horizons, target = ds[order[0]].horizons, ds[order[0]].target
        assert all(ds[s].horizons == self.horizons and ds[s].target == target for s in order), "horizon/dich khac nhau"
        keep = dp.feature_columns(ds[order[0]], features)
        f0 = [f0[i] for i in keep]
        off, n = {}, 0
        for s in order:
            off[s] = n
            n += len(ds[s].X)
        self.X = np.vstack([ds[s].X[:, keep] for s in order])
        self.locked = any(ds[s].locked for s in order)
        if self.locked:                              # thiet ke lai: scaler chi tu tram nguon (M31)
            self._source_scaling(ds, off, keep, train_sites)
        self.y = np.vstack([ds[s].y for s in order])
        self.y_raw = np.vstack([ds[s].y_raw for s in order])

        self.idx_train = np.concatenate([ds[s].idx_train + off[s] for s in train_sites])
        self.idx_val = np.concatenate([ds[s].idx_val + off[s] for s in train_sites])
        # _idx_*: ghep duoc ca khi con khoa; doc qua idx_test / idx_calib moi can dang ky truoc
        self._idx_test = np.concatenate([ds[s]._idx_test + off[s] for s in test_sites])
        self._idx_calib = np.concatenate([ds[s]._idx_calib + off[s] for s in train_sites])    # 2019 cua tram NGUON
        self.test_site = np.concatenate([[s] * len(ds[s]._idx_test) for s in test_sites])

        self._start = np.array([off[s] for s in order])
        self._lo = np.array([ds[s].scaler_y.lo[0] for s in order], np.float32)
        self._span = np.array([ds[s].scaler_y.span[0] for s in order], np.float32)
        self._base_col = None
        if delta:
            # Hop #3: hoc y(t+h) - v(t). Cot wind_speed cua X va y cung thang (deu fit
            # tren ws[:n_tr] cua tram) -> hieu o thang chuan hoa; du doan 0 = persistence.
            # Thiet ke lai: cot dich la cong suat, X va y cung thang co dinh 0-100.
            ws = self._base_col = f0.index(target)
            self.y = self.y - self.X[:, ws:ws + 1]
        self.scaler_y = self.scaler_at(self._idx_test)
        self.seq_len = dp.SEQ_LEN
        self.features = f0

    def _source_scaling(self, ds, off, keep, train_sites):
        """Doi X (dang o thang rieng tung tram) sang MinMax gop hang train cua cac tram nguon. min/max cua
        min/max tung tram = min/max cua hang gop; di nguoc bang float64 nen sai so chi co float32."""
        assert all(len(d.scaler_x.lo) == d.n_features for d in ds.values()), "Pooled can SiteData du cot"
        sx = dp.MinMax().fit(np.vstack([a[keep] for s in train_sites for a in (ds[s].scaler_x.lo, ds[s].scaler_x.hi)]))
        for s, d in ds.items():
            rows = slice(off[s], off[s] + len(d.X))
            self.X[rows] = sx.transform(self.X[rows].astype(np.float64) * d.scaler_x.span[keep] + d.scaler_x.lo[keep])

    def scaler_at(self, idx):
        """RowScaler cho du doan (len(idx), H) da trai phang: moi hang dung scaler_y cua tram chua no."""
        H = len(self.horizons)
        site = np.searchsorted(self._start, idx, side="right") - 1
        base = None if self._base_col is None else np.repeat(self.X[idx, self._base_col], H).reshape(-1, 1)
        return RowScaler(np.repeat(self._lo[site], H).reshape(-1, 1), np.repeat(self._span[site], H).reshape(-1, 1), base)

    @property
    def n_features(self):
        return self.X.shape[1]

    def flat(self, idx):
        """Goc nhin cho RF -- giong SiteData.flat."""
        return self.X[idx]


# T26: 4 che do (pilot_8site/data_v2/PROVENANCE.md), 2 tram moi che do
REGIMES = {"Inland": ["A", "E"], "Coastal": ["B", "F"], "Complex": ["C", "G"], "Offshore": ["D", "H"]}
PARTNER = {s: [x for x in p if x != s][0] for p in REGIMES.values() for s in p}


def match_drop(site_list):
    """T26 C2: q(t) = tram nguon bi bo them (khac che do) -> nguon con 6 nhu C1. Mot lan rut duy nhat,
    rng 26 dung chung theo thu tu A..H (hop dong T26 v2, R4: khong rut lai)."""
    rng = np.random.default_rng(26)
    return {t: str(rng.choice(sorted(x for x in site_list if x not in (t, PARTNER[t])))) for t in sorted(site_list)}


def check_pools(pool, plan):
    """T26: kiem tra tap nguon tung fold (assert). plan = list (st, fold, nguon, dich)."""
    q = match_drop(list("ABCDEFGH"))
    for _, fold, tr, te in plan:
        assert len(tr) == 6 and len(set(tr)) == 6 and not set(tr) & set(te), (fold, tr, te)
        for t in te:
            if pool == "loro":                       # C1: ca cap che do nam ngoai nguon
                assert PARTNER[t] in te and PARTNER[t] not in tr
            else:                                    # C2: giu ban cung che do, bo q(t)
                assert te == [t] == [fold] and PARTNER[t] in tr and q[t] not in tr and q[t] not in (t, PARTNER[t])
    assert sorted(t for *_, te in plan for t in te) == list("ABCDEFGH")    # moi tram dich dung 1 lan


def folds(site_list, pool="loso"):
    if pool == "loso":                               # mac dinh: global + LOSO nhu truoc
        yield "global", "ALL", site_list, site_list
        for s in site_list:
            yield "loso", s, [x for x in site_list if x != s], [s]
        return
    assert sorted(site_list) == list("ABCDEFGH"), "--pool loro/match can du 8 tram"
    if pool == "loro":                               # C1: 4 fold, bo ca che do
        plan = [("loro", r, [x for x in site_list if x not in p], list(p)) for r, p in REGIMES.items()]
    else:                                            # C2: 8 fold, bo t va q(t)
        q = match_drop(site_list)
        assert q == dict(zip("ABCDEFGH", "HDEBDADF")), q   # ban do da chot trong hop dong T26
        plan = [("match", t, [x for x in site_list if x not in (t, q[t])], [t]) for t in site_list]
    check_pools(pool, plan)
    yield from plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="Mamba")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--data-dir", default=None, help="mac dinh theo loai tram (04.load_site)")
    ap.add_argument("--out", default=None, help="mac dinh loso.csv trong thu muc ket qua cua loai tram")
    ap.add_argument("--device", default=None)
    ap.add_argument("--max-batches", type=int, default=0)
    ap.add_argument("--tuned", default=None,
                    help="cung cau hinh voi E1 (hop #2: ban cu chay lr mac dinh)")
    ap.add_argument("--delta", action="store_true", help="hoc y(t+h) - v(t) (hop #3); thiet ke lai: v = cong suat")
    ap.add_argument("--sites", default="A,B,C,D", help="tram tham gia global/LOSO")
    ap.add_argument("--features", default="all", choices=["all", "wind", "relative"], help="E7")
    ap.add_argument("--pool", default="loso", choices=["loso", "loro", "match"],
                    help="T26: loso = global + LOSO (nhu truoc); loro = bo ca che do (C1); match = 6 nguon (C2)")
    args = ap.parse_args()

    site_list = [s.strip().upper() for s in args.sites.split(",")]
    models = [m.strip() for m in args.models.split(",")]
    redesign = dp.check_sites(site_list)
    res = dp.REDESIGN_RESULTS_DIR if redesign else RESULTS
    args.out = args.out or os.path.join(res, "loso.csv")
    tuned = bm.load_tuned(args.tuned or os.path.join(res, "tuned.json"), models, redesign)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    pdir = os.path.join(os.path.dirname(args.out), "preds_loso")
    mdir = os.path.join(os.path.dirname(args.out), "models_loso")
    os.makedirs(pdir, exist_ok=True)
    os.makedirs(mdir, exist_ok=True)
    sites = {s: dp.load_site(s, args.data_dir) for s in site_list}
    print("Cau hinh:", {m: tuned.get(m, "mac dinh") for m in models})

    done = set()
    if os.path.exists(args.out):
        prev = pd.read_csv(args.out)
        done = set(zip(prev.strategy, prev.fold, prev.model, prev.seed))

    plan = [(st, fold, tr, te, m, seed) for st, fold, tr, te in folds(site_list, args.pool)
            for m in models for seed in range(args.seeds)]
    pooled = {}
    for i, (st, fold, tr, te, name, seed) in enumerate(plan, 1):
        if args.delta:                               # ten rieng -> khong ghi de file ban muc tuyet doi
            st += "D"
        st += {"all": "", "wind": "W", "relative": "R"}[args.features]
        fst = st + ("8" if len(site_list) == 8 else "")  # hop M09: ten file 8 tram khong ghi de 4 tram; CSV giu st
        tag = "[{}/{}] {} fold={} {} seed={}".format(i, len(plan), st, fold, name, seed)
        if (st, fold, name, seed) in done:
            print(tag, "-> da co, bo qua")
            continue
        if fold not in pooled:                       # ghep 4 tram mot lan cho moi fold
            d = None                                 # giai phong fold truoc: 10 tram x 15 nam ~1 GB/fold
            pooled.clear()
            pooled[fold] = Pooled(sites, tr, te, delta=args.delta, features=args.features)
        d = pooled[fold]
        t0 = time.time()
        pt = os.path.join(mdir, "{}_{}_{}_{}.pt".format(fst, fold, name, seed))
        if name == "RF":                             # thiet ke lai: luu du doan val + 2019 de hieu chuan
            y_pred, info = bm.run_rf(d, seed, save_path=pt if redesign else None, **tuned.get(name, {}))
        else:
            y_pred, info = bm.run_nn(d, seed, name, epochs=args.epochs, patience=args.patience,
                                     batch_size=args.batch_size, device=args.device,
                                     max_batches=args.max_batches,
                                     save_path=pt,
                                     **tuned.get(name, {}))
        rows = []
        for s in te:
            sel = d.test_site == s
            m = dp.metrics(d.y_raw[d.idx_test][sel], y_pred[sel], d.horizons)
            np.savez_compressed(os.path.join(pdir, "{}_{}_{}_{}.npz".format(fst, s, name, seed)),
                                y_pred=y_pred[sel].astype(np.float32))
            for h, r in m.iterrows():
                rows.append(dict(strategy=st, fold=fold, test_site=s, model=name, seed=seed,
                                 horizon=h, **r.to_dict(), **info))
        out = pd.DataFrame(rows)
        print("{}  {:.0f}s  ep={}  |  {}".format(
            tag, time.time() - t0, info["best_epoch"],
            "  ".join("{}:{} RMSE={:.4f}".format(r.test_site, r.horizon, r.RMSE)
                      for r in out.itertuples() if r.horizon == "1h")), flush=True)
        out.to_csv(args.out, mode="a" if os.path.exists(args.out) else "w",
                   header=not os.path.exists(args.out), index=False)

    print("\nGhi vao", args.out)


def _fake_site(folder, site, lo, hi, seed):
    """File tram thiet ke lai tong hop (31 cot, so ngau nhien) du bon tap: 2017-11 -> 2020-02."""
    t = pd.date_range("2017-11-01 07:00", "2020-02-29 23:45", freq="15min")
    cols = [dp.TARGET, "air_density"] + sorted(FEATURE_SETS["relative"] - {dp.TARGET, dp.POWER}) \
        + ["temperature", "pressure", "dP_0_200"]
    X = np.random.default_rng(seed).uniform(lo, hi, (len(t), len(cols))).astype(np.float32)
    X[:, 1] = 1.05 + X[:, 1] / 100
    np.savez(os.path.join(folder, site + "_15min.npz"), X=X, time=t.as_unit("ns").asi8, cols=np.array(cols))
    return X, cols


def _selftest():
    """07, 09, 12 tren tram thiet ke lai TONG HOP trong thu muc tam; khoa chi mo ben trong roi tra lai."""
    import contextlib
    import io
    import tempfile
    from sklearn.ensemble import RandomForestRegressor
    import torch
    tune = _load("tune", "12_tune.py")
    tune._load = lambda *_: bm                       # 12 nap ban 07/04 rieng -> dua ban dang mo khoa vao
    tune.grid = lambda name: [{"n_estimators": 3, "max_depth": 3}] if name == "RF" else [{"lr": 1e-3}]
    mods, keys = (dp, bm.dp), ("PREREG_COMMIT", "REDESIGN_DIR", "REDESIGN_RESULTS_DIR")     # 09 va 07: moi ban 04 mot khoa
    saved, argv = [[getattr(m, k) for k in keys] for m in mods], sys.argv

    def setall(key, value):
        for m in mods:
            setattr(m, key, value)

    def cli(mod_main, *a):
        sys.argv = ["x", "--seeds", "1", *a] if mod_main is not tune.main else ["x", *a]
        with contextlib.redirect_stdout(io.StringIO()):
            mod_main()

    def same(a, b):
        assert a.shape == b.shape and np.allclose(a, b, atol=1e-3), (a.shape, b.shape)

    small, sites3 = ["--epochs", "1", "--max-batches", "2", "--models", "DLinear,RF"], ["C1", "M1", "T1"]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            data, res = os.path.join(tmp, "data"), os.path.join(tmp, "res")
            os.makedirs(data)
            setall("PREREG_COMMIT", None)
            setall("REDESIGN_DIR", data)
            setall("REDESIGN_RESULTS_DIR", res)
            raw = {s: _fake_site(data, s, 3 + k, 8 + 2 * k, k) for k, s in enumerate(sites3)}
            cols = raw["C1"][1]

            # khoa dong: ca ba script dung truoc khi ghi gi; tron tram cung dung
            for f in (bm.main, main, tune.main):
                dp._raises(SystemExit, "pre-registration", lambda: cli(f, "--sites", "C1,M1"))
                dp._raises(SystemExit, "Khong tron", lambda: cli(f, "--sites", "A,C1"))
            assert not os.path.exists(res)

            # khoa dong: ghep fold duoc nhung 2019+ khong doc duoc; score=False chay tron ven -> khong doc hai tap do
            sites = {s: dp.load_site(s) for s in sites3}
            d = Pooled(sites, ["C1", "M1"], ["T1"], features="wind")
            assert d.n_features == 20 and len(d.horizons) == d.y.shape[1] == 17
            for f in (lambda: d.idx_test, lambda: d.idx_calib):
                dp._raises(RuntimeError, "pre-registration", f)
            for x in (sites["C1"], d):
                for y_pred, info in (bm.run_rf(x, 0, n_estimators=3, max_depth=3, score=False),
                                     bm.run_nn(x, 0, "DLinear", epochs=1, max_batches=2, score=False)):
                    assert y_pred is None and np.isfinite(info["val_best"]) and info["latency_ms"] > 0

            # thieu cot: Pooled dung nhu select_features
            sites["C1"].features = ["x" if f == "ws_80m" else f for f in sites["C1"].features]
            dp._raises(ValueError, "C1 thieu cot: ws_80m", lambda: Pooled({"C1": sites["C1"]}, ["C1"], ["C1"], features="wind"))

            # khoa mo: scaler fold = MinMax tren hang train tho cua hai tram nguon, ap cho ca tram dich
            setall("PREREG_COMMIT", "selftest")
            sites = {s: dp.load_site(s) for s in sites3}
            d = Pooled(sites, ["C1", "M1"], ["T1"], features="wind")
            N, n_tr, pw = len(d.X) // 3, dp.split_bounds(sites["C1"].time, "REDESIGN")[0], d.features.index(dp.POWER)
            w = [cols.index(f) for f in d.features if f != dp.POWER]
            sx = dp.MinMax().fit(np.vstack([raw[s][0][:n_tr, w] for s in ("C1", "M1")]))
            other = [i for i in range(20) if i != pw]
            for k, s in enumerate(sites3):
                assert np.abs(d.X[k * N:(k + 1) * N, other] - sx.transform(raw[s][0][:, w])).max() < 1e-6, s
                assert np.array_equal(d.X[k * N:(k + 1) * N, pw], sites[s].X[:, -1]), s      # cong suat giu 0-100
            assert np.array_equal(d.idx_calib, np.concatenate([sites[s].idx_calib + k * N for k, s in enumerate(sites3[:2])]))
            assert np.array_equal(d.idx_test, sites["T1"].idx_test + 2 * N) and set(d.test_site) == {"T1"}
            _fake_site(data, "T1", 0, 30, 9)         # doi du lieu tram dich: phan nguon phai y nguyen
            d2 = Pooled(dict(sites, T1=dp.load_site("T1")), ["C1", "M1"], ["T1"], features="wind")
            assert np.array_equal(d.X[:2 * N], d2.X[:2 * N]) and not np.array_equal(d.X[2 * N:], d2.X[2 * N:])
            assert d2.X[2 * N:2 * N + n_tr, other].max() > 1.5           # khong duoc fit lai tren tram dich
            del d2

            # du doan luu ra khop tung hang voi mo hinh; delta cong lai cong suat tai t (khong phai toc do gio)
            for delta in (False, True):
                d = Pooled(sites, ["C1", "M1"], ["T1"], delta=delta, features="wind")
                now = lambda i: d.X[i, pw][:, None] * 100 if delta else 0
                assert np.allclose(d.y[d.idx_train] * 100 + now(d.idx_train), d.y_raw[d.idx_train], atol=1e-3)
                d.idx_val, d.idx_test, d._idx_calib = d.idx_val[::40], d.idx_test[:300], d.idx_calib[::40]
                d.scaler_y = d.scaler_at(d.idx_test)
                sets = {"val": d.idx_val, "calib": d.idx_calib}
                f = os.path.join(tmp, "nn.pt")
                y_pred, _ = bm.run_nn(d, 0, "DLinear", epochs=1, max_batches=2, save_path=f)
                net = bm._load("mo", "06_models.py").build("DLinear", 20, 17)
                net.load_state_dict(torch.load(f))
                net.eval()
                pred = lambda i: net(torch.from_numpy(d.X[i[:, None] + np.arange(-95, 1)])).detach().numpy() * 100 + now(i)
                same(y_pred, pred(d.idx_test))
                for k, i in sets.items():
                    same(np.load(f[:-3] + "_" + k + ".npz")["y_pred"], pred(i))
                y_pred, _ = bm.run_rf(d, 0, n_estimators=3, max_depth=3, save_path=f)
                rf = RandomForestRegressor(n_estimators=3, max_depth=3, min_samples_split=5, min_samples_leaf=2,
                                           max_features="sqrt", random_state=0).fit(d.X[d.idx_train], d.y[d.idx_train])
                same(y_pred, rf.predict(d.X[d.idx_test]) * 100 + now(d.idx_test))
                for k, i in sets.items():
                    same(np.load(f[:-3] + "_" + k + ".npz")["y_pred"], rf.predict(d.X[i]) * 100 + now(i))

            # main: thieu tuned.json / thieu muc thi dung; 12 khong doc 2019+ ke ca khi khoa mo; 07 va 09 ra 17 horizon
            dp._raises(SystemExit, "thieu cau hinh cua: DLinear, RF", lambda: cli(bm.main, "--sites", "C1", *small))
            dp._raises(SystemExit, "thieu cau hinh cua: DLinear, RF", lambda: cli(main, "--sites", "C1,M1", *small))
            props = bm.dp.SiteData.idx_test, bm.dp.SiteData.idx_calib

            def boom(_):
                raise AssertionError("12 doc 2019+")
            bm.dp.SiteData.idx_test = bm.dp.SiteData.idx_calib = property(boom, props[0].fset)
            try:
                cli(tune.main, "--sites", "C1,M1", *small)
            finally:
                bm.dp.SiteData.idx_test, bm.dp.SiteData.idx_calib = props
            tuned = json.load(open(os.path.join(res, "tuned.json")))
            assert set(tuned) == {"DLinear", "RF"} and len(pd.read_csv(os.path.join(res, "tune.csv"))) == 4
            dp._raises(SystemExit, "thieu cau hinh cua: LSTM", lambda: cli(bm.main, "--sites", "C1", "--models", "LSTM,RF"))
            cli(bm.main, "--sites", "C1", *small)
            cli(main, "--sites", "C1,M1", "--features", "wind", "--models", "RF")     # NN tren Pooled: da kiem o tren
            labs = [lab for _, lab in dp.HORIZONS_REDESIGN]
            e1, lo = pd.read_csv(os.path.join(res, "runs.csv")), pd.read_csv(os.path.join(res, "loso.csv"))
            assert list(e1.horizon) == labs * 2 and list(lo.horizon) == labs * 4 and np.isfinite(lo.RMSE).all()
            n = {k: len(getattr(sites["C1"], "idx_" + k)) for k in ("test", "val", "calib")}
            for sub, name in (("", "C1_DLinear"), ("", "C1_RF"), ("_loso", "losoW_C1_RF")):
                f = lambda kind, end: np.load(os.path.join(res, kind + sub, "{}_0{}.npz".format(name, end)))["y_pred"].shape
                assert f("preds", "") == (n["test"], 17)
                assert f("models", "_val") == (n["val"], 17) and f("models", "_calib") == (n["calib"], 17)
    finally:
        sys.argv = argv
        for m, v in zip(mods, saved):
            for k, x in zip(keys, v):
                setattr(m, k, x)
    assert dp.PREREG_COMMIT is bm.dp.PREREG_COMMIT is saved[0][0]
    print("selftest OK: 07/09/12 tram thiet ke lai (khoa, score=False, 2019 hieu chuan, scaler nguon, 17 horizon)")


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else main()
