"""
T36 (dieu kien 4 cua M24): kiem dinh SHAP cua Mamba E1. Luat dong bang trong tasks/STATUS.md
(T36) TRUOC moi so lieu; cac hang so o dau file la luat do, KHONG duoc doi.

  --removal  (b) do trung thanh: voi moi tram, horizon: thay top-k dac trung (xep hang SHAP
             seed 0) bang trung binh train (khong gian da chuan hoa) tren ca cua so 96 buoc,
             do RMSE tang tren VAL (m/s) so voi N_RANDOM tap k ngau nhien tu cac dac trung
             con lai. Chi doc train (trung binh) va val; KHONG doc test. -> pilot_8site/results/shap_removal.csv
  --compare  (a) on dinh theo seed (Mamba seed 0/1/2) + (c) Mamba vs Transformer (chi mo ta),
             tu cac file shap_importance_*.csv -> pilot_8site/results/shap_stability.csv + dong ket luan
             + cau chu dong bang (can them shap_removal.csv day du).
  --selftest CPU, du lieu tong hop, < 2 phut.

SHAP seed 1, 2 va Transformer chay bang 10_shap.py KHONG sua. 10_shap rut cua so (va rseed tich
phan) theo --seed, nen de giu DUNG cua so cua seed 0 thi chay --seed 0 va tro --pattern toi trong
so seed khac; ten file ket thuc "_0" la seed rut cua so, seed trong so nam o tag (s1, s2):
    py scripts/10_shap.py --sites A,B,C,D,E,F,G,H --seed 0 --pattern "{site}_{model}_1.pt" --tag s1
    py scripts/10_shap.py --sites A,B,C,D,E,F,G,H --seed 0 --pattern "{site}_{model}_2.pt" --tag s2
    py scripts/10_shap.py --sites A,B,C,D,E,F,G,H --model Transformer
    py scripts/32_shap_validate.py --removal                          # -> pilot_8site/results/shap_removal.csv
    py scripts/32_shap_validate.py --compare                          # -> pilot_8site/results/shap_stability.csv
    py scripts/32_shap_validate.py --selftest
    # CPU mode (chay thu, chi ra thu muc nhap):
    py scripts/32_shap_validate.py --removal --sites A --max-windows 256 --out <scratch>/removal.csv
"""

import argparse
import importlib.util
import json
import os
import tempfile
import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "pilot_8site", "results")

# --- Luat dong bang T36 (Leader 2026-12-06), khong doi sau khi co so lieu ---
K_TOP = 5                  # (b) so dac trung bo theo xep hang SHAP
N_RANDOM = 20              # (b) so tap k ngau nhien tu cac dac trung con lai
RNG_SEED = 0               # (b) rng cho tap ngau nhien; tao lai cho moi (tram, horizon)
RANDOM_PCT = 95            # (b) trung thanh neu muc tang top-k > phan vi nay (nghiem ngat)
FAITHFUL_MIN_SITES = 6     # (b) trung thanh chung: >= 6/8 tram o MOI horizon
RANK_SEED = 0              # (b) xep hang va trong so Mamba seed 0
RHO_MIN = 0.80             # (a) trung vi Spearman rho (moi tram, horizon, cap seed) >= nguong
SAME_GROUP_MIN = 20        # (a) nhom dung dau giong nhau o ca 3 seed trong >= 20/24 (tram, horizon)
SEED_PAIRS = ((0, 1), (0, 2), (1, 2))
PASS_WORDING = ("SHAP feature rankings were stable across seeds (median rho = {x}) and faithful "
                "under feature removal ({y}/8 sites per horizon)")
# Cau FAIL dong bang cu (lech M26: do lien ca hai tieu chi du chi mot tieu chi truot):
# "SHAP rankings are reported descriptively; seed stability (median rho = {x}) and removal
#  faithfulness ({y}/8) did not meet the pre-set thresholds". Thay bang wording() theo tung tieu chi.

DEF_RANKING = os.path.join(RESULTS, "shap_importance_Mamba_{}.csv".format(RANK_SEED))
DEF_SEED_FILES = ",".join(os.path.join(RESULTS, "shap_importance_{}.csv".format(t))
                          for t in ("Mamba_0", "s1_Mamba_0", "s2_Mamba_0"))
