"""v4 rescue layer (design 2026-12-13): NR700 deployment, NR700 coverage, essential facilities, metrics.

A hamlet (500 m settlement cluster, `cmap.hamlet`) has a rescue channel at a step when one of
its cells has LTE, or when its cells reached only by NR700 hold enough 5G phones that at
least one is there with probability >= 50 %: 1 - exp(-s * m * pop) >= 0.5, i.e.
s * m * pop >= ln 2 (s = share of people with a 5G phone, m = phones per person).
"""
from __future__ import annotations

import hashlib
from dataclasses import replace
from pathlib import Path

import numpy as np

from songsong.data.population import cluster_settlements
from songsong.metrics import _longest_dark_run_steps
from songsong.simulate import SimResult
from songsong.types import Site

LN2 = float(np.log(2.0))
# OpenStreetMap (ODbL), Overpass query 13/12/2026, bbox of configs/baoyen_yagi.yaml. The only
# health facilities OSM has in the box; commune health stations are not mapped.
OSM_HOSPITALS = {"Bệnh viện ĐKKV Quang Bình": (104.5902, 22.4081), "TTYT khu vực Bảo Yên": (104.4800, 22.2281)}

DEPLOYMENTS = {"none": (), "A": ("VNPT",), "B": ("VNPT", "Viettel")}


def with_nr700(sites: list[Site], operators: tuple[str, ...]) -> list[Site]:
    """Every site of the given operators gets an NR700 layer (VNPT 700 MHz project 2026-27 incl. Lào Cai)."""
    return [replace(s, layers=tuple(sorted(set(s.layers) | {"NR700"}))) if s.operator in operators else s
            for s in sites]


def nr_coverage(sites: list[Site], cfg, root: Path, n_cells: int) -> np.ndarray:
    """(n_sites, n_cells) coverage of each site's NR700 carrier; all False for sites without one."""
    from songsong.cache import coverage_cache_key
    from songsong.data import fetch
    from songsong.radio.coverage import build_coverage

    nr = [i for i, s in enumerate(sites) if s.has_nr700]
    if not nr:
        return np.zeros((len(sites), n_cells), bool)
    raw = root / "data" / "raw"
    dems = [raw / f"{n}.tif" for n in fetch.dem_tile_names(cfg.region)]
    pop_path = raw / "vnm_ppp_2020_constrained.tif"
    sites_csv = root / "data" / "cache" / f"sites_{cfg.region.name}.csv"
    key = coverage_cache_key(cfg.region, cfg.power, sites_csv, dems, pop_path)
    tag = hashlib.sha256((key + "|NR700|" + ",".join(sites[i].site_id for i in nr)).encode()).hexdigest()[:16]
    cache = root / "data" / "cache" / f"coverage_nr700_{cfg.region.name}_{tag}.npz"
    if cache.exists():
        return np.load(cache)["cov"]
    only = [replace(sites[i], layers=("NR700",)) for i in nr]
    sub = build_coverage(only, cfg.region, dems, pop_path, None, cfg.power).cov
    assert sub.shape[1] == n_cells
    cov = np.zeros((len(sites), n_cells), bool)
    cov[nr] = sub
    np.savez_compressed(cache, cov=cov)
    return cov


def facility_cells(lonlat: np.ndarray, pop: np.ndarray) -> tuple[np.ndarray, list[str]]:
    """Commune health stations ~ the most populated cell of each 2.5 km cluster (proxy, ~commune
    level, 27 clusters) plus the cell nearest each OSM hospital. Returns unique cell indices, labels."""
    lab = cluster_settlements(lonlat, link_m=2500.0)
    cells, names = [], []
    for k in range(lab.max() + 1):
        idx = np.flatnonzero(lab == k)
        cells.append(int(idx[np.argmax(pop[idx])]))
        names.append(f"Trạm y tế (xấp xỉ) cụm {k}")
    for name, (lon, lat) in OSM_HOSPITALS.items():
        d = np.hypot((lonlat[:, 0] - lon) * np.cos(np.deg2rad(lat)), lonlat[:, 1] - lat)
        cells.append(int(np.argmin(d)))
        names.append(name)
    out, seen = [], set()
    for c, n in zip(cells, names):
        if c not in seen:
            seen.add(c)
            out.append((c, n))
    return np.array([c for c, _ in out]), [n for _, n in out]


# ---------------- metrics ----------------

def _nr_only(r: SimResult) -> np.ndarray:
    if r.cell_connected_nr is None:
        return np.zeros_like(r.cell_connected)
    return r.cell_connected_nr & ~r.cell_connected


def mixed_people_hours(r: SimResult, s: float) -> float:
    """Everyone in LTE cells, plus 5G-phone holders (share s) in cells reached only by NR700."""
    return float(((r.cell_connected + s * _nr_only(r)) * r.pop).sum() * r.dt_h)


def dark_over_4g(r: SimResult, s: float, hours: float = 24.0) -> float:
    """People with a 4G-only phone (1 - s) whose longest LTE outage exceeds `hours` (equity guard)."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, bool)
    long_dark = _longest_dark_run_steps(r.cell_connected) * r.dt_h > hours
    return float((1 - s) * r.pop[long_dark & base].sum())


def hamlet_channel(r: SimResult, hamlet: np.ndarray, s: float, m: float = 0.8) -> np.ndarray:
    """bool (n_steps, n_hamlets): rescue channel per hamlet (module docstring)."""
    k = hamlet.max() + 1
    onehot = np.zeros((hamlet.size, k))
    onehot[np.arange(hamlet.size), hamlet] = 1.0
    lte = (r.cell_connected.astype(float) @ onehot) > 0
    phones = s * m * ((_nr_only(r) * r.pop) @ onehot)
    return lte | (phones >= LN2)


def rescue_dark_over(r: SimResult, hamlet: np.ndarray, s: float, m: float = 0.8, hours: float = 24.0) -> float:
    """People living in hamlets (with baseline coverage) that lose their rescue channel for more than `hours`."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, bool)
    ch = hamlet_channel(r, hamlet, s, m)
    long_dark = _longest_dark_run_steps(ch) * r.dt_h > hours
    hpop = np.bincount(hamlet, weights=r.pop * base, minlength=ch.shape[1])
    covered = np.bincount(hamlet, weights=base.astype(float), minlength=ch.shape[1]) > 0
    return float(hpop[long_dark & covered].sum())


def facility_hours(r: SimResult, cells: np.ndarray) -> np.ndarray:
    """Hours with a channel (LTE, or NR700 assuming staff have a 5G device) at each facility with baseline coverage."""
    base = r.baseline if r.baseline is not None else np.ones(r.pop.size, bool)
    cells = cells[base[cells]]
    nr = r.cell_connected_nr if r.cell_connected_nr is not None else np.zeros_like(r.cell_connected)
    return (r.cell_connected[:, cells] | nr[:, cells]).sum(axis=0) * r.dt_h
