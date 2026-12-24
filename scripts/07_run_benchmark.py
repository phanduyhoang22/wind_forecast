"""
Vong lap benchmark: model x tram x seed -> pilot_8site/results/runs.csv

Moi ket qua trong bai phai di thang tu file nay ra bang, khong qua buoc chep
tay. Code cu chi `print` roi nguoi chep lai -- va do chinh la cho so lieu
trong ban thao lech khoi so lieu notebook thuc su sinh ra.

Chay local (nhe, de thu):
    py scripts/07_run_benchmark.py --sites A --models Mamba --seeds 1 --epochs 2

Chay day du tren Colab:
    py scripts/07_run_benchmark.py --seeds 5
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
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(ROOT, "pilot_8site", "results")


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dp = _load("dp", "04_data_pipeline.py")


def load_tuned(path, models, redesign):
    """Cau hinh chot. Pilot: thieu -> mac dinh (nhu cu). Thiet ke lai: thieu thi dung, khong am tham dung mac dinh."""
    tuned = json.load(open(path)) if os.path.exists(path) else {}
    missing = [m for m in models if m not in tuned]
    if redesign and missing:
        sys.exit("{} thieu cau hinh cua: {} (chay 12_tune.py truoc)".format(path, ", ".join(missing)))
    return tuned


def _save_split(d, save_path, split, idx, p):
    """Du doan (thang chuan hoa) tren idx -> <ten>_<split>.npz, don vi cua dich. Pooled: scaler theo tung hang."""
    sy = d.scaler_at(idx) if hasattr(d, "scaler_at") else d.scaler_y
    np.savez_compressed(save_path[:-3] + "_{}.npz".format(split),
                        y_pred=sy.inverse(p.reshape(-1, 1)).reshape(p.shape))


# ----------------------------------------------------------------------------
# score=False (12_tune): khong doc idx_test/idx_calib, y_pred = None, do tre do tren val.

def run_rf(d, seed, n_estimators=500, max_depth=16, save_path=None, score=True, **_):
    from sklearn.ensemble import RandomForestRegressor

    # RF nhin dac trung tai buoc cuoi cua cua so -- CUNG bo chi so voi cac
    # model chuoi, nen cung tap test, khac voi code cu.
    Xtr, ytr = d.flat(d.idx_train), d.y[d.idx_train]
    Xte = d.flat(d.idx_test if score else d.idx_val)

    m = RandomForestRegressor(
        n_estimators=n_estimators, max_depth=max_depth, min_samples_split=5,
        min_samples_leaf=2, max_features="sqrt", random_state=seed, n_jobs=-1)

    t0 = time.time()
    m.fit(Xtr, ytr)
    train_s = time.time() - t0

    t0 = time.time()
    pred = m.predict(Xte)
    lat_ms = (time.time() - t0) / len(Xte) * 1000

    y_pred = d.scaler_y.inverse(pred.reshape(-1, 1)).reshape(pred.shape) if score else None
    n_params = int(sum(e.tree_.node_count for e in m.estimators_))
    pv = m.predict(d.flat(d.idx_val))
    val_best = float(np.mean((pv - d.y[d.idx_val]) ** 2))
    if save_path:                                    # 11_conformal hieu chinh tren val
        _save_split(d, save_path, "val", d.idx_val, pv)
        if score and len(d.idx_calib):               # 2019, chi thiet ke lai
            _save_split(d, save_path, "calib", d.idx_calib, m.predict(d.flat(d.idx_calib)))
    # latency_ms o day la thong luong / mau (n_jobs=-1), KHONG phai batch 1 -> dung 13_latency.py
    return y_pred, dict(train_s=train_s, latency_ms=lat_ms, params=n_params,
                        epochs=1, best_epoch=1, val_best=val_best)


def run_nn(d, seed, name, epochs=50, patience=10, batch_size=64, lr=1e-3,
           weight_decay=0.01, device=None, max_batches=0, save_path=None,
           warmup_epochs=1, init_state=None, sched_patience=3, score=True, **kw):
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, Dataset

    mo = _load("mo", "06_models.py")
    torch.manual_seed(seed)
    np.random.seed(seed)
    dev = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))

    X = torch.from_numpy(d.X)
    Y = torch.from_numpy(d.y)
    L = d.seq_len

    class W(Dataset):
        def __init__(self, idx):
            self.idx = torch.from_numpy(idx)

        def __len__(self):
            return len(self.idx)

        def __getitem__(self, i):
            t = int(self.idx[i])
            return X[t - L + 1: t + 1], Y[t]

    pin = dev.type == "cuda"
    tr = DataLoader(W(d.idx_train), batch_size=batch_size, shuffle=True,
                    drop_last=True, pin_memory=pin)
    va = DataLoader(W(d.idx_val), batch_size=256, shuffle=False, pin_memory=pin)
    te = DataLoader(W(d.idx_test), batch_size=256, shuffle=False, pin_memory=pin) if score else None

    model = mo.build(name, d.n_features, len(d.horizons), **kw)
    if init_state is not None:                       # E9 few-shot: khoi tao tu mo hinh LOSO
        model.load_state_dict(init_state)
    model = model.to(dev)
    if dev.type == "cuda" and mo._ss_cuda is None:
        # Selective scan la chuoi phep toan tung phan tu -> compile gop kernel, nhanh ~3.5x tren T4.
        # Khong doi toan hoc, khong doi state_dict; latency CPU van do tren ban eager.
        for blk in getattr(model, "layers", []):
            if hasattr(blk, "ssm"):
                blk.ssm = torch.compile(blk.ssm)
    opt = torch.optim.AdamW(mo.param_groups(model, weight_decay), lr=lr)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, "min", patience=sched_patience, factor=0.5)
    lossf = nn.MSELoss()

    # Mixed precision: cac lop tuyen tinh chay fp16, rieng selective scan van
    # o fp32 (xem MambaBlock._ssm_fp32). Tren T4 nhanh khoang 2x.
    amp = dev.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=amp)

    best, best_ep, wait, state = float("inf"), 0, 0, None
    hist, step = [], 0
    n_warm = warmup_epochs * (max_batches or len(tr))
    t0 = time.time()
    for ep in range(1, epochs + 1):
        ep_t0 = time.time()
        model.train()
        tl, tn = 0.0, 0
        for bi, (xb, yb) in enumerate(tr):
            if max_batches and bi >= max_batches:   # chi dung khi chay thu
                break
            if step < n_warm:                       # warmup tuyen tinh (hop #1)
                for g in opt.param_groups:
                    g["lr"] = lr * (step + 1) / n_warm
            step += 1
            xb, yb = xb.to(dev, non_blocking=True), yb.to(dev, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", enabled=amp):
                loss = lossf(model(xb), yb)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            tl += loss.item() * len(xb)
            tn += len(xb)

        model.eval()
        vl, n = 0.0, 0
        with torch.no_grad():
            for bi, (xb, yb) in enumerate(va):
                if max_batches and bi >= max_batches:
                    break
                xb, yb = xb.to(dev), yb.to(dev)
                with torch.amp.autocast("cuda", enabled=amp):
                    vl += lossf(model(xb), yb).item() * len(xb)
                n += len(xb)
        vl /= max(n, 1)
        sched.step(vl)
        hist.append(dict(epoch=ep, train=tl / max(tn, 1), val=vl, lr=opt.param_groups[0]["lr"]))

        if ep <= 3 or ep % 10 == 0:
            print("      ep {:02d}  train={:.5f}  val={:.5f}  {:.1f}s".format(
                ep, tl / max(tn, 1), vl, time.time() - ep_t0), flush=True)

        if vl < best - 1e-6:
            best, best_ep, wait = vl, ep, 0
            state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            wait += 1
            if wait >= patience:
                break
    train_s = time.time() - t0

    model.load_state_dict(state)
    model.eval()
    if save_path:                                   # 10_shap.py can trong so da train
        torch.save(state, save_path)
        pd.DataFrame(hist).to_csv(save_path[:-3] + "_hist.csv", index=False)

    # Do do tre tren CPU, batch 1 -- dieu kien trien khai bien
    cpu_model = mo.build(name, d.n_features, len(d.horizons), **kw)
    cpu_model.load_state_dict(state)
    cpu_model.eval()
    t_one = (d.idx_test if score else d.idx_val)[0]
    one = torch.from_numpy(d.X[t_one - L + 1: t_one + 1]).unsqueeze(0)
    with torch.no_grad():
        for _ in range(10):
            cpu_model(one)
        lat = []
        for _ in range(100):
            s = time.perf_counter()
            cpu_model(one)
            lat.append((time.perf_counter() - s) * 1000)

    def predict(loader):
        preds = []
        with torch.no_grad():
            for xb, _ in loader:
                with torch.amp.autocast("cuda", enabled=amp):
                    preds.append(model(xb.to(dev)).float().cpu().numpy())
        return np.vstack(preds)

    y_pred = None
    if score:
        p = predict(te)
        y_pred = d.scaler_y.inverse(p.reshape(-1, 1)).reshape(p.shape)

    calib = d.idx_calib if score else ()            # 2019, chi thiet ke lai (rong o pilot)
    if save_path and (len(calib) or hasattr(d.scaler_y, "lo") and np.ndim(d.scaler_y.lo) == 1):
        # Du doan tap val -> 11_conformal.py hieu chinh khoang du bao tren day
        _save_split(d, save_path, "val", d.idx_val, predict(va))
        if len(calib):
            _save_split(d, save_path, "calib", calib, predict(
                DataLoader(W(calib), batch_size=256, shuffle=False, pin_memory=pin)))

    return y_pred, dict(train_s=train_s, latency_ms=float(np.median(lat)),
                        params=mo.count_params(model), epochs=ep, best_epoch=best_ep,
                        val_best=best)


# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", default="A,B,C,D")
    ap.add_argument("--models", default="RF,LSTM,Transformer,Mamba,PatchTST,DLinear")
    ap.add_argument("--tuned", default=None,
                    help="cau hinh chot tu 12_tune.py (mac dinh tuned.json trong thu muc ket qua); "
                         "pilot: khong co file -> mac dinh; thiet ke lai: thieu -> dung")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--data-dir", default=None, help="mac dinh theo loai tram (04.load_site)")
    ap.add_argument("--out", default=None, help="mac dinh runs.csv trong thu muc ket qua cua loai tram")
    ap.add_argument("--features", default="all", choices=["all", "wind", "relative"],
                    help="E1-W (hop #6): luu vao models_<features>/, preds_<features>/")
    ap.add_argument("--device", default=None)
    ap.add_argument("--max-batches", type=int, default=0,
                    help="gioi han so batch/epoch -- CHI de chay thu, dat 0 khi chay that")
    args = ap.parse_args()

    sites = [s.strip().upper() for s in args.sites.split(",")]
    models = [m.strip() for m in args.models.split(",")]
    redesign = dp.check_sites(sites)
    res = dp.REDESIGN_RESULTS_DIR if redesign else RESULTS
    args.out = args.out or os.path.join(res, "runs.csv")
    tuned = load_tuned(args.tuned or os.path.join(res, "tuned.json"), models, redesign)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    sfx = "" if args.features == "all" else "_" + args.features
    mdir = os.path.join(os.path.dirname(args.out), "models" + sfx)
    os.makedirs(mdir, exist_ok=True)
    print("Cau hinh:", {m: tuned.get(m, "mac dinh") for m in models})

    done = set()
    if os.path.exists(args.out):                       # cho phep chay tiep
        prev = pd.read_csv(args.out)
        done = set(zip(prev.site, prev.model, prev.seed))
        print("Da co {} luot chay truoc, se bo qua.\n".format(len(done)))

    rows = []
    total = len(sites) * len(models) * args.seeds
    i = 0
    for site in sites:
        d = dp.select_features(dp.load_site(site, args.data_dir), args.features)
        for name in models:
            for seed in range(args.seeds):
                i += 1
                tag = "[{}/{}] {} {} seed={}".format(i, total, site, name, seed)
                if (site, name, seed) in done:
                    print(tag, "-> da co, bo qua")
                    continue
                t0 = time.time()
                if name == "RF":
                    y_pred, info = run_rf(d, seed, **tuned.get(name, {}),
                                          save_path=os.path.join(mdir, "{}_{}_{}.pt".format(site, name, seed)))
                else:
                    y_pred, info = run_nn(
                        d, seed, name, epochs=args.epochs, patience=args.patience,
                        batch_size=args.batch_size, device=args.device,
                        max_batches=args.max_batches,
                        save_path=os.path.join(mdir, "{}_{}_{}.pt".format(site, name, seed)),
                        **tuned.get(name, {}))
                m = dp.metrics(d.y_raw[d.idx_test], y_pred, d.horizons)

                # Luu du doan tung mau -> 08 can cho kiem dinh Diebold-Mariano
                pdir = os.path.join(os.path.dirname(args.out), "preds" + sfx)
                os.makedirs(pdir, exist_ok=True)
                np.savez_compressed(os.path.join(pdir, "{}_{}_{}.npz".format(site, name, seed)),
                                    y_pred=y_pred.astype(np.float32))

                for h, r in m.iterrows():
                    rows.append(dict(site=site, model=name, seed=seed, horizon=h,
                                     **r.to_dict(), **info))
                print("{}  {:.0f}s  ep={}  {:>8,}p  {:.2f}ms  |  {}".format(
                    tag, time.time() - t0, info["best_epoch"], info["params"],
                    info["latency_ms"],
                    "  ".join("{} RMSE={:.4f}".format(h, r.RMSE) for h, r in m.iterrows())))

                pd.DataFrame(rows).to_csv(
                    args.out, mode="a" if os.path.exists(args.out) else "w",
                    header=not os.path.exists(args.out), index=False)
                rows = []

    print("\nGhi vao {}".format(args.out))


if __name__ == "__main__":
    main()
