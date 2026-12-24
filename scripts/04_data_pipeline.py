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
REDESIGN_DIR = os.path.join(ROOT, "data_redesign")
REDESIGN_RESULTS_DIR = os.path.join(ROOT, "results_redesign")
POWER_CURVE = os.path.join(ROOT, "pilot_8site", "docs", "t26_power_curve.csv")

# --- Hop dong: moi con so duoi day ap dung cho CA BON model ---
SEQ_LEN = 96                       # 96 buoc x 15 phut = 24 gio nhin lai
HORIZONS = [(4, "1h"), (12, "3h"), (24, "6h")]
MAX_H = max(k for k, _ in HORIZONS)
# Thiet ke lai (M31): 16 buoc den 4 h + 6 h; nhan 1h/3h/6h trung voi pilot
HORIZONS_REDESIGN = [(k, "{}h".format(k // 4) if k % 4 == 0 else "{}min".format(15 * k))
                     for k in (*range(1, 17), MAX_H)]
LAG_24H = 96                       # do tre dai nhat trong dac trung (ws_lag_24h cua 03)
TARGET = "wind_speed"
POWER = "power"                    # dich cua thiet ke lai: % cong suat dinh muc, 0-100
RATED_KW = 3370
# Commit dang ky truoc. None = 2019-2021 cua tram thiet ke lai con khoa (M32, M33).
PREREG_COMMIT = None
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


def _require_prereg():
    if PREREG_COMMIT is None:
        raise RuntimeError("2019-2021 con khoa: chua co dang ky truoc (pre-registration), PREREG_COMMIT = None")


def check_sites(sites):
    """True neu la tram thiet ke lai (ma khong co trong SITES). Dung truoc khi train neu tron voi tram pilot
    hoac chua co dang ky truoc (M32, M33)."""
    redesign = [s not in SITES for s in sites]
    if any(redesign) and not all(redesign):
        sys.exit("Khong tron tram pilot va tram thiet ke lai trong mot lan chay: " + ",".join(sites))
    if any(redesign) and PREREG_COMMIT is None:
        sys.exit("Tram thiet ke lai ({}) con khoa: chua co dang ky truoc (pre-registration), PREREG_COMMIT = None"
                 .format(",".join(sites)))
    return any(redesign)


class _LockedSegs:
    """Cac tap [train, val, 2019, 2020-2021]; doc phan tu 2019 tro di (ke ca khi duyet) can dang ky truoc."""

    def __init__(self, segs):
        self._segs = segs

    def __len__(self):
        return len(self._segs)

    def __getitem__(self, i):
        if np.any(np.arange(len(self._segs))[i] >= 2):
            _require_prereg()
        return self._segs[i]


class SiteData:
    """Toan bo thu mot model can cho mot tram.

    X      : (N, F) float32, da chuan hoa, chua cat cua so
    y      : (N, H) float32, da chuan hoa; y[t] la nhan cho cua so KET THUC tai t
    y_raw  : (N, H) float32, don vi m/s (thiet ke lai: % dinh muc), dung de cham diem
    idx_*  : chi so t hop le cua tung tap. Cua so la X[t-SEQ_LEN+1 : t+1]
    """

    def __init__(self, site, X, y, y_raw, idx_tr, idx_va, idx_te,
                 features, scaler_y, time_index):
        self.site = site
        self.X, self.y, self.y_raw = X, y, y_raw
        self.idx_train, self.idx_val, self.idx_test = idx_tr, idx_va, idx_te
        self.features = features
        self.scaler_y = scaler_y
        self.scaler_x = None               # load_site dien; Pooled (09) can de doi sang scaler cua tram nguon
        self.time = time_index
        self.seq_len = SEQ_LEN
        self.horizons = HORIZONS
        self.target = TARGET
        self.locked = False                # load_site bat cho tram thiet ke lai
        self._idx_calib = np.empty(0, np.int64)

    @property
    def idx_test(self):
        if self.locked:
            _require_prereg()
        return self._idx_test

    @idx_test.setter
    def idx_test(self, idx):
        self._idx_test = idx

    @property
    def idx_calib(self):
        """2019, hieu chuan khoang du bao (rong o pilot)."""
        if self.locked:
            _require_prereg()
        return self._idx_calib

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
                        len(self.idx_val), len(self._idx_test)))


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
         "ws_rolling_mean_6h", "ws_delta", "ws_delta_1h", "hr_sin", "hr_cos", "month_sin", "month_cos",
         POWER}                                                            # chi co o tram thiet ke lai (M33)
