"""Mountain disaster stress test: every policy under nine cases (design 2026-12-09).

Written before the first run. Cases (each adds to the round-1 physics):
  C0 round-1 physics (no backhaul model)            C5 + no generators (roads cut)
  C1 backhaul tree (microwave chains to hubs)       C6 + old batteries (40-100 % usable)
  C2 + landslides destroy steep sites               C7 + storm crosses east to west in 12 h
  C3 + valley sites flood                           C8 all of C1-C7 together
  C4 + long outage (grid back in 48-168 h)
Steep = site slope >= 70th percentile of site slopes; landslide hits 25 % of them in 2-30 h.
Policies: B0, B2-site, B2 (manual rotation), v1 (round 1, backhaul-blind), v2, v1+tree.
Seeds: 1-50 to develop, 101-150 held out and run once at the end.

Predictions:
  P1. Under backhaul (C1-C8) blind v1 loses its edge and falls below B2 on people-hours,
      because it switches on child sites whose hub is off; B2 keeps whole operator networks on.
  P2. v1+tree restores the edge: >= +2 % people-hours vs B2 in C1.
  P3. v1+tree beats B2 on people-hours AND people dark > 24 h in at least 7 of the 9 cases.
  P4. v2 (blind) collapses under backhaul like v1.
  P5. Held-out seeds give the same signs as the development seeds.

Development log (dev seeds only, before the held-out run):
  - First run: P1 held (blind v1 -10 % vs B2 under backhaul); P2 FAILED (v1+tree -9 %).
  - Two bugs in v1+tree found and fixed (with regression tests): powered sites with a broken
    chain were counted as serving; a zero-gain child of a valuable hub stopped the greedy loop.
    After the fixes v1+tree was still -2.4 % (C1): hubs drained first and stranded leaf energy.
  - Pacing horizon sweep (12-60 h) did not close the gap; kept the round-1 default (60 h).
  - Added RELAY mode (radio off, microwave on, 150 W assumed). v3 = v1 + tree + relay +
    fractional cost (W / usable Wh) was best on dev (C1 +12.1 %, C4 +22.0 %, C8 +16.5 %).
    v3 is frozen here; the held-out seeds are run once with it.

Usage: cd sim && .venv/bin/python scripts/stress_mountain.py [dev|holdout] [out_dir]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from songsong.cli import _repo_root, build_world
from songsong.config import load_config
from songsong.data import fetch
from songsong.hazard import valley_mask
from songsong.metrics import people_dark_over, people_hours
from songsong.policies.b0_independent import B0Independent
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.duty import SongSongDuty
from songsong.policies.paced import SongSongPaced
from songsong.scenario import sample_scenario
from songsong.simulate import simulate
from songsong.stress import (Hazards, backhaul_tree, flood_dead, landslide, long_outage, no_generator,
                             old_batteries, site_slope_deg, storm_track)
from songsong.types import Mode

CASES = ["C0 round-1", "C1 backhaul", "C2 +landslide", "C3 +flood", "C4 +long outage",
         "C5 +no generator", "C6 +old batteries", "C7 +storm track", "C8 all"]
ADDS = {"C2 +landslide": {"landslide"}, "C3 +flood": {"flood"}, "C4 +long outage": {"long"},
        "C5 +no generator": {"nogen"}, "C6 +old batteries": {"oldbat"}, "C7 +storm track": {"track"},
        "C8 all": {"landslide", "flood", "long", "nogen", "oldbat", "track"}}


def site_terrain(world, cfg, root):
    path = root / "data" / "raw" / f"{fetch.dem_tile_names(cfg.region)[0]}.tif"
    with rasterio.open(path) as src:
        dem = src.read(1).astype(float)
        rr, cc = rasterio.transform.rowcol(src.transform, [s.lon for s in world.sites], [s.lat for s in world.sites])
    rr, cc = np.array(rr), np.array(cc)
    slope = site_slope_deg(dem, rr, cc)
    return slope >= np.percentile(slope, 70), valley_mask(dem, rr, cc, window=67, max_height_m=20.0)


def build_case(case, world, cfg, seed, steep, prone, parent, hardened):
    scen = sample_scenario(world.sites, cfg.scenario, cfg.power, np.random.default_rng(seed))
    n = len(world.sites)
    if case == "C0 round-1":
        return scen, None
    adds = ADDS.get(case, set())
    rng = lambda k: np.random.default_rng([seed, 2000 + k])
    hz = Hazards(np.full(n, np.inf), np.zeros(n), parent=parent)
    if "long" in adds:
        scen = long_outage(scen, rng(1), hardened)
    if "nogen" in adds:
        scen = no_generator(scen, rng(2))
    if "oldbat" in adds:
        scen = old_batteries(scen, rng(3), cfg.power.battery_wh * (1 - cfg.power.battery_dod))
    if "landslide" in adds:
        hz.dead_from_h = np.minimum(hz.dead_from_h, landslide(steep, rng(4)))
    if "flood" in adds:
        hz.flood = flood_dead(prone, rng(5))
    if "track" in adds:
        hz.outage_start_h = storm_track(world.sites)
    return scen, hz


def main(split: str = "dev", out: Path | None = None) -> pd.DataFrame:
    cfg = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
    root = _repo_root(cfg.path)
    world = build_world(cfg, root)
    steep, prone = site_terrain(world, cfg, root)
    parent = backhaul_tree(world.sites)
    hardened = np.array([s.hardened for s in world.sites])
    exp = sum(cfg.scenario.restore_h_range) / 2
    dt = cfg.scenario.dt_h
    pols = {
        "B0": lambda: B0Independent(),
        "B2-site": lambda: B2ManualRotation(world.sites, 6.0, Mode.FULL),
        "B2": lambda: B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY),
        "v1": lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=dt),
        "v2": lambda: SongSongDuty(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=dt),
        "v1+tree": lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=dt,
                                         parent=parent),
        "v3": lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=dt,
                                    parent=parent, relay=True, frac_cost=True),
    }
    seeds = list(range(1, 51)) if split == "dev" else list(range(101, 151))
    depth = np.zeros(parent.size, int)
    for i in range(parent.size):
        j = parent[i]
        while j >= 0:
            depth[i] += 1
            j = parent[j]
    print(f"steep {int(steep.sum())}, flood-prone {int(prone.sum())}, hubs {int((parent < 0).sum())}, "
          f"max depth {depth.max()}, mean depth {depth.mean():.2f}")
    rows, t0 = [], time.time()
    for case in CASES:
        for seed in seeds:
            scen, hz = build_case(case, world, cfg, seed, steep, prone, parent, hardened)
            for name, mk in pols.items():
                r = simulate(world.cmap, world.sites, scen, mk(), cfg.power, hazards=hz)
                rows.append({"case": case, "seed": seed, "policy": name, "people_hours": people_hours(r),
                             "ph_share_pct": 100 * people_hours(r) / (r.baseline_pop * scen.horizon_h),
                             "people_dark_24h": people_dark_over(r, 24.0)})
        print(f"{case} done {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    if out:
        out.mkdir(parents=True, exist_ok=True)
        df.to_csv(out / f"runs_stress_{split}.csv", index=False)
    return df


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dev", Path(sys.argv[2]) if len(sys.argv) > 2 else None)
