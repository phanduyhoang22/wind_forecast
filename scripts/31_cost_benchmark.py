"""
T33 (M23 dieu kien 3, M24 F3): do chi phi CPU khop nhau -> quyet dinh F3 trong pilot_8site/docs/preregistration_m24.md.

Dem (Q2, D8): Mamba / Transformer = 1 lan chay nhieu dau ra cho ca 3 horizon (nhu 07_run_benchmark);
LightGBM = TONG 3 regressor theo horizon (--lag-step 4, cau hinh chot R39); Chronos = 1 lan chay
(context 512, 24 buoc). Mamba chinh = quet ca cua so 96 buoc (khop Transformer). Mamba-step (S-STEP)
chi mo ta, khong bao gio dung cho luat F3.

Cai dat {batch 1, 256} x {1, 4 luong}; latency/mau = median thoi gian batch / batch, median cua
>= 5 lan do sau khoi dong (timeit cua 15_latency: khoi dong max(3, n // 10) lan).
Moi (model, batch, luong) chay trong MOT tien trinh con rieng -> RSS dinh sach, so luong co dinh.
Trong so NN ngau nhien (latency khong phu thuoc gia tri, cong bo); dau vao = cua so val that tram A.
LightGBM: fit lai tram A seed 0 (train + val, early stopping tren val) -> so cay that; khong tinh diem test.

    py scripts/31_cost_benchmark.py --selftest
    py scripts/31_cost_benchmark.py                                  # pha B (Leader) -> pilot_8site/results/latency_tsfm.csv
    py scripts/31_cost_benchmark.py --repeats 1 --batches 1,8 --threads 1 --out <scratch>/l.csv   (chay thu)
"""

import argparse
import importlib.util
import inspect
import json
import os
import platform
import subprocess
import sys
import tempfile
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(ROOT, "pilot_8site", "results")
OUT = os.path.join(RESULTS, "latency_tsfm.csv")
BATCHES, THREADS = (1, 256), (1, 4)              # 4 cai dat cua luat F3
MIN_REPEATS = 5
MAMBA = "Mamba"
F3 = {"F3.T": "Transformer", "F3.L": "LightGBM", "F3.C": "chronos-bolt-base"}
LGBM_CFG, LAG_STEP, LGBM_SITE, LGBM_SEED = (31, 0.03), 4, "A", 0     # R39: (num_leaves, lr) chot
CONTEXT = 512
# Bolt tiny/small chi mo ta; them vao MODELS cua ban 30 nap rieng o day (30_tsfm.py khong doi)
EXTRA_TSFM = {"chronos-bolt-tiny": "amazon/chronos-bolt-tiny", "chronos-bolt-small": "amazon/chronos-bolt-small"}
NN_COUNT = "1 multi-output pass (3 horizons)"
TSFM_COUNT = "1 pass, 24 steps (3 horizons)"
MODELS = {  # ten: (vai tro, cach dem)
    "Mamba": ("F3 primary (full-window scan)", NN_COUNT),
    "Mamba-step": ("S-STEP descriptive", "1 recurrent step per call (3 horizons)"),
    "Transformer": ("F3.T comparator", NN_COUNT),
    "LightGBM": ("F3.L comparator", "sum of 3 per-horizon regressors"),
    "chronos-bolt-base": ("F3.C comparator", TSFM_COUNT),
    "chronos-bolt-tiny": ("descriptive", TSFM_COUNT),
    "chronos-bolt-small": ("descriptive", TSFM_COUNT),
    "chronos-t5-base": ("descriptive", "1 predict call, 24 autoregressive steps x package-default samples (3 horizons)"),
}
RSS_METHOD = "child process per setting; peak = psutil peak_wset (Windows) / ru_maxrss (Linux)"


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- tien trinh con: 1 cai dat