FEATURE_SETS = {
    "wind": _WIND,                                                     # W: chi toc do gio + chu ky
    "relative": _WIND | {"wind_sin", "wind_cos", "u_wind", "v_wind",   # W+P: them dai luong tuong doi
                         "shear_alpha", "shear_alpha_wide", "veer_120_80", "dT_10_100"},
}


def feature_columns(d, features):
    """Vi tri cac cot thuoc FEATURE_SETS[features]; 'all' = moi cot."""
    if features == "all":
        return list(range(len(d.features)))
    missing = FEATURE_SETS[features] - set(d.features) - ({POWER} if d.site in SITES else set())
    if missing:                             # thieu cot ma chay tiep = am tham doi bo dac trung (M33)
        raise ValueError("{} thieu cot: {}".format(d.site, ", ".join(sorted(missing))))
    return [i for i, f in enumerate(d.features) if f in FEATURE_SETS[features]]


def select_features(d, features):
    """Giu cac cot thuoc FEATURE_SETS[features] (tai cho); 'all' giu nguyen."""
    if features != "all":
        keep = feature_columns(d, features)
        d.X, d.features = d.X[:, keep], [d.features[i] for i in keep]
    return d


def turbine_power(ws110, density):
    """Cong suat (% dinh muc) tu toc do 110 m (m/s) va mat do khong khi (kg/m3).
    Dich truc toc do cua duong cong theo mat do TUNG buoc nhu windpowerlib power_curve_density_correction
    (M32); ngoai duong cong = 0. Duyet tung doan duong cong thay vi ma tran N x 50 de nhe RAM."""
    v, p = np.loadtxt(POWER_CURVE, delimiter=",", skiprows=1, unpack=True)
    p = np.minimum(p, RATED_KW) / RATED_KW * 100
    ws, ratio = np.asarray(ws110, np.float64), 1.225 / np.asarray(density, np.float64)
    expo = np.interp(v, [7.5, 12.5], [1 / 3, 2 / 3])
    lo = v[0] * ratio ** expo[0]
    out = np.where(np.isnan(ws + lo), np.nan, 0.0)      # NaN vao -> NaN ra, khong thanh 0
    for i in range(1, len(v)):
        hi = v[i] * ratio ** expo[i]
        m = (ws >= lo) & (ws <= hi)
        out[m] = p[i - 1] + (p[i] - p[i - 1]) * ((ws - lo)[m] / (hi - lo)[m])
        lo = hi
    return out


def load_site(site, data_dir=None):
    redesign = site not in SITES
    df = _read_site(site, data_dir or (REDESIGN_DIR if redesign else DATA_DIR))
    if redesign:                                # toc do 110 m = noi suy tuyen tinh 100 va 120 m (M32)
        ws110 = (df[TARGET].to_numpy(np.float64) + df["ws_120m"].to_numpy(np.float64)) / 2
        df[POWER] = turbine_power(ws110, df["air_density"]).astype(np.float32)
    if df.isna().any().any():
        raise ValueError("{} con NaN".format(site))

    features = [c for c in df.columns]          # gom ca wind_speed lam dac trung
    Xr = df[features].to_numpy(np.float32)
    target, horizons = (POWER, HORIZONS_REDESIGN) if redesign else (TARGET, HORIZONS)
    v = df[target].to_numpy(np.float32, copy=True)

    N = len(df)
    # tram ngoai pilot luon theo REDESIGN: quen doi SPLIT_CONFIG khong duoc lam lo test khoa
    config = "REDESIGN" if redesign else SPLIT_CONFIG
    n_tr, n_va = split_bounds(df.index, config)[:2]
    segs = split_idx(df.index, config)
    if redesign and PREREG_COMMIT is None:
        v[n_va:] = np.nan                       # nhan tu 2019-01-01 07:00: khong co gi de cham

    # Nhan: y_raw[t, j] = dich (toc do gio hoac cong suat) tai t + horizon_j
    y_raw = np.full((N, len(horizons)), np.nan, np.float32)
    for j, (k, _) in enumerate(horizons):
        y_raw[:N - k, j] = v[k:]

    # Chuan hoa: fit CHI tren hang train
    sx = MinMax().fit(Xr[:n_tr])
    if redesign:                                # cong suat: thang co dinh 0-100 cho moi tram (M33); POWER la cot cuoi
        sy = MinMax().fit(np.array([[0], [100]], np.float32))
        sx.lo[-1], sx.hi[-1], sx.span[-1] = 0, 100, 100
    else:
        sy = MinMax().fit(v[:n_tr].reshape(-1, 1))
    X = sx.transform(Xr).astype(np.float32)
    if redesign and PREREG_COMMIT is None:
        X[n_va:, -1] = np.nan                   # dau vao cong suat cung la dich: che nhu nhan
    y = sy.transform(y_raw.reshape(-1, 1)).reshape(y_raw.shape).astype(np.float32)

    # REDESIGN: idx_calib = 2019 (hieu chuan); idx_test = test khoa 2020-2021 (cham mot lan)
    d = SiteData(site, X, y, y_raw, segs[0], segs[1], segs[3 if redesign else 2], features, sy, df.index)
    d.horizons, d.target, d.scaler_x = horizons, target, sx
    d.idx_excluded = split_idx(df.index, config, excluded=True)     # tung tap, cung thu tu segs
    if redesign:
        d.locked, d._idx_calib, d.idx_excluded = True, segs[2], _LockedSegs(d.idx_excluded)
    return d