DEF_TRANSFORMER = os.path.join(RESULTS, "shap_importance_Transformer_0.csv")
DEF_REMOVAL = os.path.join(RESULTS, "shap_removal.csv")
DEF_STABILITY = os.path.join(RESULTS, "shap_stability.csv")


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def spearman(a, b):
    from scipy.stats import spearmanr
    r = float(spearmanr(a, b)[0])
    check(np.isfinite(r), "Spearman rho khong xac dinh (vector hang so?)")
    return r


def read_importance(path, sites, labs):
    """Doc shap_importance_*.csv cua 10_shap; moi (tram, horizon) phai co cung mot bo dac trung."""
    if not os.path.exists(path):
        raise FileNotFoundError("thieu " + path)
    df = pd.read_csv(path)
    df = df[df.site.isin(sites)]
    check(not df.duplicated(["site", "horizon", "feature"]).any(), path + ": trung (site, horizon, feature)")
    cells = df.groupby(["site", "horizon"]).feature.apply(frozenset)
    want = {(s, h) for s in sites for h in labs}
    check(set(cells.index) == want, "{}: thieu (tram, horizon) {}".format(path, sorted(want - set(cells.index))))
    check(cells.nunique() == 1, path + ": bo dac trung khac nhau giua cac (tram, horizon)")
    return df.set_index(["site", "horizon", "feature"]).sort_index()


def top_group(cell):
    """Nhom dung dau = nhom (cot group, tu GROUPS cua 10_shap) co tong mean|SHAP| lon nhat,
    nhu bang nhom cua bai bao (tong share theo nhom)."""
    return cell.groupby("group").mean_abs_shap.sum().idxmax()


def top_features(imp, site, lab, k=K_TOP):
    cell = imp.loc[(site, lab)]
    return list(cell.sort_values("rank").index[:k])


# ----------------------------------------------------------------------------
# (b) feature removal tren val
# ----------------------------------------------------------------------------

def rmse_ms(d, p_scaled, idx, j):
    """RMSE (m/s) cua du doan da chuan hoa so voi y_raw tai idx, horizon j."""
    p = d.scaler_y.inverse(np.asarray(p_scaled, np.float64).reshape(-1, 1)).ravel()
    y = d.y_raw[idx, j].astype(np.float64)
    r = float(np.sqrt(np.mean((p - y) ** 2)))
    check(np.isfinite(r), "{}: RMSE NaN/inf".format(d.site))
    return r


def removal_site(model, d, imp, dev, batch=512, max_windows=0):
    """(b) cho mot tram. Chi dung idx_train (trung binh thay the) va idx_val (RMSE); idx_test khong
    bao gio duoc dung. Tra ve list dong: moi dong la mot lan bo k dac trung o mot horizon."""
    import torch

    labs = [l for _, l in d.horizons]
    idx = d.idx_val
    if max_windows and max_windows < len(idx):          # chay thu CPU: cach deu, tat dinh
        idx = idx[np.linspace(0, len(idx) - 1, max_windows).astype(np.int64)]
    # cua so val + nhan t+h deu nam truoc test (purged split cua 04) -> khong cham hang test
    check(idx[-1] + max(k for k, _ in d.horizons) < d.idx_test[0] - d.seq_len + 1,
          "{}: cua so val cham vao test".format(d.site))
    # trung binh tren cac hang ma cua so train phu (deu thuoc train), khong gian da chuan hoa
    mu = d.X[d.idx_train[0] - d.seq_len + 1: d.idx_train[-1] + 1].mean(0)
    feats = list(d.features)

    configs = []                                        # (kind, j, draw, cot bi thay)
    for j, lab in enumerate(labs):
        top = [feats.index(f) for f in top_features(imp, d.site, lab)]
        rest = [c for c in range(len(feats)) if c not in top]
        check(len(rest) >= K_TOP, "{}: qua it dac trung con lai".format(d.site))
        rng = np.random.default_rng(RNG_SEED)
        configs.append(("top", j, -1, top))
        configs += [("random", j, r, sorted(rng.choice(rest, K_TOP, replace=False).tolist()))
                    for r in range(N_RANDOM)]

    mu_t = torch.from_numpy(mu.astype(np.float32)).to(dev)
    base = np.empty((len(idx), len(labs)))
    out = np.empty((len(configs), len(idx)))
    with torch.no_grad():
        for i in range(0, len(idx), batch):
            xb = torch.from_numpy(d.windows(idx[i:i + batch])).to(dev)
            base[i:i + batch] = model(xb).float().cpu().numpy()
            for c, (_, j, _, cols) in enumerate(configs):
                xm = xb.clone()
                xm[:, :, cols] = mu_t[cols]                 # ca 96 buoc cua cua so
                out[c, i:i + batch] = model(xm)[:, j].float().cpu().numpy()

    rmse_base = [rmse_ms(d, base[:, j], idx, j) for j in range(len(labs))]
    rows = []
    for c, (kind, j, draw, cols) in enumerate(configs):
        r = rmse_ms(d, out[c], idx, j)
        rows.append(dict(site=d.site, horizon=labs[j], kind=kind, draw=draw,
                         features=";".join(feats[k] for k in cols), n_windows=len(idx),
                         rmse_base=rmse_base[j], rmse=r, increase=r - rmse_base[j]))
    return rows


