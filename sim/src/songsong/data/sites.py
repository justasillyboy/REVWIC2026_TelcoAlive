"""Build per-operator base-station sites from OpenCelliD, or synthesise them.

OpenCelliD logs cells, not towers: cells of the same operator within 50 m are merged
into one site. Co-located cells of different operators stay separate sites (each
operator owns and powers its own equipment). Only LTE/NR rows are kept: Vietnam
switched 2G off in 2024 and 3G is being phased out.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from sklearn.cluster import DBSCAN

from songsong.types import Region, Site

MNC_OPERATOR = {1: "MobiFone", 2: "VNPT", 4: "Viettel"}
MERGE_M = 50.0
DEFAULT_HEIGHT_M = 30.0
_TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32648", always_xy=True)


def _in_bbox(lon, lat, region: Region):
    lon0, lat0, lon1, lat1 = region.bbox
    return (lon >= lon0) & (lon <= lon1) & (lat >= lat0) & (lat <= lat1)


OCID_COLUMNS = ["radio", "mcc", "net", "area", "cell", "unit", "lon", "lat", "range", "samples",
                "changeable", "created", "updated", "averageSignal"]


def load_opencellid(csv_path: Path, region: Region) -> list[Site]:
    """Read an OpenCelliD export; country exports have no header row, samples may."""
    with pd.io.common.get_handle(csv_path, "r", compression="infer") as h:
        first = h.handle.readline()
    has_header = first.startswith("radio")
    df = pd.read_csv(csv_path, header=0 if has_header else None, names=None if has_header else OCID_COLUMNS)
    df = df[(df["mcc"] == 452) & df["net"].isin(MNC_OPERATOR) & df["radio"].isin(["LTE", "NR"])]
    df = df.dropna(subset=["lon", "lat"])
    df = df[_in_bbox(df["lon"], df["lat"], region)]
    sites: list[Site] = []
    for net, g in df.groupby("net", sort=True):
        op = MNC_OPERATOR[int(net)]
        x, y = _TO_UTM.transform(g["lon"].to_numpy(), g["lat"].to_numpy())
        labels = DBSCAN(eps=MERGE_M, min_samples=1).fit_predict(np.c_[x, y])
        for k in sorted(set(labels)):
            cells = g[labels == k]
            layers = {"LTE1800"}  # OpenCelliD has no band; assumption recorded in MANIFEST
            if (cells["radio"] == "NR").any():
                layers.add("NR3500")
            sites.append(Site(
                site_id=f"{op}-{len(sites):04d}", operator=op,
                lon=float(cells["lon"].mean()), lat=float(cells["lat"].mean()),
                height_m=DEFAULT_HEIGHT_M, layers=tuple(sorted(layers)),
                hardened=False, synthetic=False,
            ))
    return sites


def synthesize_sites(region: Region, pop_lonlat: np.ndarray, pop: np.ndarray,
                     n_per_operator: dict[str, int], rng: np.random.Generator) -> list[Site]:
    """Place sites near populated cells, probability ~ sqrt(pop), with ~1 km jitter."""
    lon0, lat0, lon1, lat1 = region.bbox
    w = np.sqrt(np.clip(pop, 0, None))
    w = w / w.sum()
    sites: list[Site] = []
    for op in sorted(n_per_operator):
        idx = rng.choice(len(pop), size=n_per_operator[op], p=w)
        for i in idx:
            lon = float(np.clip(pop_lonlat[i, 0] + rng.normal(0, 0.01), lon0, lon1))
            lat = float(np.clip(pop_lonlat[i, 1] + rng.normal(0, 0.01), lat0, lat1))
            sites.append(Site(f"{op}-S{len(sites):04d}", op, lon, lat, DEFAULT_HEIGHT_M,
                              ("LTE900", "LTE1800"), False, True))
    return sites


NR_LAYER = {"Viettel": "NR2600", "VNPT": "NR3500", "MobiFone": "NR3500"}


def synthesize_nr_layers(sites: list[Site], nr_fraction: dict[str, float],
                         rng: np.random.Generator) -> list[Site]:
    out = []
    for s in sites:
        if not s.has_nr and rng.random() < nr_fraction.get(s.operator, 0.0):
            s = replace(s, layers=tuple(sorted(set(s.layers) | {NR_LAYER[s.operator]})), synthetic=True)
        out.append(s)
    return out


def synthesize_hardened(sites: list[Site], settlement_lonlat: np.ndarray) -> list[Site]:
    """Mark the nearest site to each settlement as disaster-hardened (Thông tư 14/2025 Đ11.2.b)."""
    if not sites:
        return []
    xs, ys = _TO_UTM.transform(np.array([s.lon for s in sites]), np.array([s.lat for s in sites]))
    px, py = _TO_UTM.transform(settlement_lonlat[:, 0], settlement_lonlat[:, 1])
    nearest = {int(np.argmin((xs - a) ** 2 + (ys - b) ** 2)) for a, b in zip(px, py)}
    return [replace(s, hardened=True) if i in nearest else s for i, s in enumerate(sites)]
