"""Outage scenarios: when grid power or a generator returns to each site, initial charge.

Round-1 assumptions (design §8, plan Task 6): grid returns U(24, 96) h, hardened sites
twice as fast; a generator reaches 30% of sites at U(12, 60) h. Generator routing is
optimised in round 2, not here.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from songsong.config import PowerParams, ScenarioParams
from songsong.types import Site


@dataclass
class Scenario:
    horizon_h: float
    dt_h: float
    grid_restore_h: np.ndarray
    generator_arrival_h: np.ndarray
    initial_soc_wh: np.ndarray


def sample_scenario(sites: list[Site], sp: ScenarioParams, p: PowerParams, rng: np.random.Generator) -> Scenario:
    n = len(sites)
    restore = rng.uniform(*sp.restore_h_range, size=n)
    hardened = np.array([s.hardened for s in sites], dtype=bool)
    restore[hardened] *= sp.hardened_restore_factor
    gen = np.where(rng.random(n) < sp.gen_prob, rng.uniform(*sp.gen_h_range, size=n), np.inf)
    soc = rng.uniform(*p.initial_soc_range, size=n) * p.battery_wh
    return Scenario(sp.horizon_h, sp.dt_h, restore, gen, soc)