def removal_cells(rem):
    """Moi (tram, horizon): muc tang top-k, phan vi RANDOM_PCT cua muc tang ngau nhien, trung thanh?"""
    rows = []
    for (site, lab), g in rem.groupby(["site", "horizon"]):
        top, rnd = g[g.kind == "top"].increase, g[g.kind == "random"].increase
        check(len(top) == 1 and len(rnd) == N_RANDOM,
              "{} {}: can 1 top + {} random, co {} + {}".format(site, lab, N_RANDOM, len(top), len(rnd)))
        p = float(np.percentile(rnd, RANDOM_PCT))
        rows.append(dict(site=site, horizon=lab, top_increase=float(top.iloc[0]),
                         p95_random=p, faithful=bool(top.iloc[0] > p)))
    return pd.DataFrame(rows)


def removal_verdict(rem, sites, labs):
    """y theo horizon (so tram trung thanh) va trung thanh chung (>= FAITHFUL_MIN_SITES o moi horizon).
    Chi ket luan khi du moi tram x horizon va day du cua so val."""
    cells = removal_cells(rem)
    complete = (len(cells) == len(sites) * len(labs) and set(cells.site) == set(sites)
                and set(cells.horizon) == set(labs))
    y = cells.groupby("horizon").faithful.sum().reindex(labs).fillna(0).astype(int)
    return cells, y, complete and bool((y >= FAITHFUL_MIN_SITES).all()), complete


def run_removal(sites, out, ranking=DEF_RANKING, models_dir=os.path.join(RESULTS, "models"),
                tuned=os.path.join(RESULTS, "tuned.json"), dev=None, batch=512, max_windows=0, data_dir=None):
    import torch

    dp, mo = _load("dp", "04_data_pipeline.py"), _load("mo", "06_models.py")
    check(sites and set(sites) <= set(dp.SITES), "tram khong hop le: {}".format(sites))
    partial = set(sites) != set(dp.SITES) or bool(max_windows)
    check(not (partial and os.path.abspath(out) == os.path.abspath(DEF_REMOVAL)),
          "chay mot phan (--sites/--max-windows) khong duoc ghi {}, chon --out khac".format(DEF_REMOVAL))
    labs = [l for _, l in dp.HORIZONS]
    ckpts = {s: os.path.join(models_dir, "{}_Mamba_{}.pt".format(s, RANK_SEED)) for s in sites}
    missing = [p for p in [ranking, tuned] + list(ckpts.values()) if not os.path.exists(p)]
    if missing:
        raise FileNotFoundError("thieu {} file:\n  {}".format(len(missing), "\n  ".join(missing)))
    imp = read_importance(ranking, sites, labs)
    with open(tuned) as f:
        cfg = json.load(f).get("Mamba", {})
    dev = torch.device(dev or ("cuda" if torch.cuda.is_available() else "cpu"))

    rows = []
    for site in sites:
        d = dp.select_features(dp.load_site(site, data_dir or dp.DATA_DIR), "all")
        check(set(d.features) == set(imp.loc[(site, labs[0])].index), site + ": dac trung khac file xep hang")
        model = mo.build("Mamba", d.n_features, len(labs), **cfg)
        model.load_state_dict(torch.load(ckpts[site], map_location="cpu"))
        model.to(dev).eval()
        r = removal_site(model, d, imp, dev, batch, max_windows)
        rows += r
        c = removal_cells(pd.DataFrame(r))
        print("{}  n_val={}  ".format(site, r[0]["n_windows"]) + "  ".join(
            "{} top+{:.4f} p95 {:.4f} {}".format(x.horizon, x.top_increase, x.p95_random,
                                                 "faithful" if x.faithful else "no")
            for x in c.itertuples()), flush=True)
    rem = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    rem.to_csv(out, index=False)
    _, y, faithful, complete = removal_verdict(rem, list(dp.SITES), labs)
    print("Ghi {} ({} dong)".format(out, len(rem)))
    print("(b) so tram trung thanh: " + ", ".join("{} {}/8".format(h, v) for h, v in y.items())
          + ("  -> faithful overall = {}".format(faithful) if complete else "  -> chua du 8 tram, khong ket luan"))
    return rem


