"""Site flooding for the K3 "site agent" experiment (design 2026-12-09).

Valley-floor sites (low height above the local terrain minimum) may flood. Water starts
rising at `start_h` and reaches the equipment plinth at `reach_h`; from then the site is
dead for the rest of the horizon, grid or not. A site agent with a water sensor sees the
rise once it starts, so the centre learns `reach_h` from `start_h` on (`flood_eta`).
Off by default: round-1 results never pass a flood.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import minimum_filter


@dataclass
class FloodScenario:
    start_h: np.ndarray  # (n_sites,), inf = never floods
    reach_h: np.ndarray  # (n_sites,), water at equipment, inf = never


def valley_mask(dem: np.ndarray, rows: np.ndarray, cols: np.ndarray, window: int = 67,
                max_height_m: float = 20.0) -> np.ndarray:
    """True where the site stands < max_height_m above the lowest DEM cell in a window (67 px ~ 2 km at 30 m)."""
    low = minimum_filter(dem, size=window)
    return (dem[rows, cols] - low[rows, cols]) < max_height_m


def sample_floods(prone: np.ndarray, rng: np.random.Generator, prob: float = 0.5,
                  start_h: tuple[float, float] = (6, 36), rise_h: tuple[float, float] = (3, 10)) -> FloodScenario:
    n = prone.size
    hit = prone & (rng.random(n) < prob)
    start = np.where(hit, rng.uniform(*start_h, size=n), np.inf)
    reach = np.where(hit, start + rng.uniform(*rise_h, size=n), np.inf)
    return FloodScenario(start, reach)


def flood_eta(f: FloodScenario, t_h: float) -> np.ndarray:
    """What the site agents report at time t: reach time once water has started rising, else inf."""
    return np.where(t_h >= f.start_h, f.reach_h, np.inf)


def water_level_cm(f: FloodScenario, t_h: float, plinth_cm: float = 80.0) -> np.ndarray:
    """Linear rise from 0 at start to plinth height at reach; keeps rising after (sensor view)."""
    frac = (t_h - f.start_h) / np.maximum(f.reach_h - f.start_h, 1e-9)
    return np.where(t_h >= f.start_h, np.maximum(frac, 0.0) * plinth_cm, 0.0)
