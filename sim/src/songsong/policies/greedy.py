"""Song Song v0: greedy rotation by people newly served per watt, favouring full batteries.

Each step: cells already served by powered sites are removed; then sites are picked one at
a time by  gain * min(1, life / reserve_h) / power, where gain is the population in still-
unserved baseline cells the site covers and life is the hours its battery lasts at
COVERAGE_ONLY. Picked sites run COVERAGE_ONLY, the rest are OFF. Rotation emerges as
batteries drain unevenly.
"""
import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site


class SongSongGreedy:
    name = "SongSong-v0"

    def __init__(self, cmap: CoverageMap, sites: list[Site], p: PowerParams, reserve_h: float = 6.0):
        self.cov = cmap.cov
        self.pop = np.where(cmap.cov.any(axis=0), cmap.pop, 0.0)
        self.watts = np.array([site_power_w(s, Mode.COVERAGE_ONLY, p) for s in sites])
        self.floor = p.battery_wh * (1.0 - p.battery_dod)
        self.reserve_h = reserve_h

    def decide(self, state: NetState) -> np.ndarray:
        need = self.pop.copy()
        need[self.cov[state.powered].any(axis=0)] = 0.0
        life = np.maximum(state.soc_wh - self.floor, 0.0) / self.watts
        weight = np.minimum(1.0, life / self.reserve_h) / self.watts
        cand = state.alive & ~state.powered
        modes = np.full(state.soc_wh.shape, int(Mode.OFF))
        while cand.any():
            gain = self.cov @ need
            score = np.where(cand, gain * weight, -1.0)
            best = int(np.argmax(score))
            if gain[best] <= 0 or score[best] <= 0:
                break
            modes[best] = int(Mode.COVERAGE_ONLY)
            need[self.cov[best]] = 0.0
            cand[best] = False
        return modes
