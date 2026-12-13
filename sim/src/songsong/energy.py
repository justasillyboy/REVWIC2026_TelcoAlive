"""Site power per operating mode and a floor-limited battery."""
from __future__ import annotations

import numpy as np

from songsong.config import PowerParams
from songsong.types import Mode, Site


def site_power_w(site: Site, mode: Mode, p: PowerParams) -> float:
    """Power per mode. lte_sector_w is one LTE carrier on one sector.

    COVERAGE_ONLY keeps the low-band carrier on every sector (so its footprint equals the
    coverage map, which is built from the low band) and switches off the capacity layers:
    higher LTE carriers and NR. FULL lights every LTE carrier on every sector plus NR.
    """
    if mode == Mode.OFF:
        return 0.0
    if mode == Mode.RELAY:
        return p.relay_w
    if mode == Mode.NR_LEAN:
        from songsong.nrlean import nr_lean_ratio
        if not site.has_nr700:
            return float("nan")  # not available; the simulator refuses it
        ratio = nr_lean_ratio(p.emergency_load, p.nr_lean_sleep) * p.nr_mimo_factor
        return p.site_overhead_w + p.sectors_per_site * p.lte_sector_w * ratio
    lte_carriers = max(1, sum(layer.startswith("LTE") for layer in site.layers))
    if mode == Mode.COVERAGE_ONLY:
        return p.site_overhead_w + p.sectors_per_site * p.lte_sector_w
    nr = p.sectors_per_site * p.nr_aau_w_full if site.has_nr else 0.0
    if mode == Mode.NR_NES:
        nr *= p.nr_nes_factor
    return p.site_overhead_w + p.sectors_per_site * lte_carriers * p.lte_sector_w + nr


def step_battery(soc_wh: np.ndarray, power_w: np.ndarray, dt_h: float,
                 floor_wh: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Discharge for one step. A site that would cross its floor ends at the floor, dead.

    A site drawing no power stays alive even at the floor (it is simply switched off).
    """
    want = soc_wh - power_w * dt_h
    dies = (power_w > 0) & (want <= floor_wh)
    return np.maximum(want, floor_wh), ~dies
