"""
Hop dong du lieu DUNG CHUNG cho ca 4 model.

Ly do ton tai: trong code cu, moi notebook tu doc du lieu, tu cat cua so,
tu chia tap. Ket qua la LSTM dung seq_len=24 con Mamba/Transformer dung 12;
Mamba bo cot wind_speed con hai model kia giu; RF khong cat cua so. Bon model
cham diem tren bon tap test khac nhau -> bang so sanh vo nghia.

File nay lam cho dieu do KHONG THE xay ra nua: moi model deu goi cung mot ham
va nhan ve cung mot bo chi so.

Chay truc tiep de in tom tat split + baseline persistence:
    py scripts/04_data_pipeline.py
"""

import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "pilot_8site", "data_v2")
RESULTS_DIR = os.path.join(ROOT, "pilot_8site", "results")

# --- Hop dong: moi con so duoi day ap dung cho CA BON model ---
SEQ_LEN = 96                       # 96 buoc x 15 phut = 24 gio nhin lai
HORIZONS = [(4, "1h"), (12, "3h"), (24, "6h")]
MAX_H = max(k for k, _ in HORIZONS)
LAG_24H = 96                       # do tre dai nhat trong dac trung (ws_lag_24h cua 03)
TARGET = "wind_speed"
# Chia tap theo NGAY (M27): moc = thoi diem dau tien cua tap ke tiep, gio dia phuong UTC+7.
# PILOT = dung ranh gioi ma phan so cu (0.70, 0.15) tao ra tren data_v2 (175,200 hang, 8 tram nhu nhau;
# int(N*0.70) = 122639 do lam tron float) -> cac run cu tai lap y het.
# REDESIGN = train 2007-2017, val 2018, 2019 hieu chuan, test khoa 2020-2021. Moc 07:00 = 00:00 UTC,
# trung cho noi thang cua WRF (M32) nen mot cho noi khong nam giua hai tap.
SPLIT_DATES = {
    "PILOT": ("2020-07-02 11:45", "2021-04-02 06:00"),
    "REDESIGN": ("2018-01-01 07:00", "2019-01-01 07:00", "2020-01-01 07:00"),
}
SPLIT_CONFIG = "PILOT"

SITES = {
    "A": "Tram_A_DatLien",
    "B": "Tram_B_VenBien",
    "C": "Tram_C_DoiNui",
    "D": "Tram_D_NgoaiKhoi",
    # Hop #5: 1 tram moi che do, qua cong kiem tra (xem pilot_8site/data_v2/PROVENANCE.md)
    "E": "Tram_E_DatLien",
    "F": "Tram_F_VenBien",
    "G": "Tram_G_DoiNui",
    "H": "Tram_H_NgoaiKhoi",
}

# Che do gio cua moi tram (16_cross_eval: cung vs khac che do). E-H them o hop #5,
# chi dua vao SITES sau khi qua cong kiem tra du lieu.
REGIME = {"A": "Inland", "B": "Coastal", "C": "Complex", "D": "Offshore",
          "E": "Inland", "F": "Coastal", "G": "Complex", "H": "Offshore"}


class MinMax:
    """MinMaxScaler toi gian, fit CHI tren train. Tu viet de khong phai keo
    theo sklearn vao code model, va de ro rang rang khong co gi fit len test."""

    def __init__(self, lo=None, hi=None):
        self.lo, self.hi = lo, hi

    def fit(self, a):
        self.lo = a.min(axis=0)
        self.hi = a.max(axis=0)
        span = self.hi - self.lo
        span[span == 0] = 1.0          # cot hang so -> tranh chia 0
        self.span = span
        return self

    def transform(self, a):
        return (a - self.lo) / self.span

    def inverse(self, a):
        return a * self.span + self.lo