def peak_rss_mb():
    import psutil
    mi = psutil.Process().memory_info()
    if hasattr(mi, "peak_wset"):
        return mi.peak_wset / 2 ** 20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def child(spec):
    """Do 1 (model, batch, luong); ghi ket qua JSON vao spec['result']."""
    import psutil
    import torch
    lat = _load("lat", "15_latency.py")
    torch.set_num_threads(spec["threads"])
    torch.manual_seed(0)
    rss0 = psutil.Process().memory_info().rss / 2 ** 20
    name, b, n, tmp = spec["model"], spec["batch"], spec["repeats"], spec["tmp"]
    out = dict(rss_base_mb=rss0)
    if name in ("Mamba", "Transformer", "Mamba-step"):
        mo = _load("mo", "06_models.py")
        tuned = json.load(open(os.path.join(RESULTS, "tuned.json")))
        win = np.load(os.path.join(tmp, "win.npy"))[:b]                 # (b, 96, 31)
        arch = "Mamba" if name == "Mamba-step" else name
        m = mo.build(arch, win.shape[2], 3, **tuned.get(arch, {})).eval()
        out["params"] = mo.count_params(m)
        if name == "Mamba-step":
            st, xt = lat.MambaStep(m, b), torch.from_numpy(win[:, -1].copy())
            med, p95 = lat.timeit(lambda: st.step(xt), n)
        else:
            xb = torch.from_numpy(win)
            with torch.no_grad():
                med, p95 = lat.timeit(lambda: m(xb), n)
    elif name == "LightGBM":
        import lightgbm as lgb
        Xd = np.load(os.path.join(tmp, "lgbm_X.npy"))[:b]                # (b, 24*31)
        bst = [lgb.Booster(model_file=os.path.join(tmp, "lgbm_{}.txt".format(h))) for h in ("1h", "3h", "6h")]
        meds = []
        for h, bo in zip(("1h", "3h", "6h"), bst):
            mh, _ = lat.timeit(lambda bo=bo: bo.predict(Xd, num_threads=spec["threads"]), n)
            out["ms_" + h] = mh
            meds.append(mh)
        med, p95 = float(sum(meds)), np.nan        # dem Q2: tong 3 regressor (tong median tung cai)
        out.update(lgbm_size(bst))
    else:
        tsfm = _load("tsfm", "30_tsfm.py")
        tsfm.MODELS.update(EXTRA_TSFM)
        predict = tsfm.chronos_predictor(name, "cpu")
        pipe = inspect.getclosurevars(predict).nonlocals["pipe"]
        out["params"] = sum(p.numel() for p in pipe.model.parameters())
        ctx = np.load(os.path.join(tmp, "ctx.npy"))[:b]                  # (b, 512) m/s tho
        med, p95 = lat.timeit(lambda: predict(ctx, tsfm.dp.MAX_H), n)
    out.update(ms_median=med, ms_p95=p95, ms_per_sample=med / b, warmup=max(3, n // 10),
               peak_rss_mb=peak_rss_mb(), torch=torch.__version__)
    with open(spec["result"], "w") as f:
        json.dump(out, f)


def lgbm_size(boosters):
    """Kich thuoc LightGBM (T35 QA-T35-02): tong so la qua 3 regressor + so byte ban tuan tu hoa."""
    leaves = sum(t["num_leaves"] for bo in boosters for t in bo.dump_model()["tree_info"])
    nbytes = sum(len(bo.model_to_string().encode()) for bo in boosters)
    return dict(lgbm_leaves=int(leaves), lgbm_bytes=int(nbytes),
                lgbm_trees="/".join(str(bo.num_trees()) for bo in boosters))


def spawn(spec, min_free_gb):
    """Chay child trong tien trinh rieng; RAM may con < min_free_gb -> giet, ghi 'ram_guard'."""
    import psutil
    p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--child", json.dumps(spec)])
    ps, seen, killed = psutil.Process(p.pid), 0.0, False
    while p.poll() is None:
        try:
            seen = max(seen, ps.memory_info().rss / 2 ** 20)
        except psutil.Error:
            pass
        if psutil.virtual_memory().available < min_free_gb * 2 ** 30:
            p.kill()
            killed = True
        time.sleep(1)
    if p.returncode == 0 and os.path.exists(spec["result"]):
        return dict(json.load(open(spec["result"])), status="ok")
    return dict(status="ram_guard" if killed else "failed rc={}".format(p.returncode), peak_rss_mb=seen)


# ---------------------------------------------------------------- tien trinh cha

def refit_lgbm(d, tmp):
    """Fit lai tram A seed 0 cau hinh R39 (train + val), luu 3 regressor vao tmp. Khong cham test."""
    lg = _load("lg", "29_lgbm.py")
    r39 = pd.read_csv(os.path.join(RESULTS, "lgbm_e1.csv"),
                      usecols=["stage", "site", "seed", "horizon", "num_leaves", "learning_rate", "lag_step", "best_iter"])
    r39 = r39[r39.stage == "final"]
    cfg = set(zip(r39.num_leaves, r39.learning_rate, r39.lag_step))
    assert cfg == {LGBM_CFG + (LAG_STEP,)}, "cau hinh chot R39 khac {}: {}".format(LGBM_CFG, cfg)
    ref = r39[(r39.site == LGBM_SITE) & (r39.seed == LGBM_SEED)].set_index("horizon").best_iter
    Xtr, Xva = lg.design(d.X, d.idx_train, LAG_STEP), lg.design(d.X, d.idx_val, LAG_STEP)
    Xchk = lg.design(d.X, d.idx_val[:256], LAG_STEP)
    iters = []
    for j, h in enumerate(lg.HORIZONS):
        t0 = time.time()
        b, _ = lg.fit(Xtr, d.y[d.idx_train, j], Xva, d.y[d.idx_val, j], *LGBM_CFG, LGBM_SEED)
        path = os.path.join(tmp, "lgbm_{}.txt".format(h))
        b.save_model(path, num_iteration=b.best_iteration)            # chi giu cay toi best_iter
        import lightgbm as lgb
        back = lgb.Booster(model_file=path)
        assert back.num_trees() == b.best_iteration
        assert np.allclose(back.predict(Xchk), b.predict(Xchk, num_iteration=b.best_iteration), atol=1e-9)
        iters.append(b.best_iteration)
        print("LightGBM {} fit {:.0f}s best_iter={} (R39: {})".format(h, time.time() - t0, b.best_iteration,
                                                                        ref.get(h)), flush=True)
    del Xtr, Xva
    return "/".join(map(str, iters)), "/".join(str(ref.get(h)) for h in lg.HORIZONS)


def prepare(tmp, nmax, need_lgbm):
    """Dau vao that tu tap VAL tram A (khong dung test): cua so NN, cua so phang LightGBM, context Chronos."""
    dp = _load("dp", "04_data_pipeline.py")
    tsfm = _load("tsfm", "30_tsfm.py")
    lg = _load("lg", "29_lgbm.py")
    d = dp.load_site(LGBM_SITE)
    idx = d.idx_val[:nmax]
    np.save(os.path.join(tmp, "win.npy"), d.windows(idx).astype(np.float32))
    np.save(os.path.join(tmp, "lgbm_X.npy"), lg.design(d.X, idx, LAG_STEP))
    np.save(os.path.join(tmp, "ctx.npy"), tsfm.contexts(tsfm.ws_series(LGBM_SITE, dp.DATA_DIR), idx, CONTEXT))
    return refit_lgbm(d, tmp) if need_lgbm else ("", "")


def meta():
    """Phien ban, CPU, commit, nguon dien -> cot cua moi dong."""
    import importlib.metadata as md
    import psutil
    v = lambda p: md.version(p) if importlib.util.find_spec(p.split("-")[0]) else ""
    cpu = platform.processor()
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
        cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    except (ImportError, OSError):
        pass
    git = lambda *a: subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True).stdout.strip()
    bat = psutil.sensors_battery()
    return dict(lightgbm=v("lightgbm"), chronos=v("chronos-forecasting"), cpu=cpu,
                commit=git("rev-parse", "--short", "HEAD") + ("+dirty" if git("status", "--porcelain") else ""),
                ac_power="unknown" if bat is None else bool(bat.power_plugged),
                date=time.strftime("%Y-%m-%d %H:%M"))


