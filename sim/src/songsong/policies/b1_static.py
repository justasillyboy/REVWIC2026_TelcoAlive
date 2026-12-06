"""B1: static rule. Every site drops its 5G layer and keeps one low-band LTE carrier."""
import numpy as np

from songsong.policies.base import NetState
from songsong.types import Mode


class B1Static:
    name = "B1"

    def decide(self, state: NetState) -> np.ndarray:
        return np.full(state.soc_wh.shape, int(Mode.COVERAGE_ONLY))
