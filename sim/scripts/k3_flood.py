"""K3 experiment: does a site agent (water sensor + forecast) help when valley sites flood?

Design fixed before running (2026-12-09, docs/superpowers/specs/2026-12-09-telcoalive-v2-design.md):
- Same 50 outage scenarios as round 1, plus floods drawn from a separate RNG stream.
- Flood-prone = site < 20 m above the lowest DEM cell within ~1 km (26/130 sites).
  Each prone site floods with p = 0.5; water starts U(6, 36) h, reaches equipment U(3, 10) h later.
- Policies: B2 (manual rotation), v1 blind (round-1 v1), v1 + site agent (spends a drowning
  site's battery first, keeps it out of the pacing budget). No parameter was tuned on these runs.
- Prediction written before the first run: v1+agent >= v1 blind on people-hours by a small
  margin (+0.3 to +2 %), people dark > 24 h about equal. If it does not help, report that.

Usage: cd sim && .venv/bin/python scripts/k3_flood.py [n_seeds] [out_dir]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from songsong.cli import _repo_root, build_world
from songsong.config import load_config
from songsong.data import fetch
from songsong.hazard import sample_floods, valley_mask
from songsong.metrics import people_dark_over, people_hours
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.paced import SongSongPaced
from songsong.scenario import sample_scenario
from songsong.simulate import simulate
from songsong.types import Mode

FLOOD_SALT = 1009  # separate stream: round-1 scenarios stay identical


def prone_sites(world, cfg, root: Path) -> np.ndarray:
    dem_path = root / "data" / "raw" / f"{fetch.dem_tile_names(cfg.region)[0]}.tif"
    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype(float)
        rr, cc = rasterio.transform.rowcol(src.transform, [s.lon for s in world.sites], [s.lat for s in world.sites])
    return valley_mask(dem, np.array(rr), np.array(cc), window=67, max_height_m=20.0)


def policies(world, cfg):
    exp = sum(cfg.scenario.restore_h_range) / 2
    return {
        "B2": lambda: B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY),
        "v1 blind": lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp,
                                          dt_h=cfg.scenario.dt_h),
        "v1 + site agent": lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp,
                                                 dt_h=cfg.scenario.dt_h, site_agent=True),
    }


def main(n_seeds: int = 50, out: Path | None = None) -> pd.DataFrame:
    cfg = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
    root = _repo_root(cfg.path)
    world = build_world(cfg, root)
    prone = prone_sites(world, cfg, root)
    rows = []
    for seed in cfg.seeds[:n_seeds]:
        scen = sample_scenario(world.sites, cfg.scenario, cfg.power, np.random.default_rng(seed))
        flood = sample_floods(prone, np.random.default_rng([seed, FLOOD_SALT]))
        for name, make in policies(world, cfg).items():
            r = simulate(world.cmap, world.sites, scen, make(), cfg.power, flood=flood)
            rows.append({"seed": seed, "policy": name, "people_hours": people_hours(r),
                         "people_dark_24h": people_dark_over(r, 24.0),
                         "ph_share_pct": 100 * people_hours(r) / (r.baseline_pop * scen.horizon_h),
                         "sites_flooded": int(np.isfinite(flood.reach_h).sum())})
    df = pd.DataFrame(rows)
    s = df.groupby("policy", sort=False).mean(numeric_only=True).drop(columns="seed")
    s["delta_vs_B2_pct"] = 100 * (s["people_hours"] / s.loc["B2", "people_hours"] - 1)
    s["delta_vs_v1_blind_pct"] = 100 * (s["people_hours"] / s.loc["v1 blind", "people_hours"] - 1)
    piv = df.pivot(index="seed", columns="policy", values="people_hours")
    wins = int((piv["v1 + site agent"] > piv["v1 blind"]).sum())
    ties = int((piv["v1 + site agent"] == piv["v1 blind"]).sum())
    print(f"prone sites {int(prone.sum())}/{prone.size}; mean flooded per scenario {df.sites_flooded.mean():.1f}")
    print(s.round(2).to_string())
    print(f"agent beats blind in {wins}/{len(piv)} seeds, ties {ties}")
    if out:
        out.mkdir(parents=True, exist_ok=True)
        df.to_csv(out / "runs_k3_flood.csv", index=False)
        (out / "table_k3_flood.md").write_text(s.round(2).to_string() + f"\n\nagent > blind: {wins}/{len(piv)} seeds, ties {ties}\n",
                                               encoding="utf-8")
    return df


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50, Path(sys.argv[2]) if len(sys.argv) > 2 else None)
