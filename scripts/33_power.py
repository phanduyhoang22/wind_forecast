"""
T26 (P, mo ta): doi sai so du bao toc do gio sang cong suat tuabin tham chieu IEA-3.4MW-130 (IEA Wind Task 37).

Duong cong: pilot_8site/docs/t26_power_curve.csv (nguon, ngay doc: pilot_8site/docs/t26_power_curve.md). Ap thang len toc do 100 m
(hub tuabin 110 m, KHONG hieu chinh do cao / mat do khong khi -- cong bo), noi suy tuyen tinh,
0 duoi cut-in va tren cut-out, cat tai cong suat dinh muc (nhieu so cua bang CCBlade > 3370 kW).
Chi dung du doan da luu, khong fit lai:
  persistence           y_hat(t+h) = v(t) (nhu 04.persistence)
  E1 Mamba, Transformer  pilot_8site/results/preds/<site>_<model>_<seed>.npz (31 dac trung, seed 0-4)
  LOSO Mamba-W           suy luan tu pilot_8site/results/models_loso/losoW8_<site>_Mamba_<seed>.pt qua 27_loso_scaler.py,
                         S1 (chinh) va S0 (phu); khong train
  LightGBM               khong co du doan luu (D7) -> khong co dong
Chi so: RMSE / MAE cong suat (% cong suat dinh muc) theo (site, horizon, model, seed); skill so voi persistence
(cung tap goc). Tong hop (R2): LOSO = seed trung vi (D3) + trung binh seed; E1 = trung binh seed.

    py scripts/33_power.py --selftest
    py scripts/33_power.py --sites A --max-batches 2 --random-init --out <scratch>/p.csv   (CPU 1 tram, chay thu)
    py scripts/33_power.py                                                                 (Colab T4 -> pilot_8site/results/t26_power.csv)
"""

import argparse
import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(ROOT, "pilot_8site", "results")
CURVE = os.path.join(ROOT, "pilot_8site", "docs", "t26_power_curve.csv")
RATED_KW, CUT_IN, CUT_OUT = 3370.0, 3.0, 25.0   # IEA-3.4-130-RWT.yaml: rated_power, cut_in/out_wind_speed
E1_SEEDS, LOSO_SEEDS = 5, 3
TOL = 1e-4                                      # LOSO S0/S1 phai tai lap R37 (pilot_8site/results/loso8_scaler.csv)


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sc = _load("sc", "27_loso_scaler.py")           # load_all, build_fold, predict_nn (S0/S1 nhu R37)
dp, bm = sc.dp, sc.bm
SITES, HORIZONS = sc.SITES, sc.HORIZONS


def load_curve(path=CURVE):
    c = pd.read_csv(path)
    assert (np.diff(c.wind_speed_ms) > 0).all() and c.wind_speed_ms.iloc[0] == CUT_IN and c.wind_speed_ms.iloc[-1] == CUT_OUT
    return c.wind_speed_ms.to_numpy(), c.power_kw.to_numpy()


def power(ws, curve):
    """kW: noi suy tuyen tinh, cat tai dinh muc, 0 ngoai [cut-in, cut-out]."""
    p = np.minimum(np.interp(ws, *curve), RATED_KW)
    return np.where((ws < CUT_IN) | (ws > CUT_OUT), 0.0, p)


def power_metrics(y_true, y_pred, curve):
    """(n, H) m/s -> RMSE/MAE cong suat (% dinh muc) + RMSE/MAE toc do (m/s) theo horizon."""
    e = (power(y_pred, curve) - power(y_true, curve)) / RATED_KW * 100
    m = dp.metrics(y_true, y_pred)
    return pd.DataFrame({"RMSE_pct": np.sqrt(np.mean(e ** 2, 0)), "MAE_pct": np.mean(np.abs(e), 0),
                         "RMSE_ms": m.RMSE.to_numpy(), "MAE_ms": m.MAE.to_numpy()},
                        index=pd.Index([h for _, h in dp.HORIZONS], name="horizon"))


def rows_for(site, setting, model, variant, seed, n, pm):
    return [dict(site=site, setting=setting, model=model, variant=variant, stat="seed", seed=seed, horizon=h, n=n,
                 **r.to_dict()) for h, r in pm.iterrows()]


def summarize(per):
    """R2: LOSO -> median_seed (D3) + mean_seeds; E1 -> mean_seeds; skill tinh lai tu chi so tong hop
    (mau so persistence co dinh -> skill cua trung vi/trung binh = trung vi/trung binh cua skill)."""
    out = []
    key = ["site", "setting", "model", "variant", "horizon", "n"]
    for setting, stats in (("E1", ["mean"]), ("LOSO-W", ["median", "mean"])):
        x = per[per.setting == setting]
        for st in stats:
            a = x.groupby(key, dropna=False)[["RMSE_pct", "MAE_pct", "RMSE_ms", "MAE_ms"]].agg(st).reset_index()
            a["stat"] = {"median": "median_seed", "mean": "mean_seeds"}[st]
            a["n_seeds"] = x.groupby(key, dropna=False).seed.nunique().to_numpy()
            out.append(a)
    return pd.concat(out, ignore_index=True)


