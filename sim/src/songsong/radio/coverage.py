"""Coverage of populated cells by each site's low-band coverage layer.

Only populated WorldPop cells are evaluated: during an outage the question is whether
people can still reach the network, so empty cells do not matter.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.merge import merge

from songsong.config import PowerParams
from songsong.data.population import cluster_settlements, load_population
from songsong.radio.pathloss import C, R_EFF, hata_db, knife_edge_j_db
from songsong.types import Region, Site

_TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32648", always_xy=True)
LAYER_MHZ = {"LTE900": 900.0, "NR700": 700.0, "LTE1800": 1800.0, "LTE2100": 2100.0}


@dataclass
class CoverageMap:
    cov: np.ndarray  # bool (n_sites, n_cells)
    pop: np.ndarray  # float (n_cells,)
    hamlet: np.ndarray  # int (n_cells,), settlement label per cell
    site_ids: list[str]
    lonlat: np.ndarray  # (n_cells, 2)


def _coverage_mhz(site: Site) -> float:
    bands = [LAYER_MHZ[layer] for layer in site.layers if layer in LAYER_MHZ]
    return min(bands) if bands else 1800.0


def _diffraction_db(elev: np.ndarray, d_total: np.ndarray, f_mhz: float, h_tx: float, h_rx: float) -> np.ndarray:
    """Vectorised single-knife-edge loss; elev is (n_paths, n_samples) incl. both ends."""
    n = elev.shape[1]
    frac = np.linspace(0.0, 1.0, n)[1:-1]
    d1 = d_total[:, None] * frac[None, :]
    d2 = d_total[:, None] - d1
    z = elev[:, 1:-1] + d1 * d2 / (2.0 * R_EFF)
    tx = elev[:, :1] + h_tx
    rx = elev[:, -1:] + h_rx
    los = tx + (rx - tx) * frac[None, :]
    lam = C / (f_mhz * 1e6)
    v = (z - los) * np.sqrt(2.0 / lam * (1.0 / d1 + 1.0 / d2))
    vmax = v.max(axis=1)
    return np.array([knife_edge_j_db(x) if x > 0 else 0.0 for x in vmax])


def build_coverage(sites: list[Site], region: Region, dem_paths: list[Path], pop_path: Path,
                   hamlets_path: Path | None, p: PowerParams, max_range_km: float = 15.0,
                   n_samples: int = 64) -> CoverageMap:
    lonlat, pop = load_population(pop_path, region)
    hamlet = cluster_settlements(lonlat, link_m=500.0)
    srcs = [rasterio.open(x) for x in dem_paths]
    try:
        dem, tr = merge(srcs, bounds=region.bbox)
    finally:
        for s in srcs:
            s.close()
    dem = dem[0].astype(float)
    inv = ~tr

    def elev(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
        c, r = inv @ (lon, lat)
        r = np.clip(np.floor(r).astype(int), 0, dem.shape[0] - 1)
        c = np.clip(np.floor(c).astype(int), 0, dem.shape[1] - 1)
        return dem[r, c]

    cx, cy = _TO_UTM.transform(lonlat[:, 0], lonlat[:, 1])
    t = np.linspace(0.0, 1.0, n_samples)
    cov = np.zeros((len(sites), len(pop)), dtype=bool)
    budget = p.eirp_dbm - p.rx_threshold_dbm - p.link_margin_db  # max tolerable path loss
    for i, s in enumerate(sites):
        sx, sy = _TO_UTM.transform(s.lon, s.lat)
        d = np.hypot(cx - sx, cy - sy)
        near = np.nonzero(d <= max_range_km * 1000.0)[0]
        if near.size == 0:
            continue
        lon_path = s.lon + (lonlat[near, 0:1] - s.lon) * t[None, :]
        lat_path = s.lat + (lonlat[near, 1:2] - s.lat) * t[None, :]
        z = elev(lon_path, lat_path)
        f = _coverage_mhz(s)
        dd = np.maximum(d[near], 1.0)
        pl = np.array([hata_db(f, x / 1000.0, s.height_m, p.ue_height_m, p.hata_env) for x in dd])
        pl += _diffraction_db(z, dd, f, s.height_m, p.ue_height_m)
        cov[i, near] = pl <= budget
    return CoverageMap(cov=cov, pop=pop, hamlet=hamlet, site_ids=[s.site_id for s in sites], lonlat=lonlat)
