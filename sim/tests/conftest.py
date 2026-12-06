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
