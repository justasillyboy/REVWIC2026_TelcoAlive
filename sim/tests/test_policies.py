import numpy as np
from conftest import P

from songsong.policies.b0_independent import B0Independent
from songsong.policies.b1_static import B1Static
from songsong.policies.b2_rotation import B2ManualRotation
from songsong.policies.base import NetState
from songsong.policies.greedy import SongSongGreedy
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site


def mk_site(i, op, nr=False):
    return Site(i, op, 0, 0, 30, ("LTE900", "NR2600") if nr else ("LTE900",), False, True)


def state_at(t_h, n=2, soc=9600.0):
    return NetState(t_h, np.full(n, soc), np.ones(n, bool), np.zeros(n, bool))


def state_with_soc(socs):
    s = np.asarray(socs, float)
    return NetState(0.0, s, np.ones(s.size, bool), np.zeros(s.size, bool))


SITES_2OP = [mk_site("a", "Viettel"), mk_site("b", "VNPT")]
# trạm 0 phủ một mình thôn 300 người (ô 0); trạm 1 và 2 phủ chồng thôn 200 người (ô 1)
CMAP_SOLE = CoverageMap(cov=np.array([[1, 0], [0, 1], [0, 1]], bool), pop=np.array([300.0, 200.0]),
                        hamlet=np.array([0, 1]), site_ids=["s0", "s1", "s2"], lonlat=np.zeros((2, 2)))
SITES3 = [mk_site("s0", "Viettel"), mk_site("s1", "VNPT"), mk_site("s2", "MobiFone")]


def test_b0_all_full():
    assert (B0Independent().decide(state_at(0.0)) == Mode.FULL).all()


def test_b1_all_coverage_only():
    assert (B1Static().decide(state_at(0.0)) == Mode.COVERAGE_ONLY).all()


def test_b2_skips_operator_without_sites():
    pol = B2ManualRotation([mk_site("a", "Viettel"), mk_site("b", "VNPT")], block_h=6.0)
    # thứ tự Viettel, VNPT, (MobiFone vắng mặt) -> lượt thứ 3 (t=12h) quay về Viettel
    assert pol.decide(state_at(12.0)).tolist() == [Mode.COVERAGE_ONLY, Mode.OFF]


def test_b2_rotates_every_block():
    pol = B2ManualRotation(SITES_2OP, block_h=6.0)
    assert pol.decide(state_at(0.0))[0] == Mode.COVERAGE_ONLY
    assert pol.decide(state_at(6.0))[0] == Mode.OFF
    assert pol.decide(state_at(6.0))[1] == Mode.COVERAGE_ONLY


def test_b2_site_variant_turns_whole_site_on():
    pol = B2ManualRotation(SITES_2OP, block_h=6.0, on_mode=Mode.FULL)
    assert pol.decide(state_at(0.0))[0] == Mode.FULL


def test_greedy_prefers_sole_server():
    modes = SongSongGreedy(CMAP_SOLE, SITES3, P).decide(state_with_soc([9600, 9600, 9600]))
    assert modes[0] == Mode.COVERAGE_ONLY and (modes[1:] == Mode.COVERAGE_ONLY).sum() == 1


def test_greedy_prefers_fuller_battery_among_redundant():
    modes = SongSongGreedy(CMAP_SOLE, SITES3, P).decide(state_with_soc([9600, 9600, 4000]))
    assert modes[1] == Mode.COVERAGE_ONLY and modes[2] == Mode.OFF


def test_greedy_never_selects_dead_site():
    st = state_with_soc([9600, 9600, 9600])
    st.alive[0] = False
    assert SongSongGreedy(CMAP_SOLE, SITES3, P).decide(st)[0] == Mode.OFF


def test_greedy_ignores_powered_sites_coverage_as_already_served():
    st = state_with_soc([9600, 9600, 9600])
    st.powered[1] = True  # trạm 1 có điện -> thôn 200 người đã có sóng, không cần bật trạm 2
    modes = SongSongGreedy(CMAP_SOLE, SITES3, P).decide(st)
    assert modes[2] == Mode.OFF
