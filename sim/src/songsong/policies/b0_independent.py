"""B0: today's default. Every site runs FULL until its battery is gone."""
import numpy as np

from songsong.policies.base import NetState
from songsong.types import Mode


class B0Independent:
    name = "B0"

    def decide(self, state: NetState) -> np.ndarray:
        return np.full(state.soc_wh.shape, int(Mode.FULL))
