import numpy as np
from conftest import P

from songsong.policies.base import NetState
from songsong.policies.paced import SongSongPaced
from songsong.radio.coverage import CoverageMap
from songsong.scenario import Scenario
from songsong.simulate import simulate
from songsong.stress import Hazards, ancestors_matrix, backhaul_tree, chain_ok, depth_order, storm_track
from songsong.types import Mode, Site


def S(i, op, lon, hard=False):
    return Site(f"s{i}", op, lon, 22.0, 30, ("LTE900",), hard, True)


def test_backhaul_tree_roots_at_hardened_and_links_nearest():
    sites = [S(0, "V", 104.00, True), S(1, "V", 104.01), S(2, "V", 104.02), S(3, "M", 104.05)]
    par = backhaul_tree(sites)
    assert par.tolist() == [-1, 0, 1, -1]
    A = ancestors_matrix(par)
    assert A[2].tolist() == [True, True, False, False]


def test_chain_ok_cuts_subtree_when_parent_off():
    par = np.array([-1, 0, 1])
    ok = chain_ok(np.array([False, True, True]), par, depth_order(par))
    assert ok.tolist() == [False, False, False]


def test_storm_track_hits_east_first():
    t = storm_track([S(0, "V", 104.0), S(1, "V", 104.5)], span_h=12)
    assert t.tolist() == [12.0, 0.0]


def _chain_world():
    # hub 0 covers cell 0 (10 people), child 1 covers cell 1 (100 people)
    cov = np.array([[1, 0], [0, 1]], dtype=bool)
    cmap = CoverageMap(cov=cov, pop=np.array([10.0, 100.0]), hamlet=np.array([0, 1]), site_ids=["a", "b"],
                       lonlat=np.zeros((2, 2)))
    sites = [S(0, "V", 104.0, True), S(1, "V", 104.01)]
    return cmap, sites, np.array([-1, 0])


def test_child_without_parent_serves_nobody():
    cmap, sites, par = _chain_world()

    class OnlyChild:
        name = "child"

        def decide(self, st):
            return np.array([Mode.OFF, Mode.COVERAGE_ONLY])
    scen = Scenario(1.0, 0.25, np.full(2, np.inf), np.full(2, np.inf), np.full(2, 9600.0))
    hz = Hazards(np.full(2, np.inf), np.zeros(2), parent=par)
    r = simulate(cmap, sites, scen, OnlyChild(), P, hazards=hz)
    assert (r.connected_pop == 0).all()
    r2 = simulate(cmap, sites, scen, OnlyChild(), P)
    assert (r2.connected_pop == 100).all()


def test_tree_aware_v1_switches_on_the_parent_too():
    cmap, sites, par = _chain_world()
    st = NetState(0.0, np.full(2, 9600.0), np.ones(2, bool), np.zeros(2, bool))
    blind = SongSongPaced(cmap, sites, P, expected_restore_h=60.0)
    aware = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, parent=par)
    assert blind.decide(st).tolist() == [Mode.OFF, Mode.COVERAGE_ONLY]
    assert aware.decide(st).tolist() == [Mode.COVERAGE_ONLY, Mode.COVERAGE_ONLY]


def test_tree_aware_v1_skips_child_of_dead_parent():
    cmap, sites, par = _chain_world()
    st = NetState(0.0, np.full(2, 9600.0), np.array([False, True]), np.zeros(2, bool))
    aware = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, parent=par)
    assert aware.decide(st).tolist() == [Mode.OFF, Mode.OFF]


def test_tree_aware_v1_does_not_stop_on_a_zero_gain_child_of_a_valuable_hub():
    # hub 0 covers 100 people, child 1 covers nobody: v1+tree must still switch on the hub
    cov = np.array([[1], [0]], dtype=bool)
    cmap = CoverageMap(cov=cov, pop=np.array([100.0]), hamlet=np.array([0]), site_ids=["a", "b"],
                       lonlat=np.zeros((1, 2)))
    sites = [S(0, "V", 104.0, True), S(1, "V", 104.01)]
    st = NetState(0.0, np.array([5000.0, 9600.0]), np.ones(2, bool), np.zeros(2, bool))
    aware = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, parent=np.array([-1, 0]))
    assert aware.decide(st).tolist() == [Mode.COVERAGE_ONLY, Mode.OFF]


def test_relay_mode_keeps_hub_as_link_only_and_child_serves():
    cmap, sites, par = _chain_world()
    st = NetState(0.0, np.full(2, 9600.0), np.ones(2, bool), np.zeros(2, bool))
    pol = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, parent=par, relay=True)
    assert pol.decide(st).tolist() == [Mode.RELAY, Mode.COVERAGE_ONLY]
    scen = Scenario(1.0, 0.25, np.full(2, np.inf), np.full(2, np.inf), np.full(2, 9600.0))
    r = simulate(cmap, sites, scen, SongSongPaced(cmap, sites, P, expected_restore_h=60.0, parent=par, relay=True),
                 P, hazards=Hazards(np.full(2, np.inf), np.zeros(2), parent=par))
    assert r.connected_pop[0] == 100.0  # child serves through the relaying hub; hub's own cell is dark
