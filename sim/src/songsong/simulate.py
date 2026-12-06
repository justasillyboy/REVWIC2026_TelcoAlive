"""Step the network through an outage under a policy.

A cell is connected when at least one on-air site of ANY operator covers it (inter-
operator roaming, Thông tư 14/2025 Đ9.1.g). Sites with grid or generator power are
forced to FULL and draw no battery. Metrics only count cells covered when every site
is up (`baseline`), so places with no signal even on a normal day are not blamed on
the policy.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w, step_battery
from songsong.policies.base import NetState, Policy
from songsong.radio.coverage import CoverageMap
from songsong.scenario import Scenario
from songsong.types import Mode, Site


@dataclass
class SimResult:
    t_h: np.ndarray
    dt_h: float
    cell_connected: np.ndarray  # bool (n_steps, n_cells), baseline cells only can be True
    pop: np.ndarray
    connected_pop: np.ndarray  # (n_steps,)
    modes: np.ndarray  # (n_steps, n_sites)
    baseline_pop: float
    baseline: np.ndarray | None = None  # bool (n_cells,), covered when every site is up


def simulate(cmap: CoverageMap, sites: list[Site], scen: Scenario, policy: Policy, p: PowerParams,
             min_on_h: float = 1.0) -> SimResult:
    """min_on_h: a site switched on stays on at least this long (unless powered or dead), for every policy."""
    n_steps = int(round(scen.horizon_h / scen.dt_h))
    n_sites = len(sites)
    base = cmap.cov.any(axis=0)
    floor = np.full(n_sites, p.battery_wh * (1.0 - p.battery_dod))
    soc = scen.initial_soc_wh.astype(float).copy()
    alive = soc > floor
    power_table = np.array([[site_power_w(s, m, p) for m in Mode] for s in sites])  # (n_sites, 4)
    modes_log = np.zeros((n_steps, n_sites), dtype=int)
    cell_conn = np.zeros((n_steps, cmap.pop.size), dtype=bool)
    t_h = np.arange(n_steps) * scen.dt_h
    min_steps = max(1, int(round(min_on_h / scen.dt_h)))
    on_left = np.zeros(n_sites, dtype=int)
    prev_mode = np.zeros(n_sites, dtype=int)
    for k, t in enumerate(t_h):
        powered = (t >= scen.grid_restore_h) | (t >= scen.generator_arrival_h)
        modes = np.asarray(policy.decide(NetState(float(t), soc.copy(), alive.copy(), powered.copy())), dtype=int)
        held = (on_left > 0) & (modes == int(Mode.OFF)) & alive & ~powered
        modes = np.where(held, prev_mode, modes)  # keep the minimum on-window
        modes = np.where(powered, int(Mode.FULL), modes)
        modes = np.where(~powered & ~alive, int(Mode.OFF), modes)
        switched_on = (modes != int(Mode.OFF)) & (prev_mode == int(Mode.OFF)) & ~powered
        on_left = np.where(switched_on, min_steps - 1, np.maximum(on_left - 1, 0))
        on_left = np.where(modes == int(Mode.OFF), 0, on_left)
        draw = np.where(powered, 0.0, power_table[np.arange(n_sites), modes])
        soc, still = step_battery(soc, draw, scen.dt_h, floor)
        alive = alive & still
        on_air = powered | (alive & (modes != int(Mode.OFF)))
        cell_conn[k] = cmap.cov[on_air].any(axis=0) & base
        modes_log[k] = np.where(on_air, modes, int(Mode.OFF))
        prev_mode = np.where(on_air, modes, int(Mode.OFF))
    connected_pop = (cell_conn * cmap.pop).sum(axis=1)
    return SimResult(t_h, scen.dt_h, cell_conn, cmap.pop, connected_pop, modes_log, float(cmap.pop[base].sum()), base)