def f3_verdict(df):
    """Luat F3 (preregistration 2.1 / 3.3): 'cheaper' chi khi latency_X / latency_Mamba >= 2 o CA 4 cai dat
    {batch 1, 256} x {1, 4 luong}. Thieu cai dat nao (loi / guard / chua do) -> 'incomplete', khong chon cau."""
    ok = df[df.status == "ok"]
    assert not ok.duplicated(["model", "batch", "threads"]).any(), "trung (model, batch, threads)"
    lat = ok.set_index(["model", "batch", "threads"]).ms_per_sample
    rows = []
    for cid, X in F3.items():
        r = np.array([lat[(X, b, t)] / lat[(MAMBA, b, t)] if (X, b, t) in lat.index and (MAMBA, b, t) in lat.index
                      else np.nan for b in BATCHES for t in THREADS])
        verdict = "incomplete" if np.isnan(r).any() else ("cheaper" if (r >= 2).all() else "not cheaper")
        rows.append(dict(claim=cid, comparator=X, verdict=verdict, rmin=np.nanmin(r) if (~np.isnan(r)).any() else np.nan,
                         rmax=np.nanmax(r) if (~np.isnan(r)).any() else np.nan, n_settings=int((~np.isnan(r)).sum())))
    return pd.DataFrame(rows)


