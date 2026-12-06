"""K1 dependency map: who depends on which site."""
import numpy as np

from songsong.radio.coverage import CoverageMap


def sole_server_pop(cmap: CoverageMap) -> np.ndarray:
    """Population that only this site covers (no other site of any operator), per site."""
    n = cmap.cov.sum(axis=0)
    only = cmap.cov & (n == 1)[None, :]
    return (only * cmap.pop[None, :]).sum(axis=1).astype(float)
