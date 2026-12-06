"""Path loss: Okumura-Hata (rural open) plus one dominant knife edge over the DEM profile.

Knife-edge per ITU-R P.526: J(v) = 6.9 + 20 log10(sqrt((v-0.1)^2 + 1) + v - 0.1) for v > -0.78.
Earth bulge uses k = 4/3.
"""
from __future__ import annotations

import math

import numpy as np

C = 299_792_458.0
R_EFF = 6_371_000.0 * 4.0 / 3.0


def hata_rural_db(f_mhz: float, d_km: float, hb_m: float, hm_m: float) -> float:
    lf = math.log10(f_mhz)
    a_hm = (1.1 * lf - 0.7) * hm_m - (1.56 * lf - 0.8)
    d = max(d_km, 0.1)
    urban = 69.55 + 26.16 * lf - 13.82 * math.log10(hb_m) - a_hm + (44.9 - 6.55 * math.log10(hb_m)) * math.log10(d)
    return urban - 4.78 * lf**2 + 18.33 * lf - 40.94


def knife_edge_j_db(v: float) -> float:
    if v <= -0.78:
        return 0.0
    return 6.9 + 20.0 * math.log10(math.sqrt((v - 0.1) ** 2 + 1.0) + v - 0.1)


def profile_diffraction_db(profile_m: np.ndarray, d_m: np.ndarray, f_mhz: float,
                           h_tx_m: float, h_rx_m: float) -> float:
    """Loss of the obstacle with the largest Fresnel parameter v, if it blocks line of sight."""
    if len(d_m) < 3:
        return 0.0
    total = d_m[-1]
    d1, d2 = d_m[1:-1], total - d_m[1:-1]
    z = profile_m[1:-1] + d1 * d2 / (2.0 * R_EFF)
    tx, rx = profile_m[0] + h_tx_m, profile_m[-1] + h_rx_m
    los = tx + (rx - tx) * d1 / total
    lam = C / (f_mhz * 1e6)
    v = (z - los) * np.sqrt(2.0 / lam * (1.0 / d1 + 1.0 / d2))
    vmax = float(v.max())
    # Hata is empirical and already contains near-ground effects; add diffraction only
    # when terrain actually cuts the line of sight, to avoid counting the ground twice.
    return knife_edge_j_db(vmax) if vmax > 0.0 else 0.0


def hata_db(f_mhz: float, d_km: float, hb_m: float, hm_m: float, env: str = "suburban") -> float:
    """Hata with an environment correction: 'open' (farmland) or 'suburban' (forested hills)."""
    if env == "open":
        return hata_rural_db(f_mhz, d_km, hb_m, hm_m)
    if env != "suburban":
        raise ValueError(f"unknown Hata environment {env!r}")
    lf = math.log10(f_mhz)
    urban = hata_rural_db(f_mhz, d_km, hb_m, hm_m) + 4.78 * lf**2 - 18.33 * lf + 40.94
    return urban - 2.0 * math.log10(f_mhz / 28.0) ** 2 - 5.4
