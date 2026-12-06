"""Read populated cells from WorldPop and group them into settlements.

Fallback for OSM hamlets: populated 100 m cells closer than `link_m` belong to the
same settlement (single-linkage via DBSCAN, min_samples=1).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import from_bounds
from sklearn.cluster import DBSCAN

from songsong.types import Region

_TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32648", always_xy=True)


def load_population(path: Path, region: Region) -> tuple[np.ndarray, np.ndarray]:
    """Return (lonlat (n,2) of cell centres, pop (n,)) for cells with pop > 0 in the bbox."""
    with rasterio.open(path) as src:
        win = from_bounds(*region.bbox, src.transform)
        a = src.read(1, window=win, boundless=True, fill_value=0).astype(float)
        tr = src.window_transform(win)
    a[~np.isfinite(a) | (a < 0)] = 0.0
    rows, cols = np.nonzero(a > 0)
    xs, ys = rasterio.transform.xy(tr, rows, cols)
    return np.c_[np.asarray(xs), np.asarray(ys)], a[rows, cols]


def cluster_settlements(lonlat: np.ndarray, link_m: float = 500.0) -> np.ndarray:
    x, y = _TO_UTM.transform(lonlat[:, 0], lonlat[:, 1])
    return DBSCAN(eps=link_m, min_samples=1).fit_predict(np.c_[x, y])


def settlement_centroids(lonlat: np.ndarray, pop: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Population-weighted centroid and total population per settlement label."""
    k = labels.max() + 1
    tot = np.bincount(labels, weights=pop, minlength=k)
    cx = np.bincount(labels, weights=pop * lonlat[:, 0], minlength=k) / tot
    cy = np.bincount(labels, weights=pop * lonlat[:, 1], minlength=k) / tot
    return np.c_[cx, cy], tot
