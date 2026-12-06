"""Song Song v1: v0 greedy plus energy pacing and priority for people dark the longest.

Design fixed before running (round-1 README, hypothesis 4):
- Pacing: watts switched on per step <= usable battery energy / hours until power is
  expected back (floored at 1 h). The best site is always allowed, so nobody is starved
  by rounding. expected_restore_h defaults to the scenario mean, not a tuned value.
- Priority: a cell's need is pop * (1 + hours dark so far / 6), so service rotates toward
  places that have waited longest. The policy remembers which cells it left dark.
"""
import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site

AGE_SCALE_H = 6.0


class SongSongPaced:
    name = "SongSong-v1"

    def __init__(self, cmap: CoverageMap, sites: list[Site], p: PowerParams, expected_restore_h: float = 60.0,
                 dt_h: float = 0.25, reserve_h: float = 6.0):
        self.cov = cmap.cov
        self.pop = np.where(cmap.cov.any(axis=0), cmap.pop, 0.0)
        self.watts = np.array([site_power_w(s, Mode.COVERAGE_ONLY, p) for s in sites])
        self.floor = p.battery_wh * (1.0 - p.battery_dod)
        self.expected_restore_h, self.dt_h, self.reserve_h = expected_restore_h, dt_h, reserve_h
        self.dark_h = np.zeros(self.pop.size)

    def decide(self, state: NetState) -> np.ndarray:
        served = self.cov[state.powered].any(axis=0)
        cand = state.alive & ~state.powered
        usable = np.maximum(state.soc_wh - self.floor, 0.0)
        budget_w = usable[cand].sum() / max(self.expected_restore_h - state.t_h, 1.0)
        life = usable / self.watts
        weight = np.minimum(1.0, life / self.reserve_h) / self.watts
        need = np.where(served, 0.0, self.pop * (1.0 + self.dark_h / AGE_SCALE_H))
        modes = np.full(state.soc_wh.shape, int(Mode.OFF))
        used_w = 0.0
        while cand.any():
            gain = self.cov @ need
            score = np.where(cand, gain * weight, -1.0)
            best = int(np.argmax(score))
            if gain[best] <= 0 or score[best] <= 0:
                break
            if used_w > 0 and used_w + self.watts[best] > budget_w:
                break
            modes[best] = int(Mode.COVERAGE_ONLY)
            used_w += self.watts[best]
            served |= self.cov[best]
            need[self.cov[best]] = 0.0
            cand[best] = False
        self.dark_h = np.where(served, 0.0, self.dark_h + self.dt_h)
        return modes
