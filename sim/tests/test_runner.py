from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from conftest import tiny_world

from songsong.config import load_config
from songsong.runner import DEFAULT_POLICIES, World, run_experiment, summarize

CFG = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
TINY_CFG = replace(CFG, scenario=replace(CFG.scenario, horizon_h=12.0))


def tiny():
    cmap, sites = tiny_world()
    return World(sites=sites, cmap=cmap)


def test_run_is_deterministic():
    a = run_experiment(tiny(), TINY_CFG, DEFAULT_POLICIES, seeds=[1, 2])
    b = run_experiment(tiny(), TINY_CFG, DEFAULT_POLICIES, seeds=[1, 2])
    pd.testing.assert_frame_equal(a, b)
    assert set(a.columns) >= {"seed", "policy", "people_hours", "people_dark_24h", "hamlets_dark_24h", "t90_h"}
    assert set(a["policy"]) == {"B0", "B1", "B2-site", "B2", "SongSong-v0", "SongSong-v1", "SongSong-v2"}


def test_all_policies_see_the_same_scenario_per_seed():
    df = run_experiment(tiny(), TINY_CFG, DEFAULT_POLICIES, seeds=[3, 4])
    assert (df.groupby("seed")["scenario_hash"].nunique() == 1).all()
    assert df["scenario_hash"].nunique() == 2  # seed khác thì kịch bản khác


def test_rows_report_switching_and_p5_hours():
    df = run_experiment(tiny(), TINY_CFG, DEFAULT_POLICIES, seeds=[1])
    assert {"switches_median", "switches_max", "p5_connected_h"} <= set(df.columns)


def test_summary_has_delta_vs_b2():
    s = summarize(run_experiment(tiny(), TINY_CFG, DEFAULT_POLICIES, seeds=[1, 2, 3]))
    assert "delta_vs_B2_pct" in s.columns and s.loc["B2", "delta_vs_B2_pct"] == 0.0
    assert (s["ph_ci_low"] <= s["people_hours"]).all() and (s["people_hours"] <= s["ph_ci_high"]).all()
