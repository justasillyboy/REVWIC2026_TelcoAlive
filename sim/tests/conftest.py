import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from songsong.types import Region, Site


def _write(path, arr, lon0, lat1, res):
    with rasterio.open(path, "w", driver="GTiff", height=arr.shape[0], width=arr.shape[1], count=1,
                       dtype="float32", crs="EPSG:4326", transform=from_origin(lon0, lat1, res, res)) as dst:
        dst.write(arr.astype("float32"), 1)


@pytest.fixture
def tiny_inputs(tmp_path):
    """Flat 0 m DEM; three populated cells; two sites, one far away (out of range)."""
    region = Region("tiny", (104.30, 22.20, 104.32, 22.22), 100)
    dem = tmp_path / "dem.tif"
    _write(dem, np.zeros((80, 80)), 104.29, 22.23, 0.0005)
    pop = np.zeros((20, 20))
    pop[5, 5], pop[10, 10], pop[15, 15] = 10, 20, 30
    pop_path = tmp_path / "pop.tif"
    _write(pop_path, pop, 104.30, 22.22, 0.001)
    sites = [Site("A-0", "Viettel", 104.31, 22.21, 30, ("LTE900",), False, True),
             Site("B-0", "VNPT", 105.50, 22.21, 30, ("LTE900",), False, True)]
    return region, sites, [dem], pop_path


# ---- tiny simulation world (Task 6/7) ----
from pathlib import Path as _Path

from songsong.config import load_config as _load_config
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode

P = _load_config(_Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml").power


def tiny_world():
    """3 sites, 4 cells, pop [100, 50, 0, 30]; cell 3 is covered by nobody.

    site0 (Viettel) covers cells 0,1; site1 (VNPT) covers cell 0; site2 (Viettel) covers cell 2.
    """
    cov = np.array([[1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0]], dtype=bool)
    cmap = CoverageMap(cov=cov, pop=np.array([100.0, 50.0, 0.0, 30.0]), hamlet=np.array([0, 1, 1, 2]),
                       site_ids=["s0", "s1", "s2"], lonlat=np.zeros((4, 2)))
    sites = [Site("s0", "Viettel", 0, 0, 30, ("LTE900",), False, True),
             Site("s1", "VNPT", 0, 0, 30, ("LTE900",), False, True),
             Site("s2", "Viettel", 0, 0, 30, ("LTE900",), False, True)]
    return cmap, sites


class AllFull:
    name = "all-full"

    def decide(self, state):
        return np.full(state.soc_wh.shape, Mode.FULL)


class AllOff:
    name = "all-off"

    def decide(self, state):
        return np.full(state.soc_wh.shape, Mode.OFF)


class OnlySite:
    def __init__(self, i):
        self.i, self.name = i, f"only-{i}"

    def decide(self, state):
        m = np.full(state.soc_wh.shape, Mode.OFF)
        m[self.i] = Mode.COVERAGE_ONLY
        return m
