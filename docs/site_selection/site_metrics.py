"""
T39 (M28): tinh lai cac dai luong dia ly cua ung vien trong candidates.csv va tu kiem tra.
Chi dung mat na dat/bien (global-land-mask) + raster GWA (tuy chon); KHONG goi API NREL.

    py docs/site_selection/site_metrics.py
    py docs/site_selection/site_metrics.py --gwa <scratch>/VNM_wind-speed_100m.tif

GWA raster: https://globalwindatlas.info/api/gis/country/VNM/wind-speed/100 (giay phep: NOT_VERIFIED, xem dossier.md muc 6), tai vao scratch, khong commit.
"""
import argparse
import importlib.util
import math
import os

import numpy as np
import pandas as pd
from global_land_mask import globe
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("cd21", os.path.join(ROOT, "scripts", "21_coast_distance.py"))
cd21 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd21)

MEKONG = {"Tien Giang", "Ben Tre", "Tra Vinh", "Soc Trang", "Bac Lieu", "Ca Mau", "Kien Giang"}


def coast(lat, lon):
    """coast_km mac dinh (r 0.15 do); o xa bo hon thi mo rong r 1.0 do. None = > ~111 km."""
    land, d = cd21.coast_km(lat, lon)
    if d is None:
        _, d = cd21.coast_km(lat, lon, radius=1.0, step=0.005)
    return bool(land), d


def land_frac(lat, lon, half_km):
    # ty le diem dat trong o vuong +-half_km (1.5 km = o 3 km; 4.5 km = o + 8 o ke)
    g = np.arange(-half_km, half_km + 0.01, 0.25) / 111.0
    la, lo = np.meshgrid(lat + g, lon + g / math.cos(math.radians(lat)), indexing="ij")
    return float(globe.is_land(la, lo).mean())


def nearest_land_piece(lat, lon, r=1.5, step=0.01):
    """O bien: dat gan nhat la dao nho (khong cham bien cua so 3x3 do) hay dat lien/dao lon."""
    g = np.arange(-r, r + step / 2, step)
    la, lo = np.meshgrid(lat + g, lon + g, indexing="ij")
    land = globe.is_land(la, lo)
    lab, _ = ndimage.label(land, structure=np.ones((3, 3)))
    d = np.where(land, np.hypot((la - lat) * 111.0, (lo - lon) * 111.0 * math.cos(math.radians(lat))), np.inf)
    i = np.unravel_index(np.argmin(d), d.shape)
    comp = lab == lab[i]
    edge = comp[0].any() or comp[-1].any() or comp[:, 0].any() or comp[:, -1].any()
    area = comp.sum() * (step * 111) ** 2 * math.cos(math.radians(lat))
    return float(d[i]), float(la[i]), float(lo[i]), "mainland/large" if edge else f"island ~{area:.0f} km2"


def nearest_mainland(lat, lon, r=1.5, step=0.01):
    """Diem dat lien gan nhat: manh dat cham bien cua so +-r do (bo dao nho)."""
    g = np.arange(-r, r + step / 2, step)
    la, lo = np.meshgrid(lat + g, lon + g, indexing="ij")
    lab, _ = ndimage.label(globe.is_land(la, lo), structure=np.ones((3, 3)))
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    d = np.where(np.isin(lab, list(edge)), np.hypot((la - lat) * 111.0, (lo - lon) * 111.0 * math.cos(math.radians(lat))), np.inf)
    i = np.unravel_index(np.argmin(d), d.shape)
    return float(d[i]), float(la[i]), float(lo[i])


def border_margin_km(lat, lon):
    """Khoang cach (km) tu diem bo den nguong gan nhat cua pdp8_region (nguong kinh do chi dung o phia nam 14.58 N)."""
    m = min(abs(lat - t) for t in (19.97, 17.17, 14.58)) * 111.0
    if lat < 14.58:
        m = min(m, abs(lon - 107.57) * 111.0 * math.cos(math.radians(lat)))
    return m


def pdp8_region(lat, lon):
    """Vung PDP8 cua o bien = vung cua diem dat lien gan nhat (rule.md muc 3.5; tinh theo vung: QD 262 Phu luc II Bang 2)."""
    if border_margin_km(lat, lon) < 10:
        return "ambiguous"
    if lat >= 19.97:
        return "Bac Bo"
    if lat >= 17.17:
        return "Bac Trung Bo"
    if lat >= 14.58:  # phai xet truoc nguong kinh do: bo Quang Tri co lon < 107.57
        return "Trung Trung Bo"
    if lon < 107.57:
        return "Nam Bo"
    return "Nam Trung Bo"


def regime(on_land, coast_km, elev_m, province, lf3x3):
    """Luat che do khach quan (rule.md muc 2); chi dia ly, khong dung so lieu gio."""
    if not on_land:
        if lf3x3 == 0 and coast_km is not None and coast_km >= 15:
            return "offshore"
        if province in MEKONG and coast_km is not None and coast_km <= 10:
            return "mekong"
        return "none"
    if coast_km is not None and coast_km <= 10 and province in MEKONG:
        return "mekong"
    if coast_km is not None and coast_km <= 15 and province not in MEKONG:
        return "central_coast"
    if (coast_km is None or coast_km >= 30) and elev_m >= 300:
        return "highlands"
    return "none"


