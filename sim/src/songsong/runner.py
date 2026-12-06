"""Monte Carlo over outage scenarios: every policy sees the same scenario for a given seed."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from songsong.config import Config
from songsong.metrics import (_longest_dark_run_steps, p5_connected_hours, people_dark_over, people_hours,
                              site_switches, time_to_fraction)
from songsong.policies.b0_independent import B0Independent
from songsong.policies.b1_static import B1Static
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.greedy import SongSongGreedy
from songsong.policies.duty import SongSongDuty
from songsong.policies.paced import SongSongPaced
from songsong.radio.coverage import CoverageMap
from songsong.scenario import sample_scenario
from songsong.simulate import SimResult, simulate
from songsong.types import Mode, Site


@dataclass
class World:
    sites: list[Site]
    cmap: CoverageMap


PolicyFactory = Callable[[World, Config], object]
DEFAULT_POLICIES: dict[str, PolicyFactory] = {
    "B0": lambda w, c: B0Independent(),
    "B1": lambda w, c: B1Static(),
    "B2-site": lambda w, c: B2ManualRotation(w.sites, 6.0, Mode.FULL),
    "B2": lambda w, c: B2ManualRotation(w.sites, 6.0, Mode.COVERAGE_ONLY),
    "SongSong-v0": lambda w, c: SongSongGreedy(w.cmap, w.sites, c.power),
    "SongSong-v1": lambda w, c: SongSongPaced(w.cmap, w.sites, c.power,
                                              expected_restore_h=sum(c.scenario.restore_h_range) / 2,
                                              dt_h=c.scenario.dt_h),
    "SongSong-v2": lambda w, c: SongSongDuty(w.cmap, w.sites, c.power,
                                             expected_restore_h=sum(c.scenario.restore_h_range) / 2,
                                             dt_h=c.scenario.dt_h),
}


def hamlets_dark_over(r: SimResult, hamlet: np.ndarray, hours: float = 24.0) -> int:
    """Settlements where more than half of the baseline-covered people were dark > `hours` in a row."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, bool)
    long_dark = (_longest_dark_run_steps(r.cell_connected) * r.dt_h > hours) & base
    tot = np.bincount(hamlet, weights=r.pop * base, minlength=hamlet.max() + 1)
    dark = np.bincount(hamlet, weights=r.pop * long_dark, minlength=hamlet.max() + 1)
    return int(((tot > 0) & (dark > 0.5 * tot)).sum())


def run_experiment(world: World, cfg: Config, factories: dict[str, PolicyFactory], seeds: list[int],
                   keep: set[int] | None = None) -> pd.DataFrame | tuple[pd.DataFrame, dict]:
    rows, kept = [], {}
    for seed in seeds:
        scen = sample_scenario(world.sites, cfg.scenario, cfg.power, np.random.default_rng(seed))
        scen_hash = hashlib.sha256(np.concatenate([scen.grid_restore_h, scen.generator_arrival_h,
                                                   scen.initial_soc_wh]).tobytes()).hexdigest()[:12]
        for name, make in factories.items():
            r = simulate(world.cmap, world.sites, scen, make(world, cfg), cfg.power)
            rows.append({"seed": seed, "policy": name, "people_hours": people_hours(r),
                         "people_dark_24h": people_dark_over(r, 24.0),
                         "hamlets_dark_24h": hamlets_dark_over(r, world.cmap.hamlet, 24.0),
                         "t90_h": time_to_fraction(r, 0.9), "baseline_pop": r.baseline_pop,
                         "max_people_hours": r.baseline_pop * scen.horizon_h,
                         "switches_median": float(np.median(sw := site_switches(r))), "switches_max": int(sw.max()),
                         "p5_connected_h": p5_connected_hours(r), "scenario_hash": scen_hash})
            if keep and seed in keep:
                kept[(seed, name)] = r
    df = pd.DataFrame(rows)
    return (df, kept) if keep else df


def _boot_ci(x: np.ndarray, rng: np.random.Generator, n: int = 2000) -> tuple[float, float]:
    means = rng.choice(x, size=(n, x.size), replace=True).mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    out = {}
    for name, g in df.groupby("policy", sort=False):
        lo, hi = _boot_ci(g["people_hours"].to_numpy(), rng)
        out[name] = {"people_hours": g["people_hours"].mean(), "ph_ci_low": lo, "ph_ci_high": hi,
                     "ph_share_pct": 100 * (g["people_hours"] / g["max_people_hours"]).mean(),
                     "people_dark_24h": g["people_dark_24h"].mean(),
                     "hamlets_dark_24h": g["hamlets_dark_24h"].mean(),
                     "t90_h_median": g["t90_h"].median(),
                     "p5_connected_h": g["p5_connected_h"].mean(),
                     "switches_median": g["switches_median"].median(),
                     "switches_max": g["switches_max"].max()}
    s = pd.DataFrame(out).T
    s["delta_vs_B2_pct"] = 100 * (s["people_hours"] / s.loc["B2", "people_hours"] - 1) if "B2" in s.index else np.nan
    return s
