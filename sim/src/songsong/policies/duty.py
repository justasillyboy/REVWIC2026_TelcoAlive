"""Song Song v2: per-site duty cycling plus priority for people dark the longest.

Design fixed before running (ledger, Task 8b): v1 paced the whole region, so when energy
was plentiful a site that alone serves a hamlet still ran non-stop until empty, leaving
the hamlet dark for one long stretch. v2 paces each site instead:
- duty f_i = min(1, battery hours left at COVERAGE_ONLY / hours until power is expected);
- each step a site earns f_i * dt of "on credit" (capped at 2 h) and may be switched on
  only with at least dt of credit; being on spends dt.
- among eligible sites, pick greedily by aged need per watt (as v1, no global budget).
- a site switched on stays on for at least `min_on_h` (default 1 h; added after review:
  without it v2 toggled sites up to 88 times in 72 h, 15-minute windows).
"""
import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site

AGE_SCALE_H = 6.0
CREDIT_CAP_H = 2.0


class SongSongDuty:
    name = "SongSong-v2"

    def __init__(self, cmap: CoverageMap, sites: list[Site], p: PowerParams, expected_restore_h: float = 60.0,
                 dt_h: float = 0.25, reserve_h: float = 6.0, min_on_h: float = 1.0):
        self.cov = cmap.cov
        self.pop = np.where(cmap.cov.any(axis=0), cmap.pop, 0.0)
        self.watts = np.array([site_power_w(s, Mode.COVERAGE_ONLY, p) for s in sites])
        self.floor = p.battery_wh * (1.0 - p.battery_dod)
        self.expected_restore_h, self.dt_h, self.reserve_h = expected_restore_h, dt_h, reserve_h
        self.dark_h = np.zeros(self.pop.size)
        self.credit = np.full(len(sites), dt_h)
        self.min_steps = max(1, int(round(min_on_h / dt_h)))
        self.on_left = np.zeros(len(sites), dtype=int)

    def decide(self, state: NetState) -> np.ndarray:
        usable = np.maximum(state.soc_wh - self.floor, 0.0)
        life = usable / self.watts
        duty = np.minimum(1.0, life / max(self.expected_restore_h - state.t_h, 1.0))
        self.credit = np.minimum(self.credit + duty * self.dt_h, CREDIT_CAP_H)
        served = self.cov[state.powered].any(axis=0)
        weight = np.minimum(1.0, life / self.reserve_h) / self.watts
        need = np.where(served, 0.0, self.pop * (1.0 + self.dark_h / AGE_SCALE_H))
        modes = np.full(state.soc_wh.shape, int(Mode.OFF))
        # a site switched on recently keeps running until its minimum on-window ends
        hold = (self.on_left > 0) & state.alive & ~state.powered
        self.on_left[~hold] = 0
        for k in np.flatnonzero(hold):
            modes[k] = int(Mode.COVERAGE_ONLY)
            self.credit[k] -= self.dt_h
            self.on_left[k] -= 1
            served |= self.cov[k]
            need[self.cov[k]] = 0.0
        cand = state.alive & ~state.powered & ~hold & (self.credit >= self.dt_h - 1e-9)
        while cand.any():
            gain = self.cov @ need
            score = np.where(cand, gain * weight, -1.0)
            best = int(np.argmax(score))
            if gain[best] <= 0 or score[best] <= 0:
                break
            modes[best] = int(Mode.COVERAGE_ONLY)
            self.credit[best] -= self.dt_h
            self.on_left[best] = self.min_steps - 1
            served |= self.cov[best]
            need[self.cov[best]] = 0.0
            cand[best] = False
        self.dark_h = np.where(served, 0.0, self.dark_h + self.dt_h)
        return modes
