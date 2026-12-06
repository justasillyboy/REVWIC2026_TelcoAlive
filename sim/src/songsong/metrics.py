"""Outcome metrics of one simulation run."""
from __future__ import annotations

import numpy as np

from songsong.simulate import SimResult


def people_hours(r: SimResult) -> float:
    return float(r.connected_pop.sum() * r.dt_h)


def _longest_dark_run_steps(cell_connected: np.ndarray) -> np.ndarray:
    dark = ~cell_connected
    run = np.zeros(dark.shape[1], dtype=int)
    best = np.zeros(dark.shape[1], dtype=int)
    for row in dark:
        run = np.where(row, run + 1, 0)
        best = np.maximum(best, run)
    return best


def people_dark_over(r: SimResult, hours: float = 24.0) -> float:
    """People in baseline-covered cells whose longest continuous outage exceeds `hours`."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, dtype=bool)
    long_dark = _longest_dark_run_steps(r.cell_connected) * r.dt_h > hours
    return float(r.pop[long_dark & base].sum())


def time_to_fraction(r: SimResult, frac: float = 0.9) -> float:
    """Hours until connected population is back to `frac` of baseline after first dropping below it."""
    share = r.connected_pop / r.baseline_pop if r.baseline_pop > 0 else np.ones_like(r.connected_pop)
    below = np.nonzero(share < frac)[0]
    if below.size == 0:
        return 0.0
    back = np.nonzero(share[below[0]:] >= frac)[0]
    return float(r.t_h[below[0] + back[0]]) if back.size else float("inf")


def site_switches(r: SimResult) -> np.ndarray:
    """Number of on<->off transitions per site over the run (start counts as off)."""
    on = (np.asarray(r.modes) != 0).astype(int)
    on = np.vstack([np.zeros((1, on.shape[1]), int), on])
    return np.abs(np.diff(on, axis=0)).sum(axis=0)


def p5_connected_hours(r: SimResult) -> float:
    """Connected hours of the person at the 5th percentile (population-weighted, baseline cells)."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, bool)
    hours = r.cell_connected.sum(axis=0)[base] * r.dt_h
    pop = r.pop[base]
    order = np.argsort(hours, kind="stable")
    cum = np.cumsum(pop[order]) / pop.sum()
    return float(hours[order][np.searchsorted(cum, 0.05 - 1e-12)])