class SiteData:
    """Toan bo thu mot model can cho mot tram.

    X      : (N, F) float32, da chuan hoa, chua cat cua so
    y      : (N, H) float32, da chuan hoa; y[t] la nhan cho cua so KET THUC tai t
    y_raw  : (N, H) float32, don vi m/s, dung de cham diem
    idx_*  : chi so t hop le cua tung tap. Cua so la X[t-SEQ_LEN+1 : t+1]
    """

    def __init__(self, site, X, y, y_raw, idx_tr, idx_va, idx_te,
                 features, scaler_y, time_index):
        self.site = site
        self.X, self.y, self.y_raw = X, y, y_raw
        self.idx_train, self.idx_val, self.idx_test = idx_tr, idx_va, idx_te
        self.features = features
        self.scaler_y = scaler_y
        self.time = time_index
        self.seq_len = SEQ_LEN
        self.horizons = HORIZONS

    @property
    def n_features(self):
        return self.X.shape[1]

    def window(self, t):
        """Mot cua so dau vao, ket thuc (bao gom) tai buoc t."""
        return self.X[t - SEQ_LEN + 1: t + 1]

    def windows(self, idx):
        """Nhieu cua so -> (len(idx), SEQ_LEN, F). Chi materialize khi goi."""
        off = np.arange(-SEQ_LEN + 1, 1)
        return self.X[idx[:, None] + off[None, :]]

    def flat(self, idx):
        """Goc nhin cho Random Forest: dac trung tai buoc cuoi cua cua so.
        Dung DUNG bo chi so idx nhu cac model chuoi -> cung tap test."""
        return self.X[idx]

    def __repr__(self):
        return ("SiteData({} | {} dac trung | train {} / val {} / test {})"
                .format(self.site, self.n_features, len(self.idx_train),
                        len(self.idx_val), len(self.idx_test)))


def _valid_idx(start, stop):
    """Chi so t sao cho ca cua so [t-L+1, t] lan nhan t+MAX_H deu nam gon
    trong doan [start, stop). Nho vay khong cua so nao vat qua ranh gioi
    train/val/test -- day la 'purged split', thu ma code cu khong co: o do
    mot cua so train co the chua dung nhung hang la nhan cua mau val."""
    lo = start + SEQ_LEN - 1
    hi = stop - MAX_H
    return np.arange(lo, hi, dtype=np.int64) if hi > lo else np.empty(0, np.int64)


def split_bounds(time_index, config=None):
    """Chi so hang bat dau moi tap sau train: [n_tr, n_va(, n_dev)]. config = ten trong
    SPLIT_DATES (mac dinh SPLIT_CONFIG) hoac tuple moc ngay. Cung moc cho moi tram."""
    dates = SPLIT_DATES[config or SPLIT_CONFIG] if not isinstance(config, tuple) else config
    b = [int(np.searchsorted(time_index, pd.Timestamp(x), side="left")) for x in dates]
    assert b == sorted(b) and 0 < b[0] and b[-1] < len(time_index), "moc chia tap nam ngoai du lieu"
    return b


