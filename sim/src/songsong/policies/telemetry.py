"""K3 as a data layer: what the centre knows about each site's battery.

Monitored sites (existing operator site monitoring, or a TelcoAlive add-on kit) report
their real state of charge. For the rest the centre only has a nominal guess (mean of the
initial-charge range) and subtracts what it commanded each step: the usual dead
reckoning when old batteries of unknown health sit behind no telemetry.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.types import Mode, Site


class PartialTelemetry:
    def __init__(self, inner, sites: list[Site], p: PowerParams, monitored: np.ndarray, dt_h: float = 0.25):
        self.inner, self.monitored, self.dt_h = inner, np.asarray(monitored, bool), dt_h
        self.name = f"{inner.name}@{100 * self.monitored.mean():.0f}%tele"
        self.power = np.array([[site_power_w(s, m, p) for m in Mode] for s in sites])
        self.est = np.full(len(sites), np.mean(p.initial_soc_range) * p.battery_wh)
        self.floor = p.battery_wh * (1.0 - p.battery_dod)
        self.last = np.zeros(len(sites), dtype=int)

    def decide(self, state: NetState) -> np.ndarray:
        if state.t_h > 0:
            used = np.where(state.powered, 0.0, self.power[np.arange(self.last.size), self.last]) * self.dt_h
            self.est = np.maximum(self.est - used, self.floor)
        seen = np.where(self.monitored, state.soc_wh, self.est)
        modes = np.asarray(self.inner.decide(replace(state, soc_wh=seen)), dtype=int)
        self.last = np.where(state.alive | state.powered, modes, int(Mode.OFF))
        return modes