def finish(df):
    """Them ty le so voi Mamba (cung cai dat, chi comparator) va ket luan F3 vao tung dong."""
    lat = df[(df.model == MAMBA) & (df.status == "ok")].set_index(["batch", "threads"]).ms_per_sample
    cmp_ = ~df.model.isin([MAMBA, "Mamba-step"])
    df["ratio_vs_mamba"] = [r.ms_per_sample / lat[(r.batch, r.threads)] if c and (r.batch, r.threads) in lat.index
                            else np.nan for c, r in zip(cmp_, df.itertuples())]
    v = f3_verdict(df)
    claim = {x: c for c, x in F3.items()}
    df["f3_claim"] = df.model.map(claim).fillna("")
    df["f3_verdict"] = df.model.map(dict(zip(v.comparator, v.verdict))).fillna("")
    return df, v


def run(args):
    out = os.path.abspath(args.out)
    if args.repeats < MIN_REPEATS and out.startswith(os.path.abspath(RESULTS) + os.sep):
        sys.exit("< {} lan do: khong duoc ghi vao pilot_8site/results/ (chay thu -> --out ngoai repo)".format(MIN_REPEATS))
    models = [m.strip() for m in args.models.split(",")]
    bad = set(models) - set(MODELS)
    if bad:
        sys.exit("model la: {}".format(sorted(bad)))
    batches = [int(x) for x in args.batches.split(",")]
    threads = [int(x) for x in args.threads.split(",")]
    tmp = tempfile.mkdtemp(prefix="t33_")
    t0 = time.time()
    iters, iters_r39 = prepare(tmp, max(batches), "LightGBM" in models)
    info = meta()
    rows = []
    for name in models:
        for t in threads:
            for b in batches:
                spec = dict(model=name, batch=b, threads=t, repeats=args.repeats, tmp=tmp,
                            result=os.path.join(tmp, "r_{}_{}_{}.json".format(name, b, t)))
                s = time.time()
                r = spawn(spec, args.min_free_gb)
                print("{:<19} batch={:<4} threads={}  {}  {:.4f} ms/mau  peak {:.0f} MB  ({:.0f}s)".format(
                    name, b, t, r["status"], r.get("ms_per_sample", np.nan), r.get("peak_rss_mb", np.nan),
                    time.time() - s), flush=True)
                rows.append(dict(model=name, role=MODELS[name][0], counting=MODELS[name][1], device="cpu",
                                 threads=t, batch=b, repeats=args.repeats, **r))
    df = pd.DataFrame(rows)
    for c in ("params", "peak_rss_mb", "ms_per_sample"):
        if c not in df:
            df[c] = np.nan
    lg_rows = df.model == "LightGBM"
    df["lgbm_best_iter"] = np.where(lg_rows, iters, "")
    df["lgbm_best_iter_r39"] = np.where(lg_rows, iters_r39, "")
    df["input"] = df.model.map(lambda m: "512 univariate m/s" if m.startswith("chronos") else
                               "24 lags x 31 (lag-step 4)" if m == "LightGBM" else
                               "1 step x 31" if m == "Mamba-step" else "96 x 31 window")
    df, v = finish(df.assign(rss_method=RSS_METHOD, **info))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    df.to_csv(out, index=False)
    print(df.pivot_table(index=["threads", "batch"], columns="model", values="ms_per_sample")
          .to_string(float_format=lambda x: "%.4f" % x))
    print("\nF3 (preregistration_m24 2.1 / 3.3), nrep = {}:".format(args.repeats))
    print(v.to_string(index=False, float_format=lambda x: "%.3f" % x))
    ok = df[df.status == "ok"]
    print("\nKich thuoc / RAM dinh (max qua cac cai dat):")
    print(ok.groupby("model").agg(params=("params", "max"), peak_rss_mb=("peak_rss_mb", "max"))
          .to_string(float_format=lambda x: "%.0f" % x))
    if "LightGBM" in models:
        lr = ok[ok.model == "LightGBM"].iloc[0] if (ok.model == "LightGBM").any() else None
        if lr is not None:
            print("LightGBM: tong la {:.0f} + {:.0f} byte, so cay {}".format(lr.lgbm_leaves, lr.lgbm_bytes, lr.lgbm_trees))
    print("\nGhi vao {}  ({:.0f} phut)".format(out, (time.time() - t0) / 60))