def _one_utc_month(time_index, idx):
    """True neu moi du lieu tho cua cua so t (t-191: cua so + ws_lag_24h, den nhan t+24) nam trong mot thang UTC.
    WRF khoi dong lai dau moi thang UTC (07:00 gio dia phuong) -> qua cho noi, chuoi khong lien tuc vat ly (M32)."""
    t = pd.DatetimeIndex(time_index)
    assert (np.diff(t.asi8) == pd.Timedelta("15min") // pd.Timedelta(1, t.unit)).all(), "luoi 15 phut bi dut"
    utc, step = t[idx] - pd.Timedelta("7h"), pd.Timedelta("15min")
    a, b = utc - (SEQ_LEN - 1 + LAG_24H) * step, utc + MAX_H * step
    return np.asarray((a.year == b.year) & (a.month == b.month))


def split_idx(time_index, config=None, excluded=False):
    """Chi so purged cua tung tap: [train, val, test] (PILOT) hoac [train, val, 2019, test khoa].
    REDESIGN bo them cua so vat qua cho noi thang; excluded=True tra ve dung cac cua so bi bo do (phan tich do nhay)."""
    b = [0] + split_bounds(time_index, config) + [len(time_index)]
    segs = [_valid_idx(lo, hi) for lo, hi in zip(b[:-1], b[1:])]
    if (config or SPLIT_CONFIG) != "REDESIGN":
        return [s[:0] for s in segs] if excluded else segs
    return [s[_one_utc_month(time_index, s) != excluded] for s in segs]


def _read_site(site, data_dir):
    """Doc .npz truoc (nhe hon 5x, nhanh hon 4x -- dung tren Colab/Drive),
    khong co thi doc .csv. Ca hai cho ra ket qua y het nhau."""
    name = SITES.get(site, site)            # tram thiet ke lai: ten file = id (C1, M3B, ...)
    npz = os.path.join(data_dir, name + "_15min.npz")
    if os.path.exists(npz):
        z = np.load(npz, allow_pickle=False)
        return pd.DataFrame(z["X"], columns=[str(c) for c in z["cols"]],
                            index=pd.to_datetime(z["time"]))
    csv = os.path.join(data_dir, name + "_15min.csv")
    if os.path.exists(csv):
        return pd.read_csv(csv, parse_dates=["time"]).set_index("time")
    raise FileNotFoundError("Khong thay {} (.npz hoac .csv)".format(name))


# E7 (hop #3-#5): bo dac trung cho chuyen giao. Despotovic et al. (2026) chuyen giao
# duoc voi chi lag toc do gio; gia thuyet: bien muc tuyet doi gan tram (ap suat, mat do,
# nhiet do) la "site ID ngam" gay lech muc.
_WIND = {"wind_speed", "ws_10m", "ws_80m", "ws_120m", "ws_200m", "ws_lag_15min", "ws_lag_1h",
         "ws_lag_3h", "ws_lag_6h", "ws_lag_24h", "ws_rolling_mean_1h", "ws_rolling_std_1h",
         "ws_rolling_mean_6h", "ws_delta", "ws_delta_1h", "hr_sin", "hr_cos", "month_sin", "month_cos"}
FEATURE_SETS = {
    "wind": _WIND,                                                     # W: chi toc do gio + chu ky
    "relative": _WIND | {"wind_sin", "wind_cos", "u_wind", "v_wind",   # W+P: them dai luong tuong doi
                         "shear_alpha", "shear_alpha_wide", "veer_120_80", "dT_10_100"},
}


def select_features(d, features):
    """Giu cac cot thuoc FEATURE_SETS[features] (tai cho); 'all' giu nguyen."""
    if features != "all":
        keep = [i for i, f in enumerate(d.features) if f in FEATURE_SETS[features]]
        d.X, d.features = d.X[:, keep], [d.features[i] for i in keep]
    return d


def load_site(site, data_dir=DATA_DIR):
    df = _read_site(site, data_dir)
    if df.isna().any().any():
        raise ValueError("{} con NaN".format(site))

    features = [c for c in df.columns]          # gom ca wind_speed lam dac trung
    Xr = df[features].to_numpy(np.float32)
    ws = df[TARGET].to_numpy(np.float32)

    N = len(df)
    # tram ngoai pilot luon theo REDESIGN: quen doi SPLIT_CONFIG khong duoc lam lo test khoa
    config = SPLIT_CONFIG if site in SITES else "REDESIGN"
    n_tr = split_bounds(df.index, config)[0]
    segs = split_idx(df.index, config)

    # Nhan: y_raw[t, j] = toc do gio tai t + horizon_j
    y_raw = np.full((N, len(HORIZONS)), np.nan, np.float32)
    for j, (k, _) in enumerate(HORIZONS):
        y_raw[:N - k, j] = ws[k:]

    # Chuan hoa: fit CHI tren hang train
    sx = MinMax().fit(Xr[:n_tr])
    sy = MinMax().fit(ws[:n_tr].reshape(-1, 1))
    X = sx.transform(Xr).astype(np.float32)
    y = sy.transform(y_raw.reshape(-1, 1)).reshape(y_raw.shape).astype(np.float32)

    # REDESIGN: idx_test = 2019 (hieu chuan); test khoa 2020-2021 de rieng o idx_locked (cham mot lan)
    d = SiteData(site, X, y, y_raw, segs[0], segs[1], segs[2], features, sy, df.index)
    d.idx_locked = segs[3] if len(segs) > 3 else np.empty(0, np.int64)
    d.idx_excluded = split_idx(df.index, config, excluded=True)     # tung tap, cung thu tu segs
    return d


def metrics(y_true, y_pred):
    """RMSE / MAE / R2 cho tung horizon. Nhan vao (n, H) don vi m/s."""
    out = []
    for j, (_, lab) in enumerate(HORIZONS):
        t, p = y_true[:, j], y_pred[:, j]
        rmse = float(np.sqrt(np.mean((t - p) ** 2)))
        mae = float(np.mean(np.abs(t - p)))
        r2 = float(1 - np.sum((t - p) ** 2) / np.sum((t - t.mean()) ** 2))
        out.append({"horizon": lab, "RMSE": rmse, "MAE": mae, "R2": r2})
    return pd.DataFrame(out).set_index("horizon")


def persistence(d, idx):
    """Baseline: y_hat(t+h) = ws(t). Muc san moi model phai vuot.
    Chay tren DUNG tap chi so idx -> so sanh duoc truc tiep."""
    ws_col = d.features.index(TARGET)
    now = d.scaler_y.inverse(d.X[idx, ws_col].reshape(-1, 1)).ravel()
    return metrics(d.y_raw[idx], np.repeat(now[:, None], len(HORIZONS), axis=1))


def climatology(d, idx_fit, idx):
    """Baseline yeu hon: luon doan trung binh cua tap train."""
    ws_col = d.features.index(TARGET)
    mu = d.scaler_y.inverse(d.X[idx_fit, ws_col].reshape(-1, 1)).mean()
    return metrics(d.y_raw[idx], np.full((len(idx), len(HORIZONS)), mu, np.float32))


def main():
    if SPLIT_CONFIG != "PILOT":         # bang nay cham tren tap test: khoa 2019-2021 (M32)
        sys.exit("Bang baseline chi cho PILOT; REDESIGN khoa 2019-2021 den khi dang ky truoc.")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print("Hop dong chung: SEQ_LEN={} ({} gio nhin lai) | horizons={} | split={}"
          .format(SEQ_LEN, SEQ_LEN / 4, [l for _, l in HORIZONS], SPLIT_CONFIG))
    print()

    rows = []
    for s in SITES:
        d = load_site(s)
        span = lambda i: "{} -> {}".format(d.time[i[0]].date(), d.time[i[-1]].date())
        print("=" * 74)
        print(d)
        print("   train {}   val {}   test {}"
              .format(span(d.idx_train), span(d.idx_val), span(d.idx_test)))

        for name, m in (("persistence", persistence(d, d.idx_test)),
                        ("climatology", climatology(d, d.idx_train, d.idx_test))):
            print("\n   {} tren tap test:".format(name))
            print("      " + m.to_string(float_format=lambda x: "%.4f" % x)
                  .replace("\n", "\n      "))
            for h, r in m.iterrows():
                rows.append(dict(site=s, model=name, horizon=h, **r.to_dict()))
        print()

    df = pd.DataFrame(rows)
    out = os.path.join(RESULTS_DIR, "baselines.csv")
    df.to_csv(out, index=False)
    print("=" * 74)
    print("Ghi baseline vao {}".format(out))
    print()
    print("Persistence R2 theo tram x horizon (muc san):")
    print(df[df.model == "persistence"]
          .pivot(index="site", columns="horizon", values="R2")[["1h", "3h", "6h"]]
          .to_string(float_format=lambda x: "%.4f" % x))


def _selftest_redesign():
    import tempfile
    # chi so cua file dung that; chuoi tho bat dau som hon 96 buoc (ws_lag_24h)
    raw = pd.date_range("2007-01-01 07:00", "2021-12-31 23:45", freq="15min")
    t = raw[LAG_24H:]
    keep, out = split_idx(t, "REDESIGN"), split_idx(t, "REDESIGN", excluded=True)
    # vet can: thang UTC cua TUNG buoc tho t-191 .. t+24 (vi tri p trong t = vi tri p+96 trong raw)
    utc = raw - pd.Timedelta("7h")
    w = np.lib.stride_tricks.sliding_window_view((utc.year * 12 + utc.month).to_numpy(np.int32), 216)
    same = w.min(axis=1) == w.max(axis=1)                       # w[i] = raw[i : i+216] -> t = i + 191 - 96
    b = [0] + split_bounds(t, "REDESIGN") + [len(t)]
    for lo, hi, k, x in zip(b[:-1], b[1:], keep, out):
        base = _valid_idx(lo, hi)
        assert np.array_equal(k, base[same[base - 95]]) and np.array_equal(x, base[~same[base - 95]])
        assert len(k) and len(x)
    # tinh tay quanh thang 2 nhuan 2016 va cac moc chia tap
    k = t[np.concatenate(keep)]
    for first, last in (("2016-02-03 06:45", "2016-03-01 00:45"), ("2018-01-03 06:45", "2018-02-01 00:45"),
                        ("2017-12-03 06:45", "2018-01-01 00:45"), ("2019-12-03 06:45", "2020-01-01 00:45")):
        first, last, q = pd.Timestamp(first), pd.Timestamp(last), pd.Timedelta("15min")
        assert first in k and last in k and first - q not in k and last + q not in k
    lost = [len(x) / (len(k) + len(x)) for k, x in zip(keep, out)]
    try:
        split_idx(t.delete(1000), "REDESIGN")
        raise RuntimeError("chuoi dut phai bao loi")
    except AssertionError:
        pass
    # load_site: scaler chi tu hang truoc 2018-01-01 07:00, cau hinh theo ten tram du SPLIT_CONFIG = PILOT
    ws = np.random.default_rng(0).uniform(3, 9, len(t)).astype(np.float32)
    n_tr = b[1]
    ws[n_tr - 1], ws[n_tr], ws[-1] = 10, 50, 0
    with tempfile.TemporaryDirectory() as tmp:
        np.savez(os.path.join(tmp, "C1_15min.npz"), X=ws[:, None], time=t.as_unit("ns").asi8, cols=np.array([TARGET]))
        d = load_site("C1", tmp)
    assert t[n_tr] == pd.Timestamp("2018-01-01 07:00")
    assert d.scaler_y.hi[0] == 10 and d.scaler_y.lo[0] == ws[:n_tr].min() and d.X.max() > 1
    for a, c in zip((d.idx_train, d.idx_val, d.idx_test, d.idx_locked, *d.idx_excluded), (*keep, *out)):
        assert np.array_equal(a, c)
    # bang baseline tu choi REDESIGN
    global SPLIT_CONFIG
    SPLIT_CONFIG = "REDESIGN"
    try:
        main()
        raise RuntimeError("main phai tu choi REDESIGN")
    except SystemExit:
        pass
    finally:
        SPLIT_CONFIG = "PILOT"
    return lost


def _selftest():
    lost = _selftest_redesign()
    # REDESIGN tren chi so 15 phut tong hop 2007-2021: moc dung dau nam UTC, purge = do dai cua so
    t = pd.date_range("2007-01-01", "2021-12-31 23:45", freq="15min")
    b = split_bounds(t, "REDESIGN")
    assert [t[i] for i in b] == [pd.Timestamp(x) for x in ("2018-01-01 07:00", "2019-01-01 07:00", "2020-01-01 07:00")]
    assert t[b[0] - 1] == pd.Timestamp("2018-01-01 06:45")
    segs = [np.union1d(k, x) for k, x in zip(split_idx(t, "REDESIGN"), split_idx(t, "REDESIGN", excluded=True))]
    for (lo, hi), s in zip(zip([0] + b, b + [len(t)]), segs):
        assert s[0] - SEQ_LEN + 1 == lo and s[-1] + MAX_H == hi - 1          # khong cua so/nhan nao vuot moc
    for a, c in zip(segs[:-1], segs[1:]):
        assert (c[0] - SEQ_LEN + 1) - (a[-1] + MAX_H) == 1
    # PILOT tren tung tram data_v2 == code phan so cu (n_tr, n_va, chi so 3 tap)
    for site in SITES:
        d = load_site(site)
        N = len(d.time)
        n_tr, n_va = int(N * 0.70), int(N * (0.70 + 0.15))
        assert split_bounds(d.time) == [n_tr, n_va], site
        for new, old in zip((d.idx_train, d.idx_val, d.idx_test),
                            (_valid_idx(0, n_tr), _valid_idx(n_tr, n_va), _valid_idx(n_va, N))):
            assert np.array_equal(new, old), site
        ws = _read_site(site, DATA_DIR)[TARGET].to_numpy(np.float32)
        assert d.scaler_y.lo[0] == ws[:n_tr].min() and d.scaler_y.hi[0] == ws[:n_tr].max(), site  # MinMax chi train
        assert len(d.idx_locked) == 0 and sum(map(len, d.idx_excluded)) == 0
    print("mat vi cho noi thang (train / val / 2019 / khoa): " + " / ".join("{:.2%}".format(x) for x in lost))
    print("selftest OK: REDESIGN moc 2018/2019/2020, PILOT == phan so cu tren {} tram".format(len(SITES)))


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else main()
