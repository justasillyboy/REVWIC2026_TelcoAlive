"""B2: manual rotating broadcast as agreed by operators (bão Wipha, Thanh Hóa 7/2025).

Operators take turns of `block_h` hours in a fixed order; the operator on turn keeps its
sites on (`on_mode`), every other site is off and its users roam. Operators with no site
in the region are skipped. `on_mode=FULL` models whole-site switching ("B2-site").
"""
import numpy as np

from songsong.policies.base import NetState
from songsong.types import Mode, Site

ORDER = ("Viettel", "VNPT", "MobiFone")


class B2ManualRotation:
    def __init__(self, sites: list[Site], block_h: float = 6.0, on_mode: Mode = Mode.COVERAGE_ONLY):
        self.ops = np.array([s.operator for s in sites])
        self.turns = [op for op in ORDER if op in set(self.ops)]
        self.block_h, self.on_mode = block_h, int(on_mode)
        self.name = "B2" if on_mode == Mode.COVERAGE_ONLY else "B2-site"

    def decide(self, state: NetState) -> np.ndarray:
        op = self.turns[int(state.t_h // self.block_h) % len(self.turns)]
        return np.where(self.ops == op, self.on_mode, int(Mode.OFF))
