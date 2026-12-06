import numpy as np
import pytest
from conftest import P, AllFull, AllOff, OnlySite, tiny_world

from songsong.scenario import Scenario, sample_scenario
from songsong.simulate import simulate
from songsong.types import Mode


def scen(n=3, restore=np.inf, gen=np.inf, soc=9600.0, horizon=2.0):
    return Scenario(horizon_h=horizon, dt_h=0.25, grid_restore_h=np.full(n, restore),
                    generator_arrival_h=np.full(n, gen), initial_soc_wh=np.full(n, soc))


def test_uncovered_cell_excluded_from_baseline():
    cmap, sites = tiny_world()
    r = simulate(cmap, sites, scen(), AllFull(), P)
    assert r.baseline_pop == 150.0


def test_powered_site_forced_full():
    cmap, sites = tiny_world()
    s = scen()
    s.grid_restore_h[0] = 0.0
    r = simulate(cmap, sites, s, AllOff(), P)
    assert (r.modes[:, 0] == Mode.FULL).all()
    assert (r.connected_pop == 150.0).all()


def test_roaming_any_operator_connects():
    cmap, sites = tiny_world()
    r = simulate(cmap, sites, scen(), OnlySite(1), P)  # VNPT site serves Viettel users too
    assert r.connected_pop[0] == 100.0


def test_site_goes_dark_once_battery_hits_floor():
    cmap, sites = tiny_world()
    # usable energy 3000-2880=120 Wh; FULL LTE-only site = 300+750 = 1050 W -> dies in step 0
    r = simulate(cmap, sites, scen(soc=3000.0), AllFull(), P)
    assert r.connected_pop[0] == 0.0


def test_sample_scenario_respects_ranges_and_seed():
    _, sites = tiny_world()
    from conftest import _load_config, _Path
    sp = _load_config(_Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml").scenario
    a = sample_scenario(sites, sp, P, np.random.default_rng(7))
    b = sample_scenario(sites, sp, P, np.random.default_rng(7))
    np.testing.assert_array_equal(a.grid_restore_h, b.grid_restore_h)
    assert ((a.grid_restore_h >= 24) & (a.grid_restore_h <= 96)).all()
    assert ((a.initial_soc_wh >= 0.6 * 9600) & (a.initial_soc_wh <= 9600)).all()
    assert a.horizon_h == 72 and a.dt_h == 0.25


def test_people_dark_over_ignores_cells_never_covered():
    from songsong.metrics import people_dark_over
    cmap, sites = tiny_world()
    r = simulate(cmap, sites, scen(horizon=30.0), AllOff(), P)
    assert people_dark_over(r, 24.0) == 150.0  # ô 3 (30 người) không ai phủ, không tính


class Toggle:
    name = "toggle"

    def decide(self, state):
        k = int(round(state.t_h / 0.25))
        return np.full(state.soc_wh.shape, Mode.COVERAGE_ONLY if k % 2 == 0 else Mode.OFF)


def test_simulator_enforces_minimum_on_window_for_every_policy():
    cmap, sites = tiny_world()
    r = simulate(cmap, sites, scen(horizon=4.0), Toggle(), P, min_on_h=1.0)
    on = r.modes[:, 0] != Mode.OFF
    edges = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    runs = edges[1::2] - edges[0::2]
    assert (runs[:-1] >= 4).all() and on[:4].all()


def test_minimum_on_window_never_keeps_a_dead_site_on():
    cmap, sites = tiny_world()
    r = simulate(cmap, sites, scen(soc=3000.0, horizon=2.0), Toggle(), P, min_on_h=1.0)
    assert r.connected_pop[1:].sum() == 0.0