def metrics(y_true, y_pred, horizons=HORIZONS):
    """RMSE / MAE / R2 cho tung horizon. Nhan vao (n, H) don vi m/s (thiet ke lai: % dinh muc)."""
    if y_true.shape[1] != len(horizons):        # quen truyen horizons cua tram -> nhan 1h/3h/6h gan sai cot
        raise ValueError("y co {} cot, horizons co {}".format(y_true.shape[1], len(horizons)))
    out = []
    for j, (_, lab) in enumerate(horizons):
        t, p = y_true[:, j], y_pred[:, j]
        rmse = float(np.sqrt(np.mean((t - p) ** 2)))
        mae = float(np.mean(np.abs(t - p)))
        r2 = float(1 - np.sum((t - p) ** 2) / np.sum((t - t.mean()) ** 2))
        out.append({"horizon": lab, "RMSE": rmse, "MAE": mae, "R2": r2})
    return pd.DataFrame(out).set_index("horizon")


def persistence(d, idx):
    """Baseline: y_hat(t+h) = ws(t) (thiet ke lai: cong suat tai t). Muc san moi model phai vuot.
    Chay tren DUNG tap chi so idx -> so sanh duoc truc tiep."""
    ws_col = d.features.index(getattr(d, "target", TARGET))     # Backtest cua 17 khong co target
    now = d.scaler_y.inverse(d.X[idx, ws_col].reshape(-1, 1)).ravel()
    return metrics(d.y_raw[idx], np.repeat(now[:, None], len(d.horizons), axis=1), d.horizons)


def climatology(d, idx_fit, idx):
    """Baseline yeu hon: luon doan trung binh cua tap train."""
    ws_col = d.features.index(getattr(d, "target", TARGET))
    mu = d.scaler_y.inverse(d.X[idx_fit, ws_col].reshape(-1, 1)).mean()
    return metrics(d.y_raw[idx], np.full((len(idx), len(d.horizons)), mu, np.float32), d.horizons)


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