def add_skill(tab):
    """skill = 1 - chi so / persistence (cung site, horizon, cong suat)."""
    p = tab[tab.setting == "persistence"].set_index(["site", "horizon"])
    for m in ("RMSE", "MAE"):
        ref = p[m + "_pct"].reindex(list(zip(tab.site, tab.horizon))).to_numpy()
        tab["skill_" + m] = 1 - tab[m + "_pct"] / ref
    return tab


def run(args):
    if (args.max_batches or args.random_init) and \
            os.path.abspath(args.out).startswith(os.path.abspath(RESULTS) + os.sep):
        sys.exit("chay thu (--max-batches/--random-init) khong duoc ghi vao pilot_8site/results/")
    if os.path.exists(args.out):
        sys.exit("DUNG: {} da co, khong ghi de".format(args.out))
    import torch
    curve = load_curve()
    cfg = json.load(open(os.path.join(RESULTS, "tuned.json")))["Mamba"]
    sites, raw = sc.load_all(args.data_dir)
    nmax = args.max_batches * 256
    r37 = pd.read_csv(os.path.join(RESULTS, "loso8_scaler.csv"))
    r37 = r37[(r37.model == "Mamba") & (r37.split == "test")].set_index(["fold", "seed", "variant", "horizon"]).RMSE
    rows = []
    for s in [x.strip().upper() for x in args.sites.split(",")]:
        d = sites[s]
        idx = d.idx_test[:nmax] if nmax else d.idx_test
        y = d.y_raw[idx]
        n = len(idx)
        now = d.scaler_y.inverse(d.X[idx, d.features.index(dp.TARGET)].reshape(-1, 1)).ravel()
        rows += rows_for(s, "persistence", "persistence", "", np.nan, n,
                         power_metrics(y, np.repeat(now[:, None], len(dp.HORIZONS), 1), curve))
        for name in [m.strip() for m in args.e1_models.split(",") if m.strip()]:
            for seed in range(E1_SEEDS):
                f = os.path.join(args.preds_dir, "{}_{}_{}.npz".format(s, name, seed))
                if not os.path.exists(f):
                    print("thieu", f)
                    continue
                p = np.load(f)["y_pred"]
                assert p.shape == (len(d.idx_test), len(dp.HORIZONS)), (f, p.shape)   # du doan E1 theo idx_test
                rows += rows_for(s, "E1", name, "", seed, n, power_metrics(y, p[:len(idx)], curve))
        fd = None
        for seed in range(LOSO_SEEDS):
            f = os.path.join(args.models_dir, "losoW8_{}_Mamba_{}.pt".format(s, seed))
            if not os.path.exists(f) and not args.random_init:
                print("thieu", f)
                continue
            if fd is None:                           # fold LOSO nhu 27 (S0, S1 cung chia batch voi R37)
                fd, meta, keys = sc.build_fold(s, sites, raw, nmax)
            if os.path.exists(f):
                state = torch.load(f, map_location="cpu")
            else:                                    # --random-init: chi de chay thu khi khong co checkpoint
                torch.manual_seed(seed)
                state = bm._load("mo", "06_models.py").build("Mamba", fd.n_features, len(dp.HORIZONS), **cfg).state_dict()
            pred = sc.predict_nn(fd, keys, state, cfg, args.device)
            for v in ("S1", "S0"):
                sel = fd.test_site == s + "|" + v
                assert np.array_equal(fd.y_raw[fd.idx_test[sel]], y)       # cung goc voi persistence
                pm = power_metrics(y, pred[sel], curve)
                rows += rows_for(s, "LOSO-W", "Mamba", v, seed, n, pm)
                if not nmax and not args.random_init:
                    diff = max(abs(pm.RMSE_ms[h] - r37[(s, seed, v, h)]) for h in HORIZONS)
                    if not diff <= TOL:
                        sys.exit("DUNG: LOSO {} seed {} {} khong tai lap R37 ({} > {})".format(s, seed, v, diff, TOL))
        print("{}: {} dong".format(s, len(rows)), flush=True)
    per = pd.DataFrame(rows)
    tab = add_skill(pd.concat([per, summarize(per)], ignore_index=True))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    tab.to_csv(args.out, index=False)
    show = tab[tab.stat.isin(["median_seed", "mean_seeds"]) | (tab.setting == "persistence")]
    print(show[["site", "setting", "model", "variant", "stat", "horizon", "RMSE_pct", "skill_RMSE"]].to_string(
        index=False, float_format=lambda x: "%.4g" % x))
    print("\nGhi vao", args.out)


