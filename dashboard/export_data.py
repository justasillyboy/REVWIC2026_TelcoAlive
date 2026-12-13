"""Export one simulated outage for the web dashboard (dashboard/index.html).

Scenario: Bảo Yên digital twin, seed 26 (round-1 middle seed), case C1 (backhaul tree).
Runs TelcoAlive v3 and B2 (manual rotation) on the same scenario. Everything shown on the
dashboard comes from this file; nothing is measured on a real network.

Usage: cd sim && .venv/bin/python ../dashboard/export_data.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from matplotlib.colors import LightSource
from PIL import Image
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim" / "scripts"))
from stress_mountain import build_case, site_terrain  # noqa: E402

from songsong.cli import _repo_root, build_world  # noqa: E402
from songsong.config import load_config  # noqa: E402
from songsong.depend import sole_server_pop  # noqa: E402
from songsong.energy import site_power_w  # noqa: E402
from songsong.policies.b2_rotation import B2ManualRotation  # noqa: E402
from songsong.policies.paced import SongSongPaced  # noqa: E402
from songsong.simulate import simulate  # noqa: E402
from songsong.stress import backhaul_tree  # noqa: E402
from songsong.types import Mode  # noqa: E402

SEED, CASE = 26, "C1 backhaul"
OUT = ROOT / "dashboard" / "data"


def hillshade(cfg, root, w_px=1400):
    lo0, la0, lo1, la1 = cfg.region.bbox
    with rasterio.open(root / "data/raw/Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif") as src:
        win = from_bounds(lo0, la0, lo1, la1, src.transform)
        h_px = int(round(w_px * (la1 - la0) / ((lo1 - lo0) * np.cos(np.deg2rad((la0 + la1) / 2)))))
        dem = src.read(1, window=win, out_shape=(h_px, w_px)).astype(float)
    ls = LightSource(azdeg=315, altdeg=40)
    shade = ls.hillshade(dem, vert_exag=2.0, dx=30, dy=30)
    t = (dem - dem.min()) / (dem.max() - dem.min())
    low, high = np.array([0.16, 0.24, 0.22]), np.array([0.36, 0.40, 0.33])  # valley green-grey -> ridge
    rgb = low + (high - low) * t[..., None]
    rgb = rgb * (0.45 + 0.75 * shade[..., None])
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(OUT / "terrain.png", optimize=True)
    return w_px, h_px, float(dem.min()), float(dem.max())


def backup_block(cmap):
    """K5 (results/k5): where satellite terminals go, how often each hamlet loses its rescue channel, held-out cuts."""
    import pandas as pd
    k5 = ROOT / "results" / "k5"
    diag = pd.read_csv(k5 / "diagnose_dev.csv")
    plans = json.loads((k5 / "plans.json").read_text())
    hold = pd.read_csv(k5 / "runs_k5_holdout.csv")
    ham, pop, ll = cmap.hamlet, cmap.pop, cmap.lonlat
    base = cmap.cov.any(axis=0)
    out = []
    for h in range(ham.max() + 1):
        m = (ham == h) & base
        if not m.any():
            continue
        w = pop[m]
        row = {"id": h, "lon": float((ll[m, 0] * w).sum() / w.sum()), "lat": float((ll[m, 1] * w).sum() / w.sum()),
               "pop": float(w.sum())}
        for case, key in (("C1 backhaul", "c1"), ("C8 all", "c8")):
            g = diag[(diag.case == case) & (diag.hamlet == h)]
            row["f_" + key] = len(g) / 50
        g = diag[diag.hamlet == h]
        tot = g[["dead", "chain", "idle"]].sum()
        row["cause"] = str(tot.idxmax()) if tot.sum() > 0 else ""
        out.append(row)
    ref = hold[hold.plan == "v3 only"].groupby("case").dark_people.mean()
    cut = lambda kind, plan, K: {c: round(100 * (1 - hold[(hold.kind == kind) & (hold.plan_group == plan) & (hold.K == K)
                                                          & (hold.case == c)].dark_people.mean() / ref[c]), 1)
                                 for c in ("C1 backhaul", "C8 all")}
    return {"hamlets": out, "sat10": plans["SAT|planner|10"],
            "dark_ref": {c: round(float(v)) for c, v in ref.items()},
            "cuts": {"sat_planner": cut("SAT", "planner", 10), "sat_populous": cut("SAT", "most-populous", 10),
                     "sat_random": cut("SAT", "random", 10), "bat_planner": cut("BAT", "planner", 10),
                     "bat_people": cut("BAT", "most-people", 10)},
            "causes_c1": {k: round(v, 1) for k, v in (diag[diag.case == "C1 backhaul"][["dead", "chain", "idle"]].sum()
                                                       / diag[diag.case == "C1 backhaul"][["dead", "chain", "idle"]].sum().sum() * 100).items()}}


def main():
    cfg = load_config(ROOT / "sim/configs/baoyen_yagi.yaml")
    root = _repo_root(cfg.path)
    world = build_world(cfg, root)
    steep, prone = site_terrain(world, cfg, root)
    parent = backhaul_tree(world.sites)
    hardened = np.array([s.hardened for s in world.sites])
    scen, hz = build_case(CASE, world, cfg, SEED, steep, prone, parent, hardened)
    exp, dt = sum(cfg.scenario.restore_h_range) / 2, cfg.scenario.dt_h
    v3 = simulate(world.cmap, world.sites, scen, SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp,
                                                                dt_h=dt, parent=parent, relay=True, frac_cost=True),
                  cfg.power, hazards=hz)
    b2 = simulate(world.cmap, world.sites, scen, B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY), cfg.power,
                  hazards=hz)
    OUT.mkdir(parents=True, exist_ok=True)
    w_px, h_px, zmin, zmax = hillshade(cfg, root)
    cmap = world.cmap
    sole = sole_server_pop(cmap)
    # K3 data layer: 15 % random monitoring today + 15 % kits placed by K1 (as in k3_telemetry.py)
    n = len(world.sites)
    order = np.random.default_rng(0).permutation(n)
    monitored = np.zeros(n, bool)
    monitored[order[: round(0.15 * n)]] = True
    kit = np.zeros(n, bool)
    for i in np.argsort(-sole):
        if kit.sum() >= round(0.15 * n):
            break
        if not monitored[i]:
            kit[i] = True
    base = v3.baseline
    data = {
        "meta": {"region": "Bảo Yên (Lào Cai) · bản sao số", "bbox": list(cfg.region.bbox), "seed": SEED, "case": CASE,
                 "dt_h": dt, "steps": int(v3.t_h.size), "baseline_pop": v3.baseline_pop,
                 "terrain": {"w": w_px, "h": h_px, "zmin": zmin, "zmax": zmax},
                 "battery_wh": cfg.power.battery_wh, "floor_wh": cfg.power.battery_wh * (1 - cfg.power.battery_dod),
                 "relay_w": cfg.power.relay_w},
        "sites": [{"id": s.site_id, "op": s.operator, "lon": s.lon, "lat": s.lat, "nr": s.has_nr, "hard": s.hardened,
                   "parent": int(parent[i]), "sole": int(sole[i]),
                   "w_cov": site_power_w(s, Mode.COVERAGE_ONLY, cfg.power), "w_full": site_power_w(s, Mode.FULL, cfg.power),
                   "tele": "monitor" if monitored[i] else ("kit" if kit[i] else "estimate"),
                   "restore_h": float(min(scen.grid_restore_h[i], scen.generator_arrival_h[i])),
                   "cells": np.flatnonzero(cmap.cov[i] & base).tolist()} for i, s in enumerate(world.sites)],
        "cells": {"lonlat": np.round(cmap.lonlat, 5).tolist(), "pop": np.round(cmap.pop, 1).tolist(),
                  "cluster": cmap.hamlet.tolist(), "base": base.tolist()},
        "v3": {"modes": v3.modes.astype(int).tolist(), "serving": v3.serving.astype(int).tolist(),
               "soc": np.round(v3.soc_wh).astype(int).tolist(), "conn": np.round(v3.connected_pop).astype(int).tolist()},
        "b2": {"conn": np.round(b2.connected_pop).astype(int).tolist()},
    }
    data["backup"] = backup_block(cmap)
    (OUT / "scene.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    ph = lambda r: r.connected_pop.sum() * dt / (r.baseline_pop * scen.horizon_h) * 100
    print(f"v3 {ph(v3):.1f}% people-hours, B2 {ph(b2):.1f}%; terrain {w_px}x{h_px}; "
          f"monitored {monitored.sum()}, kits {kit.sum()}; json {(OUT / 'scene.json').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
