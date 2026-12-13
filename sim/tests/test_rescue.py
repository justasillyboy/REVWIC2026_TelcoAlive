import numpy as np
import pytest
from conftest import P, tiny_world

from songsong.metrics import people_hours
from songsong.policies.base import NetState
from songsong.policies.paced import SongSongPaced
from songsong.policies.rescue import NRAlwaysOn, SongSongRescue
from songsong.rescue import dark_over_4g, hamlet_channel, mixed_people_hours, rescue_dark_over, with_nr700
from songsong.scenario import Scenario
from songsong.simulate import simulate
from songsong.types import Mode

FLAT = np.array([-1, -1, -1])  # every site is its own hub


def _scen(soc=None):
    soc = np.array([6000.0, 6000.0, 6000.0]) if soc is None else soc
    return Scenario(12.0, 0.25, np.full(3, np.inf), np.full(3, np.inf), soc)


def test_with_nr700_only_for_listed_operators():
    _, sites = tiny_world()
    out = with_nr700(sites, ("VNPT",))
    assert [s.has_nr700 for s in out] == [False, True, False]


def test_v4_without_nr_and_bonuses_equals_v3():
    cmap, sites = tiny_world()
    cov_nr = np.zeros_like(cmap.cov)
    v3 = SongSongPaced(cmap, sites, P, expected_restore_h=12, parent=FLAT, relay=True, frac_cost=True)
    v4 = SongSongRescue(cmap, sites, P, cov_nr, FLAT, s=0.1, lam_h=0.0, lam_f=0.0, expected_restore_h=12)
    a = simulate(cmap, sites, _scen(), v3, P)
    b = simulate(cmap, sites, _scen(), v4, P, cov_nr=cov_nr)
    assert np.array_equal(a.modes, b.modes)
    assert people_hours(a) == people_hours(b)


def test_nr_lean_only_counts_5g_share_and_not_for_4g_users():
    cmap, sites = tiny_world()
    sites = with_nr700(sites, ("Viettel",))
    cov_nr = cmap.cov.copy()
    cov_nr[1] = False

    class NROnSite0:
        name = "nr0"

        def decide(self, state):
            m = np.full(3, int(Mode.OFF))
            m[0] = int(Mode.NR_LEAN)
            return m

    full = Scenario(6.0, 0.25, np.full(3, np.inf), np.full(3, np.inf), np.full(3, 9600.0))  # ~7 h of NR_LEAN
    r = simulate(cmap, sites, full, NROnSite0(), P, cov_nr=cov_nr)
    assert not r.cell_connected.any()
    assert r.cell_connected_nr[:, :2].all()
    assert mixed_people_hours(r, 0.1) == pytest.approx(0.1 * 150 * 6)
    assert dark_over_4g(r, 0.1, hours=3) == pytest.approx(0.9 * 150)
    # hamlets 0 (pop 100) and 1 (pop 50): 0.1*0.8*pop >= ln2 -> channel
    ch = hamlet_channel(r, cmap.hamlet, 0.1)
    assert ch[:, 0].all() and ch[:, 1].all()
    assert rescue_dark_over(r, cmap.hamlet, 0.1, hours=3) == 0.0


def test_nr_lean_refused_on_site_without_nr700():
    cmap, sites = tiny_world()

    class Bad:
        name = "bad"

        def decide(self, state):
            return np.full(3, int(Mode.NR_LEAN))

    with pytest.raises(ValueError):
        simulate(cmap, sites, _scen(), Bad(), P, cov_nr=np.zeros_like(cmap.cov))


def test_v4_picks_nr_when_battery_is_short_and_5g_share_high():
    cmap, sites = tiny_world()
    sites = with_nr700(sites, ("Viettel", "VNPT"))
    cov_nr = cmap.cov.copy()
    v4 = SongSongRescue(cmap, sites, P, cov_nr, FLAT, s=0.9, lam_h=1.0, expected_restore_h=12)
    m = v4.decide(NetState(0.0, np.full(3, 6000.0), np.ones(3, bool), np.zeros(3, bool)))
    assert m[0] == int(Mode.NR_LEAN)


def test_nr_always_on_adds_nr_to_off_sites():
    cmap, sites = tiny_world()
    sites = with_nr700(sites, ("VNPT",))
    inner = SongSongPaced(cmap, sites, P, expected_restore_h=12, parent=FLAT, relay=True, frac_cost=True)
    pol = NRAlwaysOn(inner, sites, FLAT)
    m = pol.decide(NetState(0.0, np.full(3, 6000.0), np.ones(3, bool), np.zeros(3, bool)))
    assert m[1] == int(Mode.NR_LEAN)
