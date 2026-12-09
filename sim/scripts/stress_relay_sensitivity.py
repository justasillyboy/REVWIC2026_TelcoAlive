"""Sensitivity of v3 to the RELAY power assumption (100 / 150 / 300 W), held-out seeds, cases C1 and C8.

Usage: cd sim && .venv/bin/python scripts/stress_relay_sensitivity.py
"""
from dataclasses import replace
from pathlib import Path

import numpy as np

from stress_mountain import _repo_root, build_case, site_terrain
from songsong.cli import build_world
from songsong.config import load_config
from songsong.metrics import people_dark_over, people_hours
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.paced import SongSongPaced
from songsong.simulate import simulate
from songsong.stress import backhaul_tree
from songsong.types import Mode

cfg0 = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
root = _repo_root(cfg0.path)
world = build_world(cfg0, root)
steep, prone = site_terrain(world, cfg0, root)
parent = backhaul_tree(world.sites)
hard = np.array([s.hardened for s in world.sites])
exp = sum(cfg0.scenario.restore_h_range) / 2
lines = []
for relay_w in (100.0, 150.0, 300.0):
    cfg = replace(cfg0, power=replace(cfg0.power, relay_w=relay_w))
    for case in ("C1 backhaul", "C8 all"):
        ph = {"B2": [], "v3": []}; dk = {"B2": [], "v3": []}
        for seed in range(101, 151):
            scen, hz = build_case(case, world, cfg, seed, steep, prone, parent, hard)
            for name, pol in (("B2", B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY)),
                              ("v3", SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp,
                                                   dt_h=cfg.scenario.dt_h, parent=parent, relay=True, frac_cost=True))):
                r = simulate(world.cmap, world.sites, scen, pol, cfg.power, hazards=hz)
                ph[name].append(people_hours(r)); dk[name].append(people_dark_over(r, 24.0))
        d = 100 * (np.mean(ph["v3"]) / np.mean(ph["B2"]) - 1)
        wins = int((np.array(ph["v3"]) > np.array(ph["B2"])).sum())
        line = (f"relay_w={relay_w:.0f} W  {case:12s}  v3 vs B2 {d:+.1f}% people-hours ({wins}/50 seeds); "
                f"dark>24h B2 {np.mean(dk['B2']):.0f} -> v3 {np.mean(dk['v3']):.0f}")
        print(line, flush=True); lines.append(line)
(root / "results" / "stress" / "relay_sensitivity.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
