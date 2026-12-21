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

Dung lai nguyen run_nn cua 07: lop Pooled gia lap giao dien SiteData.

    py scripts/09_global_loso.py --models Mamba,LSTM --seeds 3
    py scripts/09_global_loso.py --models Mamba --seeds 1 --epochs 1 --max-batches 3   # chay thu

T26 (doi chung mo ta, 8 tram, --features wind): --pool loro = 4 fold bo ca che do (C1, loroW8_*),
--pool match = 8 fold, 6 nguon: bo tram dich va q(t), giu ban cung che do (C2, matchW8_*).
    py scripts/09_global_loso.py --pool loro --sites A,B,C,D,E,F,G,H --models Mamba --seeds 3 --features wind --out <csv>
"""

import argparse
import importlib.util
import json
import os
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

    def __init__(self, sites, train_sites, test_sites, delta=False, features="all"):
        ds = {s: sites[s] for s in sites}
        order = list(ds)
        f0 = ds[order[0]].features
        assert all(ds[s].features == f0 for s in order), "dac trung cac tram khong cung thu tu"
        keep = [i for i, f in enumerate(f0) if f in FEATURE_SETS[features]] if features != "all" \
            else list(range(len(f0)))
        f0 = [f0[i] for i in keep]
        off, n = {}, 0
        for s in order:
            off[s] = n
            n += len(ds[s].X)
        self.X = np.vstack([ds[s].X[:, keep] for s in order])
        self.y = np.vstack([ds[s].y for s in order])
        self.y_raw = np.vstack([ds[s].y_raw for s in order])

        self.idx_train = np.concatenate([ds[s].idx_train + off[s] for s in train_sites])
        self.idx_val = np.concatenate([ds[s].idx_val + off[s] for s in train_sites])
        self.idx_test = np.concatenate([ds[s].idx_test + off[s] for s in test_sites])
        self.test_site = np.concatenate([[s] * len(ds[s].idx_test) for s in test_sites])

        H = len(dp.HORIZONS)
        lo = np.concatenate([np.full(len(ds[s].idx_test) * H, ds[s].scaler_y.lo[0]) for s in test_sites])
        sp = np.concatenate([np.full(len(ds[s].idx_test) * H, ds[s].scaler_y.span[0]) for s in test_sites])
        base = None
        if delta:
            # Hop #3: hoc y(t+h) - v(t). Cot wind_speed cua X va y cung thang (deu fit
            # tren ws[:n_tr] cua tram) -> hieu o thang chuan hoa; du doan 0 = persistence.
            ws = f0.index(dp.TARGET)
            self.y = self.y - self.X[:, ws:ws + 1]
            base = np.repeat(self.X[self.idx_test, ws], H).reshape(-1, 1).astype(np.float32)
        self.scaler_y = RowScaler(lo.reshape(-1, 1).astype(np.float32), sp.reshape(-1, 1).astype(np.float32), base)
        self.seq_len = dp.SEQ_LEN
        self.horizons = dp.HORIZONS
        self.features = f0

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
    ap.add_argument("--data-dir", default=dp.DATA_DIR)
    ap.add_argument("--out", default=os.path.join(RESULTS, "loso.csv"))
    ap.add_argument("--device", default=None)
    ap.add_argument("--max-batches", type=int, default=0)
    ap.add_argument("--tuned", default=os.path.join(RESULTS, "tuned.json"),
                    help="cung cau hinh voi E1 (hop #2: ban cu chay lr mac dinh)")
    ap.add_argument("--delta", action="store_true", help="hoc y(t+h) - v(t) (hop #3)")
    ap.add_argument("--sites", default="A,B,C,D", help="tram tham gia global/LOSO")
    ap.add_argument("--features", default="all", choices=["all", "wind", "relative"], help="E7")
    ap.add_argument("--pool", default="loso", choices=["loso", "loro", "match"],
                    help="T26: loso = global + LOSO (nhu truoc); loro = bo ca che do (C1); match = 6 nguon (C2)")
    args = ap.parse_args()

    tuned = json.load(open(args.tuned)) if os.path.exists(args.tuned) else {}
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    pdir = os.path.join(os.path.dirname(args.out), "preds_loso")
    mdir = os.path.join(os.path.dirname(args.out), "models_loso")
    os.makedirs(pdir, exist_ok=True)
    os.makedirs(mdir, exist_ok=True)
    site_list = [s.strip().upper() for s in args.sites.split(",")]
    sites = {s: dp.load_site(s, args.data_dir) for s in site_list}
    models = [m.strip() for m in args.models.split(",")]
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
            pooled[fold] = Pooled(sites, tr, te, delta=args.delta, features=args.features)
        d = pooled[fold]
        t0 = time.time()
        if name == "RF":
            y_pred, info = bm.run_rf(d, seed, **tuned.get(name, {}))
        else:
            y_pred, info = bm.run_nn(d, seed, name, epochs=args.epochs, patience=args.patience,
                                     batch_size=args.batch_size, device=args.device,
                                     max_batches=args.max_batches,
                                     save_path=os.path.join(mdir, "{}_{}_{}_{}.pt".format(fst, fold, name, seed)),
                                     **tuned.get(name, {}))
        rows = []
        for s in te:
            sel = d.test_site == s
            m = dp.metrics(d.y_raw[d.idx_test][sel], y_pred[sel])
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


if __name__ == "__main__":
    main()
