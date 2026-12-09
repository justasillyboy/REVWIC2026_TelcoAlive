import numpy as np
from conftest import P, AllFull, tiny_world

from songsong.hazard import FloodScenario, flood_eta, sample_floods, valley_mask, water_level_cm
from songsong.policies.base import NetState
from songsong.policies.paced import SongSongPaced
from songsong.scenario import Scenario
from songsong.simulate import simulate
from songsong.types import Mode


def scen(n=3, soc=9600.0, horizon=4.0):
    return Scenario(horizon_h=horizon, dt_h=0.25, grid_restore_h=np.full(n, np.inf),
                    generator_arrival_h=np.full(n, np.inf), initial_soc_wh=np.full(n, soc))


def test_valley_mask_uses_height_above_local_minimum():
    dem = 100.0 + 10.0 * np.abs(np.arange(50)[:, None] - 25) * np.ones((1, 50))  # river at row 25, slopes up
    rr = np.array([25, 26, 5])
    cc = np.array([10, 10, 10])
    m = valley_mask(dem, rr, cc, window=21, max_height_m=20.0)
    assert m.tolist() == [True, True, False]


def test_sample_floods_only_hits_prone_sites_and_orders_times():
    rng = np.random.default_rng(0)
    prone = np.array([True] * 50 + [False] * 50)
    f = sample_floods(prone, rng, prob=1.0, start_h=(6, 36), rise_h=(3, 10))
    assert np.isinf(f.reach_h[50:]).all()
    assert np.isfinite(f.reach_h[:50]).all()
    assert (f.reach_h[:50] > f.start_h[:50]).all()
    assert (f.start_h[:50] >= 6).all() and (f.start_h[:50] <= 36).all()


def test_flood_eta_hidden_until_water_starts():
    f = FloodScenario(start_h=np.array([2.0, np.inf]), reach_h=np.array([5.0, np.inf]))
    assert np.isinf(flood_eta(f, 1.0)).all()
    assert flood_eta(f, 2.0).tolist() == [5.0, np.inf]


def test_water_level_rises_to_plinth_at_reach_time():
    f = FloodScenario(start_h=np.array([2.0]), reach_h=np.array([6.0]))
    assert water_level_cm(f, 1.0, plinth_cm=80.0)[0] == 0.0
    assert abs(water_level_cm(f, 4.0, plinth_cm=80.0)[0] - 40.0) < 1e-9
    assert water_level_cm(f, 6.0, plinth_cm=80.0)[0] >= 80.0


def test_flooded_site_goes_dark_even_when_powered():
    cmap, sites = tiny_world()
    s = scen()
    s.grid_restore_h[0] = 0.0
    f = FloodScenario(start_h=np.array([0.5, np.inf, np.inf]), reach_h=np.array([1.0, np.inf, np.inf]))
    r = simulate(cmap, sites, s, AllFull(), P, flood=f)
    k = int(1.0 / 0.25)
    assert r.modes[k - 1, 0] == Mode.FULL
    assert (r.modes[k:, 0] == Mode.OFF).all()


def test_no_flood_matches_original_simulation():
    cmap, sites = tiny_world()
    a = simulate(cmap, sites, scen(), AllFull(), P)
    b = simulate(cmap, sites, scen(), AllFull(), P, flood=None)
    assert np.array_equal(a.modes, b.modes)


def test_aware_policy_spends_doomed_site_first():
    """Two sites cover the same cell; site 0 will drown. Aware v1 uses site 0 now, blind keeps it in reserve."""
    from songsong.radio.coverage import CoverageMap
    from songsong.types import Site
    cov = np.array([[1], [1]], dtype=bool)
    cmap = CoverageMap(cov=cov, pop=np.array([100.0]), hamlet=np.array([0]), site_ids=["a", "b"],
                       lonlat=np.zeros((1, 2)))
    sites = [Site("a", "Viettel", 0, 0, 30, ("LTE900",), False, True),
             Site("b", "VNPT", 0, 0, 30, ("LTE900",), False, True)]
    soc = np.array([8000.0, 9600.0])  # site 0 has less than 6 h left, so blind v1 prefers site 1
    st = NetState(t_h=3.0, soc_wh=soc, alive=np.array([True, True]), powered=np.array([False, False]),
                  flood_eta_h=np.array([5.0, np.inf]))
    blind = SongSongPaced(cmap, sites, P, expected_restore_h=60.0)
    aware = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, site_agent=True)
    assert blind.decide(st).tolist() == [Mode.OFF, Mode.COVERAGE_ONLY]
    assert aware.decide(st).tolist() == [Mode.COVERAGE_ONLY, Mode.OFF]