# ----------------------------------------------------------------------------
# (a) on dinh theo seed + (c) Mamba vs Transformer
# ----------------------------------------------------------------------------

def stability_rows(seed_imps, tr_imp, sites, labs):
    rows = []
    for site in sites:
        for lab in labs:
            cells = [imp.loc[(site, lab)] for imp in seed_imps]
            for a, b in SEED_PAIRS:
                ca, cb = cells[a], cells[b].loc[cells[a].index]
                rows.append(dict(site=site, horizon=lab, comparison="seed s{}-s{}".format(a, b),
                                 rho=spearman(ca.mean_abs_shap, cb.mean_abs_shap),
                                 top_group_a=top_group(ca), top_group_b=top_group(cb)))
            ct = tr_imp.loc[(site, lab)].loc[cells[0].index]
            rows.append(dict(site=site, horizon=lab, comparison="Mamba s0-Transformer s0",
                             rho=spearman(cells[0].mean_abs_shap, ct.mean_abs_shap),
                             top_group_a=top_group(cells[0]), top_group_b=top_group(ct)))
    return pd.DataFrame(rows)


def stability_verdict(stab, n_cells):
    """(a): trung vi rho qua moi (tram, horizon, cap) va so o co nhom dung dau giong nhau o ca 3 seed."""
    s = stab[stab.comparison.str.startswith("seed ")]
    check(len(s) == n_cells * len(SEED_PAIRS) and s.groupby(["site", "horizon"]).ngroups == n_cells,
          "(a) can {} o x {} cap, co {} dong".format(n_cells, len(SEED_PAIRS), len(s)))
    med = float(s.rho.median())
    same = int(s.assign(eq=s.top_group_a == s.top_group_b).groupby(["site", "horizon"]).eq.all().sum())
    return med, same, med >= RHO_MIN and same >= SAME_GROUP_MIN


def wording(med, same, n_cells, y, faithful, labs=("1h", "3h", "6h")):
    """Cau chu: PASS khi ca (a) va (b) dat; neu khong, cau M26 noi tung tieu chi dat/khong (khong do oan)."""
    x, ys = "{:.2f}".format(med), ", ".join(str(int(v)) for v in y)
    rho_ok, top_ok = med >= RHO_MIN, same >= SAME_GROUP_MIN
    if rho_ok and top_ok and faithful:
        return PASS_WORDING.format(x=x, y=ys)
    hs = ", ".join(labs)
    f = ("removal faithfulness met its pre-set threshold ({}/8 sites at {}; threshold >= {}/8)"
         if faithful else "removal faithfulness reached only {}/8 sites at {} (threshold >= {}/8 at every horizon)"
         ).format(ys, hs, FAITHFUL_MIN_SITES)
    r = "the median seed-pair Spearman rho was {}{} (threshold >= {:.2f})".format(
        "" if rho_ok else "only ", x, RHO_MIN)
    t = "the top-ranked feature group agreed across the three seeds in {}{}/{} site-horizon cases (threshold >= {}/{})".format(
        "" if top_ok else "only ", same, n_cells, SAME_GROUP_MIN, n_cells)
    parts = [(faithful, f), (rho_ok, r), (top_ok, t)]
    join = lambda c: c[0] if len(c) == 1 else ", ".join(c[:-1]) + " and " + c[-1]
    met, missed = [c for ok, c in parts if ok], [c for ok, c in parts if not ok]
    failed = [n for n, ok in (("seed stability", rho_ok and top_ok), ("removal faithfulness", faithful)) if not ok]
    body = (join(met) + ", but " if met else "") + join(missed)
    return "SHAP rankings are reported descriptively: {}, so {} did not meet the pre-set {}.".format(
        body, " and ".join(failed), "criterion" if len(failed) == 1 else "criteria")