def gwa_sampler(path):
    import tifffile

    with tifffile.TiffFile(path) as t:
        p = t.pages[0]
        sx = p.tags[33550].value[0]
        x0, y0 = p.tags[33922].value[3], p.tags[33922].value[4]
        a = p.asarray()

    def at(lat, lon, half_km=0.0):
        r, k = int((y0 - lat) / sx), int((lon - x0) / sx)
        n = int(round(half_km / (sx * 111)))
        v = a[r - n:r + n + 1, k - n:k + n + 1]
        return float(np.nanmean(v))
    return at


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--gwa", help="duong dan VNM_wind-speed_100m.tif (tuy chon)")
    args = ap.parse_args()
    c = pd.read_csv(os.path.join(HERE, "candidates.csv"))
    gwa = gwa_sampler(args.gwa) if args.gwa else None
    out = []
    for _, s in c.iterrows():
        on_land, ck = coast(s.lat, s.lon)
        lf = land_frac(s.lat, s.lon, 4.5)
        reg = regime(on_land, ck, s.elev_m, s.province, lf)
        row = dict(id=s.id, on_land=on_land, coast_km=None if ck is None else round(ck, 1),
                   land_frac_cell=round(land_frac(s.lat, s.lon, 1.5), 2), land_frac_3x3=round(lf, 2), regime=reg)
        if not on_land:
            d, la, lo, kind = nearest_land_piece(s.lat, s.lon)
            row["nearest_land"] = f"{d:.1f} km at {la:.3f},{lo:.3f} ({kind})"
            dm, lam, lom = nearest_mainland(s.lat, s.lon)
            row["pdp8_region"] = pdp8_region(lam, lom)
            row["mainland_pt"] = f"{dm:.1f} km at {lam:.3f},{lom:.3f}"
            row["border_km"] = round(border_margin_km(lam, lom), 1)
            assert row["pdp8_region"] == s.pdp8_region, (s.id, row["pdp8_region"])
        if gwa:
            row["gwa_pt"], row["gwa_3km"] = round(gwa(s.lat, s.lon), 2), round(gwa(s.lat, s.lon, 1.5), 2)
        out.append(row)
        # tu kiem tra: so voi gia tri da ghi trong candidates.csv
        assert on_land == bool(s.on_land), s.id
        assert (ck is None and pd.isna(s.coast_km)) or abs(round(ck, 1) - s.coast_km) < 0.051, (s.id, ck, s.coast_km)
        assert abs(lf - s.land_frac_3x3) < 0.011, (s.id, lf)
        assert reg == s.regime, (s.id, reg, s.regime)
        if gwa:
            assert abs(row["gwa_pt"] - s.gwa_100m_ms) < 0.011 and abs(row["gwa_3km"] - s.gwa_100m_3km_ms) < 0.011, s.id
    # tu kiem tra luat vung PDP8 tren diem bo biet truoc: Hai Phong, Ha Tinh, Quang Tri, Da Nang, Binh Dinh, Khanh Hoa,
    # Binh Thuan, Vung Tau, Ca Mau; roi 4 diem sat 4 ranh gioi -> ambiguous
    assert [pdp8_region(*p) for p in [(20.7, 106.8), (18.4, 105.9), (16.8, 107.3), (16.1, 108.25), (13.8, 109.2), (12.3, 109.2),
                                      (11.3, 108.9), (10.4, 107.2), (8.6, 104.8)]] == [
        "Bac Bo", "Bac Trung Bo", "Trung Trung Bo", "Trung Trung Bo", "Nam Trung Bo", "Nam Trung Bo", "Nam Trung Bo", "Nam Bo", "Nam Bo"]
    assert {pdp8_region(*p) for p in [(19.95, 106.0), (17.2, 106.95), (14.55, 109.08), (10.55, 107.6)]} == {"ambiguous"}
    # tu kiem tra: o pilot B (C1), F (C3) khop pilot_8site/results/coast_distance.csv
    pilot = pd.read_csv(os.path.join(ROOT, "pilot_8site", "results", "coast_distance.csv")).set_index("site")
    got = {r["id"]: r["coast_km"] for r in out}
    assert abs(got["C1"] - pilot.loc["B", "coast_km"]) < 0.06 and abs(got["C3"] - pilot.loc["F", "coast_km"]) < 0.06
    # tu kiem tra: diem M3B (M29) = trung binh khong trong so cua 36 tuabin OSM
    osm = pd.read_csv(os.path.join(HERE, "m3b_osm_nodes.csv"))
    assert osm.osm_id.is_unique and osm.cluster.value_counts().to_dict() == {"TPD1": 24, "TPD2": 12}
    m3b = c.set_index("id").loc["M3B"]
    assert (round(osm.lat.mean(), 4), round(osm.lon.mean(), 4)) == (m3b.lat, m3b.lon)
    pd.set_option("display.width", 200)
    print(pd.DataFrame(out).to_string(index=False))
    print(f"selftest: dat ({len(out)} ung vien, gwa={'co' if gwa else 'bo qua'})")
