"""A policy maps the network state at one step to one Mode per site."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np


@dataclass
class NetState:
    t_h: float
    soc_wh: np.ndarray  # (n_sites,)
    alive: np.ndarray  # bool, battery above floor or never needed
    powered: np.ndarray  # bool, grid or generator present
    flood_eta_h: np.ndarray | None = None  # site-agent forecast of water at equipment (inf = none); None = no agents


class Policy(Protocol):
    name: str

    def decide(self, state: NetState) -> np.ndarray: ...