def run_compare(seed_files, tr_file, removal_file, out, sites, labs):
    check(len(seed_files) == 3 and len(set(map(os.path.abspath, seed_files))) == 3,
          "can 3 file seed khac nhau: {}".format(seed_files))
    seed_imps = [read_importance(p, sites, labs) for p in seed_files]
    tr_imp = read_importance(tr_file, sites, labs)
    feats = set(seed_imps[0].loc[(sites[0], labs[0])].index)
    check(all(set(i.loc[(sites[0], labs[0])].index) == feats for i in seed_imps + [tr_imp]),
          "bo dac trung khac nhau giua cac file")
    stab = stability_rows(seed_imps, tr_imp, sites, labs)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    stab.to_csv(out, index=False)
    med, same, stable = stability_verdict(stab, len(sites) * len(labs))
    print("Ghi {} ({} dong)".format(out, len(stab)))
    print("(a) median rho = {:.3f} (nguong {}), nhom dung dau giong nhau {}/{} (nguong {}) -> stable = {}".format(
        med, RHO_MIN, same, len(sites) * len(labs), SAME_GROUP_MIN, stable))
    t = stab[~stab.comparison.str.startswith("seed ")]
    print("(c) Mamba vs Transformer, chi mo ta: median rho theo horizon " + ", ".join(
        "{} {:.3f}".format(h, t[t.horizon == h].rho.median()) for h in labs)
        + "; tong {:.3f} (n = {})".format(t.rho.median(), len(t)))
    if not os.path.exists(removal_file):
        print("(b) thieu {} -> chua chon duoc cau chu".format(removal_file))
        return stab, None
    _, y, faithful, complete = removal_verdict(pd.read_csv(removal_file), sites, labs)
    if not complete:
        print("(b) {} chua du {} tram x {} horizon -> chua chon duoc cau chu".format(removal_file, len(sites), len(labs)))
        return stab, None
    print("(b) so tram trung thanh: " + ", ".join("{} {}/8".format(h, v) for h, v in y.items())
          + " -> faithful = {}".format(faithful))
    w = wording(med, same, len(sites) * len(labs), y, faithful, labs)
    print("Cau chu (dong bang, y theo 1h, 3h, 6h): " + w)
    return stab, w


# ----------------------------------------------------------------------------