# Gia tri chuan (% dinh muc) cua windpowerlib 0.2.2, tao MOT lan (T47, 2026-12-24), hang = mat do, cot = toc do:
#   v, p = cot cua POWER_CURVE; W = np.minimum(p, 3370) * 1000
#   power_output.power_curve(ws, v, W, density=np.full(len(ws), rho), density_correction=True) / 33700
_REF_WS = [2.5, 3.1, 4.7, 6.3, 7.4, 8.1, 8.6, 9.4, 10.1, 12.4, 20.0, 24.8, 26.0, 29.0]
_REF_POWER = {
    1.0: [0.0, 0.0, 8.582069033, 21.817102362, 35.258738768, 46.115106643, 54.276085565,
          69.005892847, 83.59994926, 100.0, 100.0, 99.999998809, 100.0, 0.0],
    1.08: [0.0, 0.0, 9.329851199, 23.533697577, 38.084864778, 49.619729916, 58.750365811,
           75.349381556, 92.040199713, 100.0, 100.0, 100.0, 100.0, 0.0],
    1.15: [0.0, 1.671537962, 10.047567203, 25.045742173, 40.552473241, 52.894965212, 62.960754112,
           81.439240088, 99.50340096, 100.0, 100.0, 100.0, 100.0, 0.0],
    1.225: [0.0, 1.926637015, 10.810375317, 26.693181294, 43.187523022, 56.642150931, 67.805370611,
            88.617624393, 100.0, 100.0, 100.0, 100.0, 0.0, 0.0],
    1.25: [0.0, 2.009350155, 11.057707689, 27.227345807, 44.070886131, 57.976016885, 69.55208956,
           91.12321544, 100.0, 100.0, 100.0, 0.0, 0.0, 0.0],
}


def _raises(exc, text, fn):
    try:
        fn()
    except exc as e:
        assert text in str(e), e
    else:
        raise RuntimeError("phai bao loi: " + text)


def _selftest_power():
    err = max(np.abs(turbine_power(_REF_WS, np.full(len(_REF_WS), rho)) - ref).max() for rho, ref in _REF_POWER.items())
    assert err <= 1e-6, err
    assert np.isnan(turbine_power([np.nan, 8.0], [1.2, np.nan])).all()
    return err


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
    # load_site: cau hinh theo ten tram du SPLIT_CONFIG = PILOT; 31 cot nhu file dung that, so lieu tong hop
    n_tr, n_va = b[1], b[2]
    assert t[n_tr] == pd.Timestamp("2018-01-01 07:00") and t[n_va] == pd.Timestamp("2019-01-01 07:00")
    cols = [TARGET, "air_density"] + sorted(FEATURE_SETS["relative"] - {TARGET, POWER}) + ["temperature", "pressure", "dP_0_200"]
    Xr = np.random.default_rng(0).uniform(3, 9, (len(t), len(cols))).astype(np.float32)
    Xr[:, 1] = Xr[:, 1] / 30 + 0.95                                  # mat do 1.05-1.25
    Xr[n_tr - 1, 0], Xr[n_tr, 0], Xr[-1, 0] = 10, 50, 0
    pw = turbine_power((Xr[:, 0].astype(np.float64) + Xr[:, cols.index("ws_120m")]) / 2, Xr[:, 1]).astype(np.float32)
    global PREREG_COMMIT, REDESIGN_DIR
    saved, PREREG_COMMIT = (PREREG_COMMIT, REDESIGN_DIR), None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            np.savez(os.path.join(tmp, "C1_15min.npz"), X=Xr, time=t.as_unit("ns").asi8, cols=np.array(cols))
            _raises(FileNotFoundError, "C1", lambda: load_site("C1", DATA_DIR))     # data_dir truyen vao phai thang
            REDESIGN_DIR = tmp
            _check_redesign_site(load_site("C1"), pw, n_va, keep, out)
            PREREG_COMMIT = "selftest"
            _check_redesign_site(load_site("C1"), pw, len(t), keep, out)
    finally:
        PREREG_COMMIT, REDESIGN_DIR = saved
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


