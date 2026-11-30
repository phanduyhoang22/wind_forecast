"""
T24 (hop M20): tham chieu zero-shot bang mo hinh nen tang chuoi thoi gian (TSFM), chi toc do gio.

  M1 (chinh) Chronos-Bolt-base (amazon/chronos-bolt-base, goi chronos-forecasting)
  M2 (phu) TTM r2: chua dung o pha A (chi them neu chay duoc tren Colab ma khong sua code)

Dau vao: chuoi don bien wind_speed tho (m/s, dung chuoi dich cua 04_data_pipeline.py), khong MinMax
(mo hinh tu chuan hoa ben trong). Context 512 buoc (chinh), 96 (= SEQ_LEN, do nhay, mo ta).
Goc du bao = dung idx_test cua 04 -> cung nhan voi persistence / LOSO. Context duoc lui ve truoc
dau tap test (chi qua khu, khong bao gio tuong lai). Du bao diem = trung vi (quantile 0.5);
horizon 4/12/24 buoc lay tu MOT lan goi nhieu buoc. Khong tinh chinh, khong fine-tune, khong dung nhan val/test.

    py scripts/30_tsfm.py                                       (Colab T4, 8 tram -> results/tsfm_loso8.csv)
    py scripts/30_tsfm.py --models chronos-t5-base              (T32, Colab T4, cung goc/context)
    py scripts/30_tsfm.py --selftest
    py scripts/30_tsfm.py --sites A --max-origins 300 --out <scratch>/t.csv   (chay thu CPU)
"""

import argparse
import importlib.util
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "results")
MODELS = {"chronos-bolt-base": "amazon/chronos-bolt-base",
          "chronos-t5-base": "amazon/chronos-t5-base"}
# T32 (M23): T5 ghim revision HF (api/models/amazon/chronos-t5-base, sha tra cuu 2026-11-30);
# Bolt giu nguyen cach nap cu (khong revision) de ket qua T24 khong doi
REVISIONS = {"chronos-t5-base": "ad294eaacead15db499b740ea4122266dd2a81a2"}
# T5 du bao bang lay mau (num_samples mac dinh cua goi), trung vi = quantile 0.5 cua cac mau.
# Seed 0 dat lai truoc MOI batch -> ket qua 1 batch chi phu thuoc noi dung batch (va kich thuoc),
# khong phu thuoc thu tu/so batch chay truoc. Lap lai chi dam bao tren cung thiet bi + phien ban torch;
# CPU vs GPU, hoac doi --batch, se cho mau khac.
SAMPLED = {"chronos-t5-base"}
SEED = 0


def _load(mod, path):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dp = _load("dp", "04_data_pipeline.py")
KS = [k for k, _ in dp.HORIZONS]


def ws_series(site, data_dir):
    """wind_speed tho (m/s, float32) dung nhu load_site() cua 04 dung de tao y_raw."""
    return dp._read_site(site, data_dir)[dp.TARGET].to_numpy(np.float32)


def contexts(ws, idx, c):
    """(len(idx), c): ws[t-c+1 .. t] voi moi goc t. Ket thuc DUNG tai t -> khong gia tri nao sau t."""
    assert idx.min() - c + 1 >= 0, "context vuot dau chuoi"
    return ws[idx[:, None] + np.arange(-c + 1, 1)[None, :]]


def y_true(ws, idx):
    """(len(idx), H): ws[t + k] -> phai bang y_raw[idx] cua 04 (nhan persistence)."""
    return np.stack([ws[idx + k] for k in KS], 1)


def forecast(predict, ws, idx, c, batch):
    """predict(ctx (b, c) float32, steps) -> (b, steps) m/s. Buoc k (1-based) = cot k-1."""
    out = np.empty((len(idx), len(KS)), np.float32)
    for i in range(0, len(idx), batch):
        p = predict(contexts(ws, idx[i:i + batch], c), dp.MAX_H)
        assert p.shape == (len(idx[i:i + batch]), dp.MAX_H), p.shape
        out[i:i + batch] = p[:, [k - 1 for k in KS]]
    return out


def chronos_predictor(name, device):
    import torch
    from chronos import BaseChronosPipeline
    kw = {"revision": REVISIONS[name]} if name in REVISIONS else {}
    pipe = BaseChronosPipeline.from_pretrained(MODELS[name], device_map=device, **kw)

    def predict(ctx, steps):
        if name in SAMPLED:
            torch.manual_seed(SEED)
        with torch.no_grad():
            q, _ = pipe.predict_quantiles(torch.from_numpy(ctx), prediction_length=steps, quantile_levels=[0.5])
        return q[..., 0].float().cpu().numpy()
    return predict