def _selftest():
    import torch

    dp = _load("dp", "04_data_pipeline.py")
    groups = _load("shap10", "10_shap.py").GROUPS
    labs = [l for _, l in dp.HORIZONS]
    sites = list(dp.SITES)

    def fails(exc, fn):
        try:
            fn()
        except exc as e:
            return str(e)
        raise AssertionError("phai bao loi {}".format(exc.__name__))

    # Spearman: dong nhat, dao nguoc, vi du tinh tay (d^2 = 0+0+1+1 -> 1 - 6*2/(4*15) = 0.8)
    assert np.isclose(spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1)
    assert np.isclose(spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1)
    assert np.isclose(spearman([1, 2, 3, 4], [1, 2, 4, 3]), 0.8)
    with warnings.catch_warnings():                                  # scipy canh bao vector hang so
        warnings.simplefilter("ignore")
        assert "khong xac dinh" in fails(ValueError, lambda: spearman([1, 1, 1], [1, 2, 3]))

    # Phan vi: 0..19 -> p95 = 18.05; bang dung p95 KHONG trung thanh (nghiem ngat >)
    assert np.isclose(np.percentile(np.arange(20), RANDOM_PCT), 18.05)

    def rem_frame(top_by_cell, rnd=np.arange(20.0)):
        rows = []
        for (s, h), t in top_by_cell.items():
            rows.append(dict(site=s, horizon=h, kind="top", draw=-1, increase=t))
            rows += [dict(site=s, horizon=h, kind="random", draw=r, increase=v) for r, v in enumerate(rnd)]
        return pd.DataFrame(rows)

    # 6/8 tram o moi horizon -> trung thanh; 5/8 o mot horizon -> khong; top = p95 -> khong
    good = {(s, h): (18.06 if i < 6 else 18.05) for i, s in enumerate(sites) for h in labs}
    cells, y, ok, complete = removal_verdict(rem_frame(good), sites, labs)
    assert complete and ok and list(y) == [6, 6, 6] and np.allclose(cells.p95_random, 18.05)
    bad = {**good, ("F", "3h"): 0.0}
    _, y, ok, _ = removal_verdict(rem_frame(bad), sites, labs)
    assert not ok and list(y) == [6, 5, 6]
    _, _, ok, complete = removal_verdict(rem_frame({k: v for k, v in good.items() if k[0] != "H"}), sites, labs)
    assert not complete and not ok
    assert "can 1 top" in fails(ValueError, lambda: removal_cells(rem_frame(good, np.arange(19.0))))

    # Removal tren tram tong hop: nhan = 0.6*x0 + 0.4*x1 tai buoc cuoi; hang test = NaN
    # -> neu code doc test, RMSE NaN va check bao loi
    n, F = 3000, 12
    rng = np.random.default_rng(1)
    X = rng.random((n, F)).astype(np.float32)
    tz = pd.date_range("2021-01-01", periods=n, freq="15min")
    n_tr, n_va = dp.split_bounds(tz, (tz[2100], tz[2550]))             # = 70% / 85% cua 3000 hang nhu truoc
    ys = 0.6 * X[:, 0] + 0.4 * X[:, 1]
    sy = dp.MinMax().fit(np.array([[2.0], [12.0]]))                    # 0..1 -> 2..12 m/s
    y_raw = np.repeat(sy.inverse(ys.reshape(-1, 1)), len(labs), axis=1).astype(np.float32)
    X[n_va:], y_raw[n_va:] = np.nan, np.nan
    feats = ["f{}".format(i) for i in range(F)]
    d = dp.SiteData("Z", X, None, y_raw, dp._valid_idx(0, n_tr), dp._valid_idx(n_tr, n_va),
                    dp._valid_idx(n_va, n), feats, sy, None)

    class Lin(torch.nn.Module):
        def forward(self, x):
            v = 0.6 * x[:, -1, 0] + 0.4 * x[:, -1, 1]
            return torch.stack([v] * len(labs), 1)

    def imp_frame(order):                                            # order[0] = hang 1
        return pd.DataFrame([dict(site="Z", horizon=h, feature=feats[f], rank=r + 1)
                             for h in labs for r, f in enumerate(order)]).set_index(
            ["site", "horizon", "feature"]).sort_index()

    cpu = torch.device("cpu")
    rem = pd.DataFrame(removal_site(Lin(), d, imp_frame(list(range(F))), cpu, batch=64))
    assert len(rem) == len(labs) * (1 + N_RANDOM) and (rem.n_windows == len(d.idx_val)).all()
    assert np.allclose(rem.rmse_base, 0, atol=1e-5)
    mu = X[:d.idx_train[-1] + 1].mean(0)
    want = np.sqrt(np.mean((10 * (0.6 * mu[0] + 0.4 * mu[1] - ys[d.idx_val].astype(np.float64))) ** 2))
    top = rem[rem.kind == "top"]
    assert (top.features == "f0;f1;f2;f3;f4").all() and np.allclose(top.rmse, want, rtol=1e-4)
    rnd = rem[rem.kind == "random"]
    sets = [set(s.split(";")) for s in rnd.features]
    assert all(len(s) == K_TOP and not s & {"f0", "f1", "f2", "f3", "f4"} for s in sets)
    assert np.allclose(rnd.increase, 0, atol=1e-5)                   # f5..f11 khong anh huong
    # rng tao lai moi horizon -> cung cac tap; tai lap giua hai lan chay
    per_h = [list(rnd[rnd.horizon == h].features) for h in labs]
    assert per_h[0] == per_h[1] == per_h[2] and len(set(per_h[0])) > 1
    again = pd.DataFrame(removal_site(Lin(), d, imp_frame(list(range(F))), cpu, batch=97))
    assert list(again.features) == list(rem.features) and np.allclose(again.rmse, rem.rmse)
    c = removal_cells(rem)
    assert c.faithful.all()
    # Xep hang sai (dac trung vo dung len dau) -> khong trung thanh
    c = removal_cells(pd.DataFrame(removal_site(Lin(), d, imp_frame(list(range(F))[::-1]), cpu)))
    assert not c.faithful.any() and (c.top_increase.abs() < 1e-5).all() and (c.p95_random > 0).all()
    # max_windows: cach deu trong val; doc test -> NaN -> bao loi
    small = pd.DataFrame(removal_site(Lin(), d, imp_frame(list(range(F))), cpu, max_windows=50))
    assert (small.n_windows == 50).all()
    assert "NaN" in fails(ValueError, lambda: rmse_ms(d, np.zeros(5), d.idx_test[:5], 0))
    # chay mot phan khong duoc ghi file ket qua mac dinh (bao loi truoc khi doc gi)
    assert "chay mot phan" in fails(ValueError, lambda: run_removal(["A"], DEF_REMOVAL))

    # (a) + (c) dau-cuoi tren file tong hop 8 tram x 3 horizon x 31 dac trung
    names = list(groups)
    base = {(s, h): np.random.default_rng(i).random(len(names)) for i, (s, h) in
            enumerate((s, h) for s in sites for h in labs)}

    def imp_csv(path, vals):
        rows = []
        for (s, h), v in vals.items():
            rk = (-v).argsort().argsort() + 1
            rows += [dict(site=s, horizon=h, feature=f, group=groups[f], mean_abs_shap=v[k], rank=int(rk[k]))
                     for k, f in enumerate(names)]
        pd.DataFrame(rows).to_csv(path, index=False)

    def flip(n_cells):                                               # doi nhom dung dau o n_cells o
        out = {k: v.copy() for k, v in base.items()}
        for k in list(out)[:n_cells]:
            g0 = top_group(pd.DataFrame(dict(group=[groups[f] for f in names], mean_abs_shap=out[k])))
            f = next(i for i, nm in enumerate(names) if groups[nm] != g0)
            out[k][f] = 100.0
        return out

    with tempfile.TemporaryDirectory() as tmp:
        p = {k: os.path.join(tmp, k + ".csv") for k in ("s0", "s1", "s2", "tr", "rem", "stab")}
        imp_csv(p["s0"], base)
        imp_csv(p["s1"], base)
        imp_csv(p["tr"], {k: -v for k, v in base.items()})          # nguoc hoan toan -> rho = -1
        go = lambda: run_compare([p["s0"], p["s1"], p["s2"]], p["tr"], p["rem"], p["stab"], sites, labs)

        imp_csv(p["s2"], flip(4))                                    # 20/24 giong -> van on dinh
        stab, w = go()
        assert w is None and len(stab) == 24 * 4
        med, same, stable = stability_verdict(stab, 24)
        assert same == 20 and stable and med > RHO_MIN
        assert np.allclose(stab[stab.comparison == "Mamba s0-Transformer s0"].rho, -1)
        assert np.allclose(stab[stab.comparison == "seed s0-s1"].rho, 1)
        imp_csv(p["s2"], flip(5))                                    # 19/24 -> khong on dinh
        med, same, stable = stability_verdict(go()[0], 24)
        assert same == 19 and not stable

        # nguong rho: 0.80 dat, 0.79 khong (>=)
        s = stab.copy()
        s.loc[s.comparison.str.startswith("seed "), "rho"] = RHO_MIN
        assert stability_verdict(s, 24)[2]
        s.loc[s.comparison.str.startswith("seed "), "rho"] = 0.79
        assert not stability_verdict(s, 24)[2]

        # cau chu: (a) va (b) dat -> PASS, con lai -> FAIL; removal mot phan -> khong chon cau
        imp_csv(p["s2"], flip(4))
        rem_frame(good).to_csv(p["rem"], index=False)
        w = go()[1]
        assert w.startswith("SHAP feature rankings were stable") and "6, 6, 6/8 sites" in w
        rem_frame(bad).to_csv(p["rem"], index=False)
        assert go()[1].startswith("SHAP rankings are reported descriptively")
        assert wording(0.9, 19, 24, [8, 8, 8], True).startswith("SHAP rankings are reported")
        # cau M26: chi nhom dung dau truot (so lieu chinh thuc T36)
        m26 = ("SHAP rankings are reported descriptively: removal faithfulness met its pre-set threshold "
               "(8, 7, 7/8 sites at 1h, 3h, 6h; threshold >= 6/8) and the median seed-pair Spearman rho was "
               "0.87 (threshold >= 0.80), but the top-ranked feature group agreed across the three seeds in "
               "only 4/24 site-horizon cases (threshold >= 20/24), so seed stability did not meet the "
               "pre-set criterion.")
        assert wording(0.871, 4, 24, [8, 7, 7], True) == m26
        # chi trung thanh truot: (a) noi dat, khong "stable"
        w = wording(0.9, 22, 24, [8, 5, 7], False)
        assert w.startswith("SHAP rankings are reported descriptively: the median seed-pair Spearman rho was 0.90")
        assert "only 22/24" not in w and "reached only 8, 5, 7/8" in w and "stable" not in w
        assert w.endswith("so removal faithfulness did not meet the pre-set criterion.")
        # chi rho truot
        w = wording(0.75, 22, 24, [8, 8, 8], True)
        assert "rho was only 0.75" in w and w.endswith("so seed stability did not meet the pre-set criterion.")
        # ca hai truot (ca 3 tieu chi truot -> khong co "but")
        w = wording(0.5, 4, 24, [5, 5, 5], False)
        assert ", but " not in w and w.endswith("so seed stability and removal faithfulness did not meet the pre-set criteria.")
        w = wording(0.9, 4, 24, [8, 5, 8], False)
        assert ", but the top-ranked" not in w and "rho was 0.90 (threshold >= 0.80), but " in w
        assert w.endswith("seed stability and removal faithfulness did not meet the pre-set criteria.")
        assert wording(0.9, 20, 24, [6, 6, 6], True).startswith("SHAP feature rankings were stable")
        rem_frame({k: v for k, v in good.items() if k[0] != "H"}).to_csv(p["rem"], index=False)
        assert go()[1] is None

        # dau vao sai -> bao loi
        assert "3 file seed" in fails(ValueError, lambda: run_compare(
            [p["s0"], p["s0"], p["s2"]], p["tr"], p["rem"], p["stab"], sites, labs))
        pd.read_csv(p["s1"]).query("site != 'C' or horizon != '6h'").to_csv(p["s1"], index=False)
        assert "thieu (tram, horizon)" in fails(ValueError, go)
        imp_csv(p["s1"], base)
        os.remove(p["tr"])
        assert "thieu" in fails(FileNotFoundError, go)
    print("selftest: dat")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--removal", action="store_true")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--sites", default="A,B,C,D,E,F,G,H", help="chi cho --removal")
    ap.add_argument("--max-windows", type=int, default=0, help="chay thu: so cua so val (0 = tat ca)")
    ap.add_argument("--batch", type=int, default=512)
    ap.add_argument("--device", default=None)
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--models-dir", default=os.path.join(RESULTS, "models"))
    ap.add_argument("--tuned", default=os.path.join(RESULTS, "tuned.json"))
    ap.add_argument("--ranking", default=DEF_RANKING, help="xep hang SHAP Mamba seed 0 cho (b)")
    ap.add_argument("--out", default=DEF_REMOVAL, help="CSV cua --removal")
    ap.add_argument("--seed-files", default=DEF_SEED_FILES, help="3 file importance Mamba seed 0,1,2")
    ap.add_argument("--transformer-file", default=DEF_TRANSFORMER)
    ap.add_argument("--removal-file", default=DEF_REMOVAL, help="CSV (b) doc boi --compare")
    ap.add_argument("--stability-out", default=DEF_STABILITY)
    args = ap.parse_args()

    if args.selftest:
        _selftest()
    elif args.removal:
        run_removal([s.strip().upper() for s in args.sites.split(",")], args.out, args.ranking,
                    args.models_dir, args.tuned, args.device, args.batch, args.max_windows, args.data_dir)
    elif args.compare:
        dp = _load("dp", "04_data_pipeline.py")
        run_compare(args.seed_files.split(","), args.transformer_file, args.removal_file,
                    args.stability_out, list(dp.SITES), [l for _, l in dp.HORIZONS])
    else:
        ap.error("chon --removal, --compare hoac --selftest")


if __name__ == "__main__":
    main()
