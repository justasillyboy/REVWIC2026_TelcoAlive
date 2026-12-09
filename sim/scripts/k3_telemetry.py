"""K3 experiment 2: how much does the scheduler lose when it cannot see real battery charge?

Context (2026-12-09): experiment 1 (k3_flood.py) found no gain from forecasting floods, and
operators already monitor some sites (VNPT Thừa Thiên Huế: 60 of ~400 sites with IoT
monitoring of grid, generator, battery, temperature, intrusion). So K3 is reframed as a data
layer: TelcoAlive reads existing monitoring and adds a low-cost kit where it is missing.

Design fixed before running (no tuning afterwards):
- Same 50 round-1 scenarios, no floods. Policy: round-1 v1 wrapped in PartialTelemetry.
- Unmonitored sites: centre assumes the mean initial charge and subtracts what it commanded.
- Arms: 0 %, 15 % random (today, Huế-like), 30 % random, 15 % random + 15 % kits placed by
  K1 (the sites with the most sole-served people), 100 % (= round-1 v1). Random sets use
  RNG seed 0, the same for every scenario.
- Predictions written before the first run:
  P1. people-hours rise with coverage: 0 % < 15 % < 30 % <= 100 %; 0 % vs 100 % gap 1-4 %.
  P2. K1-placed kits beat the same number of random kits (15+15 K1 > 30 % random).
  P3. every arm, even 0 %, still beats B2 manual rotation.
  Any prediction that fails is reported as failed.

Usage: cd sim && .venv/bin/python scripts/k3_telemetry.py [n_seeds] [out_dir]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from songsong.cli import _repo_root, build_world
from songsong.config import load_config
from songsong.depend import sole_server_pop
from songsong.metrics import people_dark_over, people_hours
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.paced import SongSongPaced
from songsong.policies.telemetry import PartialTelemetry
from songsong.scenario import sample_scenario
from songsong.simulate import simulate
from songsong.types import Mode


def arms(world, cfg) -> dict[str, np.ndarray | None]:
    n = len(world.sites)
    order = np.random.default_rng(0).permutation(n)
    rand15, rand30 = np.zeros(n, bool), np.zeros(n, bool)
    rand15[order[: round(0.15 * n)]] = True
    rand30[order[: round(0.30 * n)]] = True
    k1 = rand15.copy()
    rank = np.argsort(-sole_server_pop(world.cmap))
    extra = [i for i in rank if not k1[i]][: round(0.15 * n)]
    k1[extra] = True
    return {"0%": np.zeros(n, bool), "15% random": rand15, "30% random": rand30,
            "15% random + 15% K1 kits": k1, "100%": np.ones(n, bool)}


def main(n_seeds: int = 50, out: Path | None = None) -> pd.DataFrame:
    cfg = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
    world = build_world(cfg, _repo_root(cfg.path))
    exp = sum(cfg.scenario.restore_h_range) / 2
    mk_v1 = lambda: SongSongPaced(world.cmap, world.sites, cfg.power, expected_restore_h=exp, dt_h=cfg.scenario.dt_h)
    A = arms(world, cfg)
    rows = []
    for seed in cfg.seeds[:n_seeds]:
        scen = sample_scenario(world.sites, cfg.scenario, cfg.power, np.random.default_rng(seed))
        pols = {"B2": B2ManualRotation(world.sites, 6.0, Mode.COVERAGE_ONLY)}
        for name, mon in A.items():
            pols[f"v1 telemetry {name}"] = PartialTelemetry(mk_v1(), world.sites, cfg.power, mon, cfg.scenario.dt_h)
        for name, pol in pols.items():
            r = simulate(world.cmap, world.sites, scen, pol, cfg.power)
            rows.append({"seed": seed, "policy": name, "people_hours": people_hours(r),
                         "people_dark_24h": people_dark_over(r, 24.0),
                         "ph_share_pct": 100 * people_hours(r) / (r.baseline_pop * scen.horizon_h)})
    df = pd.DataFrame(rows)
    s = df.groupby("policy", sort=False).mean(numeric_only=True).drop(columns="seed")
    s["delta_vs_B2_pct"] = 100 * (s["people_hours"] / s.loc["B2", "people_hours"] - 1)
    s["monitored_sites"] = [np.nan] + [int(m.sum()) for m in A.values()]
    print(s.round(2).to_string())
    piv = df.pivot(index="seed", columns="policy", values="people_hours")
    k1w = int((piv["v1 telemetry 15% random + 15% K1 kits"] > piv["v1 telemetry 30% random"]).sum())
    print(f"K1 kits beat 30% random in {k1w}/{len(piv)} seeds")
    if out:
        out.mkdir(parents=True, exist_ok=True)
        df.to_csv(out / "runs_k3_telemetry.csv", index=False)
        (out / "table_k3_telemetry.txt").write_text(s.round(2).to_string() + f"\n\nK1 kits > 30% random: {k1w}/{len(piv)} seeds\n",
                                                    encoding="utf-8")
    return df


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50, Path(sys.argv[2]) if len(sys.argv) > 2 else None)