def run(args):
    if args.max_origins and os.path.abspath(args.out).startswith(os.path.abspath(RESULTS) + os.sep):
        sys.exit("chay thu (--max-origins) khong duoc ghi vao results/")
    import torch
    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    print("device:", device, flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    done = set()
    if os.path.exists(args.out):
        prev = pd.read_csv(args.out)
        done = set(zip(prev.model, prev.context, prev.site))
    ctxs = [int(c) for c in args.context.split(",")]
    for name in [m.strip() for m in args.models.split(",")]:
        predict = None
        for site in [s.strip().upper() for s in args.sites.split(",")]:
            d = ws = None
            for c in ctxs:
                tag = "{} context={} site={}".format(name, c, site)
                if (name, c, site) in done:
                    print(tag, "-> da co, bo qua")
                    continue
                if predict is None:
                    predict = chronos_predictor(name, device)
                if d is None:
                    d, ws = dp.load_site(site, args.data_dir), ws_series(site, args.data_dir)
                idx = d.idx_test[:args.max_origins] if args.max_origins else d.idx_test
                yt = d.y_raw[idx]
                assert np.array_equal(y_true(ws, idx), yt), "nhan lech persistence"
                t0 = time.time()
                p = forecast(predict, ws, idx, c, args.batch)
                sec = time.time() - t0
                pers = dp.persistence(d, idx).RMSE
                rows = [dict(model=name, context=c, site=site, horizon=h, RMSE=r.RMSE, MAE=r.MAE,
                             pers_RMSE=pers[h], skill=1 - r.RMSE / pers[h], n=len(idx), sec=sec)
                        for h, r in dp.metrics(yt, p).iterrows()]
                out = pd.DataFrame(rows)
                out.to_csv(args.out, mode="a" if os.path.exists(args.out) else "w",
                           header=not os.path.exists(args.out), index=False)
                print("{}  {:.0f}s  n={}  skill {}".format(tag, sec, len(idx), "  ".join(
                    "{}={:.3f}".format(r.horizon, r.skill) for r in out.itertuples())), flush=True)
    print("\nGhi vao", args.out)


def _selftest(data_dir):
    # (a) du lieu that: nhan tai moi goc test = nhan persistence() cua 04 (y_raw[idx_test]), lech 0
    worst, now_d = 0.0, 0.0
    for s in dp.SITES:
        d, ws = dp.load_site(s, data_dir), ws_series(s, data_dir)
        idx = d.idx_test
        worst = max(worst, float(np.max(np.abs(y_true(ws, idx) - d.y_raw[idx]))))
        assert not np.isnan(d.y_raw[idx]).any()
        contexts(ws, idx[:1], 512)            # context 512 cua goc dau tien con trong chuoi
        c = d.features.index(dp.TARGET)       # ws(t) cua persistence (MinMax nguoc) ~ ws[t] tho
        now_d = max(now_d, float(np.max(np.abs(d.scaler_y.inverse(d.X[idx, c].reshape(-1, 1)).ravel() - ws[idx]))))
    assert worst == 0.0, worst
    assert now_d < 1e-4, now_d
    # (b) khong nhin tuong lai: doi moi gia tri sau goc t thanh sentinel -> context khong doi, khong chua sentinel
    rng = np.random.default_rng(0)
    ws = rng.uniform(0, 20, 3000).astype(np.float32)
    idx = np.arange(600, 2900, 37)
    for c in (512, 96):
        ref = contexts(ws, idx, c)
        assert np.array_equal(ref[:, -1], ws[idx]) and ref.shape == (len(idx), c)
        assert np.array_equal(ref[:, 0], ws[idx - c + 1])
        for t in idx:
            w2 = ws.copy()
            w2[t + 1:] = 1e9
            cx = contexts(w2, np.array([t]), c)
            assert np.array_equal(cx[0], ref[idx == t][0]) and (cx < 1e9).all()

        def guard(ctx, steps):                 # bao ve: predictor thay sentinel -> sai
            assert (ctx < 1e9).all()
            return np.repeat(ctx[:, -1:], steps, 1)
        w2 = ws.copy()
        w2[idx[-1] + 1:] = 1e9
        forecast(guard, w2, idx, c, 7)
    # (c) chi so horizon: predictor gia out[:, s] = ws[t] + (s+1) -> buoc k doc dung cot k-1
    lin = np.arange(3000, dtype=np.float32)
    oracle = lambda ctx, steps: ctx[:, -1:] + np.arange(1, steps + 1, dtype=np.float32)[None, :]
    p = forecast(oracle, lin, idx, 512, 7)
    assert np.array_equal(p, y_true(lin, idx)) and np.array_equal(p, forecast(oracle, lin, idx, 512, 1000))
    tag = lambda ctx, steps: np.tile(np.arange(1000, 1000 + steps, dtype=np.float32), (len(ctx), 1))
    assert (forecast(tag, ws, idx, 96, 5) == np.array([999 + k for k in KS], np.float32)).all()
    # (d) T32: moi model ghim/lay mau deu co trong MODELS; sha day du 40 ky tu
    assert set(REVISIONS) <= set(MODELS) and SAMPLED <= set(MODELS)
    assert all(len(v) == 40 for v in REVISIONS.values())
    print("selftest 30: dat (y_true vs y_raw persistence: lech max {:.1f} m/s; ws(t) MinMax nguoc vs tho: {:.1e})"
          .format(worst, now_d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--models", default="chronos-bolt-base", help="T32: chronos-t5-base phai chon tuong minh")
    ap.add_argument("--sites", default=",".join(dp.SITES))
    ap.add_argument("--context", default="512,96", help="do dai context (buoc 15 phut), co dinh truoc khi cham")
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--device", default=None, help="mac dinh: cuda neu co, khong thi cpu")
    ap.add_argument("--data-dir", default=dp.DATA_DIR)
    ap.add_argument("--out", default=os.path.join(RESULTS, "tsfm_loso8.csv"))
    ap.add_argument("--max-origins", type=int, default=0, help="chay thu: chi N goc test dau tien")
    args = ap.parse_args()
    if args.selftest:
        _selftest(args.data_dir)
    else:
        run(args)


if __name__ == "__main__":
    main()
