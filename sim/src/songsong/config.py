"""Load a scenario YAML (which points at a power YAML) into typed dataclasses."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from songsong.types import Region


@dataclass(frozen=True)
class PowerParams:
    lte_sector_w: float
    nr_aau_w_full: float
    nr_nes_factor: float
    sectors_per_site: int
    site_overhead_w: float
    battery_wh: float
    battery_dod: float
    initial_soc_range: tuple[float, float]
    eirp_dbm: float
    rx_threshold_dbm: float
    link_margin_db: float
    hata_env: str
    ue_height_m: float
    default_site_height_m: float
    sources: dict[str, str] = field(default_factory=dict)
    relay_w: float = 150.0  # RELAY mode: microwave IDU/ODU + controller + rectifier loss
    # NR_LEAN mode (v4, nrlean.py): emergency load, sleep depth the vendor supports, 4T4R vs 2T2R factor
    emergency_load: float = 0.05
    nr_lean_sleep: str = "micro"
    nr_mimo_factor: float = 1.0


@dataclass(frozen=True)
class ScenarioParams:
    horizon_h: float
    dt_h: float
    restore_h_range: tuple[float, float]
    gen_prob: float
    gen_h_range: tuple[float, float]
    hardened_restore_factor: float


@dataclass(frozen=True)
class Config:
    region: Region
    power: PowerParams
    scenario: ScenarioParams
    seeds: list[int]
    path: Path


def load_config(path: Path) -> Config:
    path = Path(path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    r = raw["region"]
    region = Region(name=r["name"], bbox=tuple(float(x) for x in r["bbox"]), cell_m=int(r["cell_m"]))
    praw = yaml.safe_load((path.parent / raw["power_file"]).read_text(encoding="utf-8"))
    sources = praw.pop("sources", {}) or {}
    praw["initial_soc_range"] = tuple(praw["initial_soc_range"])
    power = PowerParams(**praw, sources=sources)
    s = raw["scenario"]
    scenario = ScenarioParams(
        horizon_h=float(s["horizon_h"]),
        dt_h=float(s["dt_h"]),
        restore_h_range=tuple(s["restore_h_range"]),
        gen_prob=float(s["gen_prob"]),
        gen_h_range=tuple(s["gen_h_range"]),
        hardened_restore_factor=float(s["hardened_restore_factor"]),
    )
    seeds = list(range(int(raw["seeds"]["start"]), int(raw["seeds"]["start"]) + int(raw["seeds"]["count"])))
    return Config(region=region, power=power, scenario=scenario, seeds=seeds, path=path)