def _check_redesign_site(d, pw, n_lab, keep, out):
    """d = load_site cua tram tong hop; pw = cong suat dung; nhan chi duoc co den truoc hang n_lab."""
    N, n_tr, ws = len(pw), split_bounds(d.time, "REDESIGN")[0], d.features.index(TARGET)
    assert d.X.shape == (N, 32) and d.features[-1] == d.target == POWER
    assert [k for k, _ in d.horizons] == [*range(1, 17), 24]
    assert {k: lab for k, lab in d.horizons if lab in ("1h", "3h", "4h", "6h")} == {4: "1h", 12: "3h", 16: "4h", 24: "6h"}
    assert len({lab for _, lab in d.horizons}) == 17
    for j, (k, _) in enumerate(d.horizons):
        want = np.full(N, np.nan, np.float32)
        want[:n_lab - k] = pw[k:n_lab]
        assert np.array_equal(d.y_raw[:, j], want, equal_nan=True), k
        assert np.array_equal(d.y[:, j], want / np.float32(100), equal_nan=True), k
    # thang: cong suat co dinh 0-100, cot khac MinMax chi tu hang train (hang n_tr = 50 m/s nam ngoai)
    want = pw / np.float32(100)
    want[n_lab:] = np.nan                       # con khoa: cong suat dau vao tu 2019 cung bi che
    assert np.array_equal(d.X[:, -1], want, equal_nan=True) and pw.max() < 100 and np.isfinite(d.X[:, :-1]).all()
    assert d.X[:n_tr, ws].min() == 0 and d.X[n_tr - 1, ws] == d.X[:n_tr, ws].max() == 1 and d.X[n_tr, ws] > 1
    # baseline theo dich va horizon rieng cua tram
    i = d.idx_val
    p, c = persistence(d, i), climatology(d, d.idx_train, i)
    assert list(p.index) == list(c.index) == [lab for _, lab in d.horizons]
    for j, (k, lab) in enumerate(d.horizons):
        assert np.isclose(p.RMSE[lab], np.sqrt(np.mean((pw[i + k] - pw[i]) ** 2)), rtol=1e-4)
        assert np.isclose(c.MAE[lab], np.mean(np.abs(pw[i + k] - pw[d.idx_train].mean())), rtol=1e-4)
    _raises(ValueError, "17", lambda: metrics(d.y_raw[i], d.y_raw[i]))
    # khoa 2019+: train/val doc duoc, phan con lai chi khi da dang ky truoc
    assert np.array_equal(d.idx_train, keep[0]) and np.array_equal(d.idx_val, keep[1])
    assert np.array_equal(d.idx_excluded[0], out[0]) and np.array_equal(d.idx_excluded[1], out[1])
    assert len(d.idx_excluded) == 4 and "SiteData" in repr(d)
    locked = [lambda: d.idx_calib, lambda: d.idx_test, lambda: d.idx_excluded[2], lambda: d.idx_excluded[-1],
              lambda: d.idx_excluded[1:], lambda: list(d.idx_excluded)]
    if PREREG_COMMIT is None:
        for fn in locked:
            _raises(RuntimeError, "pre-registration", fn)
    else:
        for fn, want in zip(locked, (keep[2], keep[3], out[2], out[3])):
            assert np.array_equal(fn(), want)
        assert len(locked[4]()) == 3 and len(locked[5]()) == 4
    # bo W: 20 cot; thieu cot thi dung va neu ten
    select_features(d, "relative")
    assert d.n_features == 28
    select_features(d, "wind")
    assert d.n_features == 20 and POWER in d.features
    d.features = ["x" if f in (POWER, "ws_80m") else f for f in d.features]
    _raises(ValueError, "C1 thieu cot: power, ws_80m", lambda: select_features(d, "wind"))


def _selftest_check_sites():
    global PREREG_COMMIT
    saved, PREREG_COMMIT = PREREG_COMMIT, None
    try:
        assert not check_sites(list(SITES))
        _raises(SystemExit, "pre-registration", lambda: check_sites(["C1", "M3B"]))
        _raises(SystemExit, "Khong tron", lambda: check_sites(["A", "C1"]))
        PREREG_COMMIT = "selftest"
        assert check_sites(["C1", "M3B"]) and not check_sites(["A"])
        _raises(SystemExit, "Khong tron", lambda: check_sites(["C1", "A"]))
    finally:
        PREREG_COMMIT = saved


def _selftest():
    err = _selftest_power()
    _selftest_check_sites()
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
        assert len(d.idx_calib) == 0 and sum(map(len, d.idx_excluded)) == 0
        assert d.horizons == HORIZONS and d.target == TARGET and select_features(d, "wind").n_features == 19
    d.features = ["x" if f == "ws_80m" else f for f in d.features]
    _raises(ValueError, "thieu cot: ws_80m", lambda: select_features(d, "wind"))
    print("cong suat vs windpowerlib: lech lon nhat {:.1e} % dinh muc".format(err))
    print("mat vi cho noi thang (train / val / 2019 / khoa): " + " / ".join("{:.2%}".format(x) for x in lost))
    print("selftest OK: REDESIGN moc 2018/2019/2020, PILOT == phan so cu tren {} tram".format(len(SITES)))


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else main()
