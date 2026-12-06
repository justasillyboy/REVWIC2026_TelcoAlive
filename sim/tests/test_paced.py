import numpy as np
from conftest import P
from test_policies import CMAP_SOLE, SITES3, state_with_soc

from songsong.policies.base import NetState
from songsong.policies.paced import SongSongPaced
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site


def at(t, socs, alive=None, powered=None):
    s = np.asarray(socs, float)
    return NetState(t, s, np.ones(s.size, bool) if alive is None else alive,
                    np.zeros(s.size, bool) if powered is None else powered)


def test_budget_limits_sites_when_energy_is_scarce():
    # 3 trạm, mỗi trạm còn 300 Wh dùng được, còn 60 h -> ngân sách 15 W < 550 W/trạm -> chỉ bật 1 trạm tối thiểu
    pol = SongSongPaced(CMAP_SOLE, SITES3, P, expected_restore_h=60.0)
    floor = P.battery_wh * (1 - P.battery_dod)
    modes = pol.decide(at(0.0, [floor + 300] * 3))
    assert (modes == Mode.COVERAGE_ONLY).sum() == 1


def test_plenty_of_energy_behaves_like_greedy():
    pol = SongSongPaced(CMAP_SOLE, SITES3, P, expected_restore_h=1.0)
    modes = pol.decide(at(0.0, [9600] * 3))
    assert modes[0] == Mode.COVERAGE_ONLY and (modes[1:] == Mode.COVERAGE_ONLY).sum() == 1


def test_dark_cells_gain_priority_over_time():
    # 2 ô 100 người mỗi ô, mỗi trạm phủ một ô; ngân sách chỉ đủ 1 trạm -> phải luân phiên
    cmap = CoverageMap(cov=np.array([[1, 0], [0, 1]], bool), pop=np.array([100.0, 100.0]),
                       hamlet=np.array([0, 1]), site_ids=["a", "b"], lonlat=np.zeros((2, 2)))
    sites = [Site("a", "Viettel", 0, 0, 30, ("LTE900",), False, True),
             Site("b", "VNPT", 0, 0, 30, ("LTE900",), False, True)]
    pol = SongSongPaced(cmap, sites, P, expected_restore_h=60.0, dt_h=0.25)
    floor = P.battery_wh * (1 - P.battery_dod)
    first = pol.decide(at(0.0, [floor + 400] * 2))
    later = [pol.decide(at(0.25 * k, [floor + 400] * 2)) for k in range(1, 40)]
    on = np.array([first] + later) == Mode.COVERAGE_ONLY
    assert on[:, 0].any() and on[:, 1].any()  # cả hai ô đều được phục vụ lúc nào đó


def test_paced_never_selects_dead_site():
    pol = SongSongPaced(CMAP_SOLE, SITES3, P, expected_restore_h=60.0)
    st = at(0.0, [9600] * 3)
    st.alive[0] = False
    assert pol.decide(st)[0] == Mode.OFF
