"""Mountain disaster stress cases (design 2026-12-09): what else goes wrong besides the grid.

Each hazard is a pure function that edits a scenario or returns site-level arrays; the
simulator applies them through `Hazards`. Nothing here is used by round-1 results.

- backhaul: sites reach the core through a microwave tree per operator. A site serves users
  only if every ancestor up to a hub is on air (a site switched OFF, dead or destroyed cuts its
  subtree). Hubs = the operator's hardened sites (fibre points), else its most central site.
- landslide: sites on steep ground are destroyed at a random time (dead for the rest, grid or not).
- flood: valley-floor sites drown (see hazard.py).
- long_outage: grid returns after 48-168 h instead of 24-96 h.
- no_generator: roads cut, generators reach 10 % of sites after 24-72 h.
- old_batteries: usable energy is 40-100 % of nominal (unknown battery health).
- storm_track: the grid fails site by site as the storm crosses from east to west over 12 h.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from songsong.hazard import FloodScenario, sample_floods
from songsong.scenario import Scenario
from songsong.types import Site

R_EARTH_M = 6_371_000.0


@dataclass
class Hazards:
    dead_from_h: np.ndarray  # (n,), inf = never destroyed/drowned
    outage_start_h: np.ndarray  # (n,), grid lost at this time (0 = at start)
    parent: np.ndarray | None = None  # (n,), -1 = hub; None = no backhaul model
    flood: FloodScenario | None = None  # for policies that read flood_eta

    @staticmethod
    def none(n: int) -> "Hazards":
        return Hazards(np.full(n, np.inf), np.zeros(n))


def _dist_m(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    lat = np.deg2rad((a[:, None, 1] + b[None, :, 1]) / 2)
    dx = np.deg2rad(a[:, None, 0] - b[None, :, 0]) * np.cos(lat) * R_EARTH_M
    dy = np.deg2rad(a[:, None, 1] - b[None, :, 1]) * R_EARTH_M
    return np.hypot(dx, dy)


def backhaul_tree(sites: list[Site]) -> np.ndarray:
    """Per operator, grow a shortest-hop tree from hubs (Prim on distance). Returns parent index, -1 for hubs."""
    n = len(sites)
    parent = np.full(n, -2)
    xy = np.array([[s.lon, s.lat] for s in sites])
    for op in sorted({s.operator for s in sites}):
        idx = np.array([i for i, s in enumerate(sites) if s.operator == op])
        d = _dist_m(xy[idx], xy[idx])
        hubs = [k for k, i in enumerate(idx) if sites[i].hardened]
        if not hubs:
            hubs = [int(np.argmin(d.sum(axis=1)))]
        in_tree = np.zeros(idx.size, bool)
        in_tree[hubs] = True
        for k in hubs:
            parent[idx[k]] = -1
        while not in_tree.all():
            sub = np.where(in_tree[:, None] & ~in_tree[None, :], d, np.inf)
            a, b = np.unravel_index(np.argmin(sub), sub.shape)
            parent[idx[b]] = idx[a]
            in_tree[b] = True
    assert (parent >= -1).all()
    return parent


def ancestors_matrix(parent: np.ndarray) -> np.ndarray:
    """A[i, j] = True if j is a strict ancestor of i."""
    n = parent.size
    A = np.zeros((n, n), bool)
    for i in range(n):
        j = parent[i]
        while j >= 0:
            A[i, j] = True
            j = parent[j]
    return A


def chain_ok(on_air: np.ndarray, parent: np.ndarray, order: np.ndarray) -> np.ndarray:
    """Serving = on air and every ancestor serving. `order` lists sites parents-first."""
    ok = on_air.copy()
    for i in order:
        if parent[i] >= 0:
            ok[i] = ok[i] and ok[parent[i]]
    return ok


def depth_order(parent: np.ndarray) -> np.ndarray:
    depth = np.zeros(parent.size, int)
    for i in range(parent.size):
        j = parent[i]
        while j >= 0:
            depth[i] += 1
            j = parent[j]
    return np.argsort(depth, kind="stable")


def site_slope_deg(dem: np.ndarray, rows: np.ndarray, cols: np.ndarray, cell_m: float = 30.0) -> np.ndarray:
    gy, gx = np.gradient(dem, cell_m)
    return np.degrees(np.arctan(np.hypot(gx, gy)))[rows, cols]


# ---- scenario edits (each takes its own rng so cases stay comparable) ----

def landslide(steep: np.ndarray, rng: np.random.Generator, prob: float = 0.25, window_h=(2, 30)) -> np.ndarray:
    hit = steep & (rng.random(steep.size) < prob)
    return np.where(hit, rng.uniform(*window_h, size=steep.size), np.inf)


def long_outage(scen: Scenario, rng: np.random.Generator, hardened: np.ndarray, rng_h=(48, 168)) -> Scenario:
    r = rng.uniform(*rng_h, size=scen.grid_restore_h.size)
    r[hardened] *= 0.5
    return replace(scen, grid_restore_h=r)


def no_generator(scen: Scenario, rng: np.random.Generator, prob: float = 0.1, window_h=(24, 72)) -> Scenario:
    n = scen.generator_arrival_h.size
    g = np.where(rng.random(n) < prob, rng.uniform(*window_h, size=n), np.inf)
    return replace(scen, generator_arrival_h=g)


def old_batteries(scen: Scenario, rng: np.random.Generator, floor_wh: float, health=(0.4, 1.0)) -> Scenario:
    usable = np.maximum(scen.initial_soc_wh - floor_wh, 0.0) * rng.uniform(*health, size=scen.initial_soc_wh.size)
    return replace(scen, initial_soc_wh=floor_wh + usable)


def storm_track(sites: list[Site], span_h: float = 12.0) -> np.ndarray:
    lon = np.array([s.lon for s in sites])
    return (lon.max() - lon) / max(lon.max() - lon.min(), 1e-9) * span_h


def flood_dead(prone: np.ndarray, rng: np.random.Generator) -> FloodScenario:
    return sample_floods(prone, rng)