def _selftest():
    np.seterr(divide="ignore", invalid="ignore")    # R2 cua y_true hang so (dp.metrics) chia 0; R2 khong dung o day
    curve = load_curve()
    assert len(curve[0]) == 50
    # gia tri tinh tay tu pilot_8site/docs/t26_power_curve.csv
    mid = 1193.6826991650053 + (7.0 - 6.9269042592927175) / (7.125222773587183 - 6.9269042592927175) \
        * (1299.1721023790926 - 1193.6826991650053)
    hand = {0.0: 0.0, 2.0: 0.0, 2.999: 0.0,                      # duoi cut-in
            3.0: 51.62032741107885,                              # dung cut-in = diem dau bang
            7.0: mid,                                            # giua duong cong (~1232.56 kW)
            12.0: RATED_KW, 15.0: RATED_KW, 25.0: RATED_KW,      # dinh muc (cat 3370.0000x -> 3370)
            25.01: 0.0, 30.0: 0.0}                               # tren cut-out
    got = power(np.array(list(hand)), curve)
    assert np.allclose(got, list(hand.values()), rtol=0, atol=1e-9), dict(zip(hand, got))
    assert abs(mid - 1232.5637) < 1e-3
    # chi so: dich o dinh muc, du doan duoi cut-in -> sai 100 %; dung -> 0
    yt = np.full((10, 3), 12.0)
    pm = power_metrics(yt, np.full((10, 3), 2.0), curve)
    assert np.allclose(pm.RMSE_pct, 100) and np.allclose(pm.MAE_pct, 100) and np.allclose(pm.RMSE_ms, 10)
    assert np.allclose(power_metrics(yt, yt + 1, curve).RMSE_pct, 0)          # 13 m/s van dinh muc
    e = np.array([[7.0, 3.0, 26.0]])
    pm = power_metrics(np.array([[12.0, 12.0, 12.0]]), e, curve)
    assert np.allclose(pm.RMSE_pct.to_numpy(), 100 * (RATED_KW - np.array([mid, 51.62032741107885, 0.0])) / RATED_KW)
    # tong hop R2 + skill
    per = []
    for setting, model, var, seeds in (("E1", "Mamba", "", 5), ("LOSO-W", "Mamba", "S1", 3)):
        for k in range(seeds):
            pm = pd.DataFrame({"RMSE_pct": [10.0 + k] * 3, "MAE_pct": [5.0 + 2 * k] * 3, "RMSE_ms": [1.0] * 3,
                               "MAE_ms": [1.0] * 3}, index=pd.Index(HORIZONS, name="horizon"))
            if k == 2 and setting == "LOSO-W":
                pm.RMSE_pct = 30.0                   # seed lech: trung vi != trung binh
            per += rows_for("A", setting, model, var, k, 100, pm)
    pm = pd.DataFrame({"RMSE_pct": [20.0] * 3, "MAE_pct": [10.0] * 3, "RMSE_ms": [1.0] * 3, "MAE_ms": [1.0] * 3},
                      index=pd.Index(HORIZONS, name="horizon"))
    per += rows_for("A", "persistence", "persistence", "", np.nan, 100, pm)
    per = pd.DataFrame(per)
    tab = add_skill(pd.concat([per, summarize(per)], ignore_index=True)).set_index(["setting", "stat", "horizon"])
    def one(*k):
        r = tab.loc[[k]]
        assert len(r) == 1, k
        return r.iloc[0]
    assert not tab.index.isin([("E1", "median_seed", "1h")]).any()            # E1: chi trung binh seed
    assert one("E1", "mean_seeds", "1h").RMSE_pct == 12.0 and one("E1", "mean_seeds", "1h").n_seeds == 5
    lo_med, lo_mean = one("LOSO-W", "median_seed", "1h"), one("LOSO-W", "mean_seeds", "1h")
    assert lo_med.RMSE_pct == 11.0 and lo_mean.RMSE_pct == 17.0 and lo_med.skill_RMSE == 1 - 11 / 20
    assert lo_med.MAE_pct == 7.0 and lo_med.skill_MAE == 1 - 7 / 10
    assert one("persistence", "seed", "6h").skill_RMSE == 0 and len(tab) == 3 * (5 + 3 + 1 + 1 + 2)
    print("selftest 33: dat")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--sites", default=",".join(SITES))
    ap.add_argument("--e1-models", default="Mamba,Transformer", help="du doan E1 31 dac trung (khong co LightGBM, D7)")
    ap.add_argument("--data-dir", default=dp.DATA_DIR)
    ap.add_argument("--preds-dir", default=os.path.join(RESULTS, "preds"))
    ap.add_argument("--models-dir", default=os.path.join(RESULTS, "models_loso"))
    ap.add_argument("--out", default=os.path.join(RESULTS, "t26_power.csv"))
    ap.add_argument("--device", default=None)
    ap.add_argument("--max-batches", type=int, default=0, help="chay thu: chi N*256 goc test dau moi tram")
    ap.add_argument("--random-init", action="store_true", help="chay thu: Mamba trong so ngau nhien neu thieu .pt")
    args = ap.parse_args()
    if args.selftest:
        _selftest()
    else:
        run(args)


if __name__ == "__main__":
    main()
