"""K5 step 1 (exploration, dev seeds only): which hamlets lose their rescue channel > 24 h under v3, and why.

For each dark hour of a hamlet, the covering sites are classified:
  dead      battery at floor (or destroyed) and no grid/generator
  chain     alive (or powered) but its backhaul chain to a hub is broken
  idle      alive with a working chain, but not scheduled (policy choice)
The hamlet's cause at that step is the "best" state among its covering sites (idle > chain > dead):
if any covering site could have served, the hamlet was dark by choice.

Usage: cd sim && .venv/bin/python scripts/k5_diagnose.py
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import e5_rescue_layer as e5  # noqa: E402

from songsong.metrics import _longest_dark_run_steps  # noqa: E402
from songsong.policies.paced import SongSongPaced  # noqa: E402
from songsong.rescue import hamlet_channel  # noqa: E402
from songsong.simulate import simulate  # noqa: E402
from songsong.stress import chain_ok, depth_order  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results" / "k5"


def one(job):
    cfg, w, steep, prone, parent, fac, deps = e5._world()
    hardened = np.array([s.hardened for s in w.sites])
    scen, hz = e5.build_case(job["case"], w, cfg, job["seed"], steep, prone, parent, hardened)
    exp = sum(cfg.scenario.restore_h_range) / 2
    pol = SongSongPaced(w.cmap, w.sites, cfg.power, expected_restore_h=exp, dt_h=cfg.scenario.dt_h, parent=parent,
                        relay=True, frac_cost=True)
    r = simulate(w.cmap, w.sites, scen, pol, cfg.power, hazards=hz)
    ham = w.cmap.hamlet
    ch = hamlet_channel(r, ham, 0.10)
    long_dark = _longest_dark_run_steps(ch) * r.dt_h > 24.0
    base = r.baseline
    floor = cfg.power.battery_wh * (1 - cfg.power.battery_dod)
    order = depth_order(parent)
    rows = []
    n_steps = r.t_h.size
    for h in np.flatnonzero(long_dark):
        cells = np.flatnonzero((ham == h) & base)
        if cells.size == 0:
            continue
        cover = np.flatnonzero(w.cmap.cov[:, cells].any(axis=1))
        counts = {"dead": 0, "chain": 0, "idle": 0}
        for k in np.flatnonzero(~ch[:, h]):
            t = r.t_h[k]
            powered = (t >= scen.grid_restore_h) | (t >= scen.generator_arrival_h)
            powered = powered | (t < hz.outage_start_h)
            gone = t >= hz.dead_from_h
            alive = ((r.soc_wh[k] > floor + 1e-6) | powered) & ~gone
            ok = chain_ok(alive, parent, order)
            if (ok[cover]).any():
                counts["idle"] += 1
            elif alive[cover].any():
                counts["chain"] += 1
            else:
                counts["dead"] += 1
        rows.append({"case": job["case"], "seed": job["seed"], "hamlet": int(h),
                     "pop": float(w.cmap.pop[cells].sum()), "n_cover": int(cover.size),
                     "dark_h": float((~ch[:, h]).sum() * r.dt_h), **{k: v * r.dt_h for k, v in counts.items()}})
    return rows


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [{"case": c, "seed": s} for c in ("C1 backhaul", "C8 all") for s in range(1, 51)]
    with ProcessPoolExecutor(max_workers=7) as ex:
        rows = [x for out in ex.map(one, jobs) for x in out]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "diagnose_dev.csv", index=False)
    for case, g in df.groupby("case"):
        tot = g[["dead", "chain", "idle"]].sum()
        print(f"\n{case}: hamlet-events {len(g)}, people-events/seed {g['pop'].sum() / 50:.0f}, "
              f"dark-hour causes {(tot / tot.sum() * 100).round(1).to_dict()}")
        freq = g.groupby("hamlet").agg(times=("seed", "size"), pop=("pop", "first"), n_cover=("n_cover", "first"),
                                       dark_h=("dark_h", "mean"))
        freq["exp_people"] = freq.times / 50 * freq["pop"]
        print(freq.sort_values("exp_people", ascending=False).head(15).round(1).to_string())
