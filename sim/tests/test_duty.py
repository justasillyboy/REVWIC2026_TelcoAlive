import numpy as np
from conftest import P
from test_paced import at

from songsong.policies.duty import SongSongDuty
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site

from songsong.energy import site_power_w

FLOOR = P.battery_wh * (1 - P.battery_dod)
ONE = CoverageMap(cov=np.array([[1]], bool), pop=np.array([100.0]), hamlet=np.array([0]),
                  site_ids=["a"], lonlat=np.zeros((1, 2)))
SITE = [Site("a", "Viettel", 0, 0, 30, ("LTE900",), False, True)]


def run_steps(pol, soc, steps, dt=0.25):
    return np.array([pol.decide(at(k * dt, [soc]))[0] for k in range(steps)]) == Mode.COVERAGE_ONLY


def test_sole_server_short_battery_is_duty_cycled():
    # 10 h of battery held constant, power expected at 30 h: duty(t) = 10 / (30 - t).
    # Over the first 20 h the mean duty is 10 ln(30/10) / 20 = 0.549; over the first 8 h 10 ln(30/22) / 8 = 0.39.
    # Checked over 8 h, not 4 h: with 1-hour minimum on-blocks a 4-hour window holds only two blocks.
    w = site_power_w(SITE[0], Mode.COVERAGE_ONLY, P)
    pol = SongSongDuty(ONE, SITE, P, expected_restore_h=30.0, dt_h=0.25)
    on = run_steps(pol, FLOOR + 10 * w, 80)
    assert abs(on.mean() - 0.549) < 0.05
    assert 0.25 <= on[:32].mean() <= 0.5
    assert not on.all()


def test_site_with_enough_battery_is_always_on():
    w = site_power_w(SITE[0], Mode.COVERAGE_ONLY, P)
    pol = SongSongDuty(ONE, SITE, P, expected_restore_h=10.0, dt_h=0.25)
    assert run_steps(pol, FLOOR + 11 * w, 20).all()


def test_duty_never_selects_dead_site():
    pol = SongSongDuty(ONE, SITE, P, expected_restore_h=30.0)
    st = at(0.0, [9600.0])
    st.alive[0] = False
    assert pol.decide(st)[0] == Mode.OFF


def test_switched_on_site_stays_on_at_least_one_hour():
    w = site_power_w(SITE[0], Mode.COVERAGE_ONLY, P)
    pol = SongSongDuty(ONE, SITE, P, expected_restore_h=30.0, dt_h=0.25, min_on_h=1.0)
    on = run_steps(pol, FLOOR + 10 * w, 80)
    edges = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    runs = edges[1::2] - edges[0::2]
    assert (runs[:-1] >= 4).all()  # mọi đợt bật (trừ đợt cuối bị cắt) dài ít nhất 4 bước = 1 giờ
