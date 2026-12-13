"""E5: lean NR700 rescue layer and essential facilities (design 2026-12-13, predictions P1-P7 there).

Steps:
  tune     dev seeds 1-20, C1, deployment A, s=0.10: grid over lam_h x lam_f. Pick the lowest
           mean rescue-dark-24h subject to mixed people-hours >= v3 - 2 % and 4G-dark-24h <= v3 * 1.01
           (the P2/P3 guards). The pick is written to results/e5/frozen.json and not changed after.
  dev      dev seeds 1-50: C1, C8 x deployments A, B x s in S_GRID x policies.
  holdout  held-out seeds 101-150, run once with the frozen lam_h, lam_f.
  sens     held-out seeds, C1, A, s=0.10: sleep light, 4T4R factor 1.3, load 2 % / 10 %, m 0.5.

Usage: cd sim && .venv/bin/python scripts/e5_rescue_layer.py {tune|dev|holdout|sens}
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from stress_mountain import build_case, site_terrain  # noqa: E402

from songsong.cli import _repo_root, build_world  # noqa: E402
from songsong.config import load_config  # noqa: E402
from songsong.policies.b2_rotation import B2ManualRotation  # noqa: E402
from songsong.policies.paced import SongSongPaced  # noqa: E402
from songsong.policies.rescue import NRAlwaysOn, SongSongRescue  # noqa: E402
from songsong.rescue import (DEPLOYMENTS, dark_over_4g, facility_cells, facility_hours, mixed_people_hours,  # noqa: E402
                             nr_coverage, rescue_dark_over, with_nr700)
from songsong.simulate import simulate  # noqa: E402
from songsong.stress import backhaul_tree  # noqa: E402
from songsong.types import Mode  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results" / "e5"
S_GRID = [0.05, 0.10, 0.20, 0.35, 0.50]
M_DEFAULT = 0.8
_W = {}


def _world(power_over: dict | None = None):
    key = json.dumps(power_over or {}, sort_keys=True)
    if key not in _W:
        cfg = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
        if power_over:
            cfg = replace(cfg, power=replace(cfg.power, **power_over))
        root = _repo_root(cfg.path)
        w = build_world(cfg, root)
        steep, prone = site_terrain(w, cfg, root)
        parent = backhaul_tree(w.sites)
        fac, _ = facility_cells(w.cmap.lonlat, w.cmap.pop)
        deps = {}
        for d in ("A", "B"):
            sites = with_nr700(w.sites, DEPLOYMENTS[d])
            deps[d] = (sites, nr_coverage(sites, cfg, root, w.cmap.pop.size))
        _W[key] = (cfg, w, steep, prone, parent, fac, deps)
    return _W[key]


def _metrics(r, w, fac, s, m=M_DEFAULT):
    fh = facility_hours(r, fac)
    return {"mixed_ph": mixed_people_hours(r, s), "ph_share_pct": 100 * mixed_people_hours(r, s) / (r.baseline_pop * 72),
            "rescue_dark_24h": rescue_dark_over(r, w.cmap.hamlet, s, m), "dark4g_24h": dark_over_4g(r, s),
            "fac_min_h": float(fh.min()), "fac_mean_h": float(fh.mean()),
            "nr_site_h": float((r.modes == int(Mode.NR_LEAN)).sum() * r.dt_h)}


def run_one(job: dict) -> list[dict]:
    cfg, w, steep, prone, parent, fac, deps = _world(job.get("power"))
    hardened = np.array([s.hardened for s in w.sites])
    scen, hz = build_case(job["case"], w, cfg, job["seed"], steep, prone, parent, hardened)
    sites, cov_nr = deps[job["dep"]]
    p, dt = cfg.power, cfg.scenario.dt_h
    exp = sum(cfg.scenario.restore_h_range) / 2
    m = job.get("m", M_DEFAULT)
    v3 = lambda: SongSongPaced(w.cmap, sites, p, expected_restore_h=exp, dt_h=dt, parent=parent, relay=True,  # noqa: E731
                               frac_cost=True)
    rows = []

    def rec(name, pol, s_list):
        r = simulate(w.cmap, sites, scen, pol, p, hazards=hz, cov_nr=cov_nr)
        for s in s_list:
            rows.append({**{k: v for k, v in job.items() if k not in ("power", "grid")}, "s": s, "policy": name,
                         **_metrics(r, w, fac, s, m)})

    if job.get("baselines", True):
        rec("B2", B2ManualRotation(sites, 6.0, Mode.COVERAGE_ONLY), job["s_list"])
        rec("v3", v3(), job["s_list"])
        rec("v3+NR-always", NRAlwaysOn(v3(), sites, parent), job["s_list"])
    for lam_h, lam_f, label in job["grid"]:
        for s in job["s_list"]:
            pol = SongSongRescue(w.cmap, sites, p, cov_nr, parent, s=s, m=m, lam_h=lam_h, lam_f=lam_f,
                                 facilities=fac, expected_restore_h=exp, dt_h=dt)
            rec(label, pol, [s])
    return rows


def _pool(jobs):
    rows, t0 = [], time.time()
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ex:
        for i, out in enumerate(ex.map(run_one, jobs, chunksize=1)):
            rows += out
            if (i + 1) % 20 == 0:
                print(f"{i + 1}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    return pd.DataFrame(rows)


def main(step: str):
    OUT.mkdir(parents=True, exist_ok=True)
    if step == "tune":
        grid = [(lh, lf, f"v4 h{lh} f{lf}") for lh in (0.0, 0.5, 1.0, 2.0, 4.0) for lf in (0.0, 300.0, 1000.0)]
        jobs = [{"case": "C1 backhaul", "dep": "A", "seed": sd, "s_list": [0.10], "grid": grid} for sd in range(1, 21)]
        df = _pool(jobs)
        df.to_csv(OUT / "runs_tune.csv", index=False)
        g = df.groupby("policy")[["mixed_ph", "rescue_dark_24h", "dark4g_24h", "fac_min_h"]].mean()
        ref = g.loc["v3"]
        ok = g[(g.mixed_ph >= ref.mixed_ph * 0.98) & (g.dark4g_24h <= ref.dark4g_24h * 1.01)
               & g.index.str.startswith("v4")]
        print(g.round(1).to_string())
        if ok.empty:
            print("no v4 setting meets the guards; freezing lam_h=0, lam_f=0")
            pick = (0.0, 0.0)
        else:
            best = ok.rescue_dark_24h.idxmin()
            pick = next((lh, lf) for lh, lf, lab in grid if lab == best)
        (OUT / "frozen.json").write_text(json.dumps({"lam_h": pick[0], "lam_f": pick[1]}))
        print("frozen", pick)
        return
    fz = json.loads((OUT / "frozen.json").read_text())
    lh, lf = fz["lam_h"], fz["lam_f"]
    grid = [(lh, lf, "v4"), (lh, 0.0, "v4-nofac")]
    if step in ("dev", "holdout"):
        seeds = range(1, 51) if step == "dev" else range(101, 151)
        jobs = [{"case": c, "dep": d, "seed": sd, "s_list": S_GRID, "grid": grid}
                for c in ("C1 backhaul", "C8 all") for d in ("A", "B") for sd in seeds]
        df = _pool(jobs)
        df.to_csv(OUT / f"runs_{step}.csv", index=False)
    elif step == "sens":
        variants = {"base": {}, "light-sleep": {"power": {"nr_lean_sleep": "light"}},
                    "4T4R x1.3": {"power": {"nr_mimo_factor": 1.3}}, "load 2%": {"power": {"emergency_load": 0.02}},
                    "load 10%": {"power": {"emergency_load": 0.10}}, "m 0.5": {"m": 0.5}}
        jobs = [{"case": "C1 backhaul", "dep": "A", "seed": sd, "s_list": [0.10], "grid": grid[:1], "variant": v, **kw}
                for v, kw in variants.items() for sd in range(101, 151)]
        df = _pool(jobs)
        df.to_csv(OUT / "runs_sens.csv", index=False)
    print(df.groupby([c for c in ("case", "dep", "variant", "s", "policy") if c in df])[
        ["ph_share_pct", "rescue_dark_24h", "dark4g_24h", "fac_min_h", "nr_site_h"]].mean().round(1).to_string())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tune")
