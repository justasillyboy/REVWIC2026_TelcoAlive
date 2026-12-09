"""Export Bao Yen data for the 3D shots (v2): DEM, sites + microwave tree, populated cells, and one simulated
outage (seed 26, stress case C1 with backhaul) under B2 manual rotation and TelcoAlive v3.

Usage: cd sim && .venv/bin/python ../video/tools/export_scene_data.py
"""
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sim" / "scripts"))
from stress_mountain import build_case, site_terrain  # noqa: E402

from songsong.cli import _repo_root, build_world  # noqa: E402
from songsong.config import load_config  # noqa: E402
from songsong.policies.b2_rotation import B2ManualRotation  # noqa: E402
from songsong.policies.paced import SongSongPaced  # noqa: E402
from songsong.simulate import simulate  # noqa: E402
from songsong.stress import backhaul_tree  # noqa: E402
from songsong.types import Mode  # noqa: E402

SEED, CASE = 26, "C1 backhaul"
cfg = load_config(ROOT / "sim/configs/baoyen_yagi.yaml")
root = _repo_root(cfg.path)
world = build_world(cfg, root)
lo0, la0, lo1, la1 = cfg.region.bbox
with rasterio.open(root / "data/raw/Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif") as src:
    w = from_bounds(lo0, la0, lo1, la1, src.transform)
    dem = src.read(1, window=w, out_shape=(360, 410)).astype(np.float32)
steep, prone = site_terrain(world, cfg, root)
parent = backhaul_tree(world.sites)
hard = np.array([s.hardened for s in world.sites])
scen, hz = build_case(CASE, world, cfg, SEED, steep, prone, parent, hard)
exp = sum(cfg.scenario.restore_h_range) / 2
runs = {
    "b2": B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY),
    "v3": SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=cfg.scenario.dt_h,
                        parent=parent, relay=True, frac_cost=True),
}
out = {}
for k, pol in runs.items():
    r = simulate(world.cmap, world.sites, scen, pol, cfg.power, hazards=hz)
    out[k] = r
    print(k, "people-hours %", round(100 * r.connected_pop.sum() / (r.baseline_pop * len(r.t_h)), 1))
s = world.sites
np.savez_compressed(
    Path(__file__).resolve().parents[1] / "assets/scene_data.npz",
    dem=dem, bbox=np.array(cfg.region.bbox),
    site_lonlat=np.array([[x.lon, x.lat] for x in s]), site_op=np.array([x.operator for x in s]),
    site_nr=np.array([x.has_nr for x in s]), site_hard=hard, parent=parent,
    cell_lonlat=world.cmap.lonlat, cell_pop=world.cmap.pop, cov=world.cmap.cov, baseline=out["v3"].baseline,
    b2_modes=out["b2"].modes, b2_conn=out["b2"].cell_connected, b2_serv=out["b2"].serving, b2_pop=out["b2"].connected_pop,
    v3_modes=out["v3"].modes, v3_conn=out["v3"].cell_connected, v3_serv=out["v3"].serving, v3_pop=out["v3"].connected_pop,
    t_h=out["v3"].t_h, baseline_pop=out["v3"].baseline_pop, seed=SEED)
print("dem", dem.min(), dem.max(), "seed", SEED, "case", CASE)