# ---------------------------------------------------------------- tu kiem tra

def _selftest():
    import lightgbm as lgb
    # 1) luat F3: >= 2 o ca 4 cai dat; dung bang 2 van dat; 1 cai dat < 2 -> khong; thieu -> incomplete
    def table(ratios, drop=None):
        rows = [dict(model=MAMBA, batch=b, threads=t, status="ok", ms_per_sample=1.0) for b in BATCHES for t in THREADS]
        for X, rr in ratios.items():
            rows += [dict(model=X, batch=b, threads=t, status="ok", ms_per_sample=r)
                     for (b, t), r in zip([(b, t) for b in BATCHES for t in THREADS], rr)]
        rows.append(dict(model="Mamba-step", batch=1, threads=1, status="ok", ms_per_sample=0.01))
        df = pd.DataFrame(rows)
        if drop:
            df.loc[(df.model == drop[0]) & (df.batch == drop[1]) & (df.threads == drop[2]), "status"] = "ram_guard"
        return df
    v = f3_verdict(table({"Transformer": [2, 3, 4, 5], "LightGBM": [2, 2, 2, 1.999], "chronos-bolt-base": [9] * 4},
                         drop=("chronos-bolt-base", 256, 4))).set_index("comparator")
    assert v.loc["Transformer"].verdict == "cheaper" and v.loc["Transformer"].rmin == 2 and v.loc["Transformer"].rmax == 5
    assert v.loc["LightGBM"].verdict == "not cheaper" and np.isclose(v.loc["LightGBM"].rmin, 1.999)
    assert v.loc["chronos-bolt-base"].verdict == "incomplete" and v.loc["chronos-bolt-base"].n_settings == 3
    # Mamba nhanh hon (latency Mamba thap) -> ty le > 1; mot cai dat Mamba hong -> moi comparator incomplete
    v = f3_verdict(table({"Transformer": [3] * 4}, drop=(MAMBA, 1, 1))).set_index("comparator")
    assert (v.verdict == "incomplete").all()
    # cai dat la (batch 8) khong thay the cai dat F3
    df = table({"Transformer": [3] * 4})
    df.loc[df.batch == 256, "batch"] = 8
    assert f3_verdict(df).set_index("comparator").loc["Transformer"].verdict == "incomplete"
    df, v = finish(table({"Transformer": [3] * 4, "LightGBM": [1] * 4}))
    assert np.allclose(df[df.model == "Transformer"].ratio_vs_mamba, 3)
    assert df[df.model.isin([MAMBA, "Mamba-step"])].ratio_vs_mamba.isna().all()
    assert set(df[df.model == "LightGBM"].f3_verdict) == {"not cheaper"} and set(df[df.model == MAMBA].f3_verdict) == {""}
    # 2) kich thuoc LightGBM = tong la qua cac regressor; byte = model_to_string
    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 6))
    bst = [lgb.train(dict(objective="regression", num_leaves=7, verbose=-1, seed=0),
                     lgb.Dataset(X, X[:, j] + rng.normal(scale=0.1, size=500)), 5 + j) for j in range(3)]
    s = lgbm_size(bst)
    df_ = pd.concat([bo.trees_to_dataframe() for bo in bst])
    assert s["lgbm_leaves"] == int(df_.node_index.str.contains("-L").sum()) and s["lgbm_trees"] == "5/6/7"
    assert s["lgbm_bytes"] == sum(len(bo.model_to_string()) for bo in bst)
    # 3) tien trinh con that, hinh nho, 1 lan do: Mamba + Mamba-step + Transformer + LightGBM
    tmp = tempfile.mkdtemp(prefix="t33_selftest_")
    np.save(os.path.join(tmp, "win.npy"), rng.normal(size=(2, 96, 31)).astype(np.float32))
    np.save(os.path.join(tmp, "lgbm_X.npy"), X[:2])
    for h, bo in zip(("1h", "3h", "6h"), bst):
        bo.save_model(os.path.join(tmp, "lgbm_{}.txt".format(h)))
    for name in ("Mamba", "Mamba-step", "Transformer", "LightGBM"):
        r = spawn(dict(model=name, batch=2, threads=1, repeats=1, tmp=tmp,
                       result=os.path.join(tmp, name + ".json")), min_free_gb=0.5)
        assert r["status"] == "ok" and r["ms_per_sample"] > 0 and r["peak_rss_mb"] >= r["rss_base_mb"] > 0, r
        assert np.isclose(r["ms_per_sample"], r["ms_median"] / 2)
        if name == "LightGBM":   # dem Q2: tong 3 regressor
            assert np.isclose(r["ms_median"], r["ms_1h"] + r["ms_3h"] + r["ms_6h"]) and r["lgbm_trees"] == "5/6/7"
        else:
            assert r["params"] > 0
        print("  con {}: {:.3f} ms/mau, dinh {:.0f} MB".format(name, r["ms_per_sample"], r["peak_rss_mb"]))
    # 4) tu choi ghi pilot_8site/results/ voi < 5 lan do (thoat truoc khi tai du lieu)
    for out in (OUT, os.path.join(RESULTS, "x.csv")):
        try:
            run(argparse.Namespace(out=out, repeats=MIN_REPEATS - 1, models="Mamba", batches="1", threads="1"))
        except SystemExit:
            pass
        else:
            raise AssertionError("ghi pilot_8site/results/ voi < 5 lan do ma khong dung")
    assert set(F3.values()) <= set(MODELS) and MAMBA in MODELS
    print("selftest 31: dat")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--child", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--batches", default=",".join(map(str, BATCHES)))
    ap.add_argument("--threads", default=",".join(map(str, THREADS)))
    ap.add_argument("--repeats", type=int, default=20, help=">= 5 de ghi vao pilot_8site/results/")
    ap.add_argument("--min-free-gb", type=float, default=1.0, help="RAM may con duoi muc nay -> giet tien trinh con")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    if args.child:
        child(json.loads(args.child))
    elif args.selftest:
        _selftest()
    else:
        run(args)


if __name__ == "__main__":
    main()
