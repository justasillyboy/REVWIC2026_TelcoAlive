import numpy as np
import pytest

from songsong.metrics import people_dark_over, people_hours, time_to_fraction
from songsong.simulate import SimResult


def fake(cell_conn, pop, dt=0.25):
    cc = np.asarray(cell_conn, dtype=bool)
    pop = np.asarray(pop, dtype=float)
    return SimResult(t_h=np.arange(cc.shape[0]) * dt, dt_h=dt, cell_connected=cc, pop=pop,
                     connected_pop=(cc * pop).sum(1), modes=np.zeros((cc.shape[0], 1), int),
                     baseline_pop=float(pop.sum()))


def test_people_hours_constant_connection():
    r = fake(np.ones((8, 1)), [150.0])
    assert people_hours(r) == pytest.approx(300.0)


def test_people_dark_over_counts_longest_continuous_outage():
    steps = 160  # 40 h
    cell0 = np.ones(steps)
    cell0[10:10 + 120] = 0  # 30 h continuous dark
    cell1 = np.ones(steps)
    cell1[0:20] = 0
    cell1[40:60] = 0  # 2 x 5 h, never > 24 h
    r = fake(np.c_[cell0, cell1], [80, 70])
    assert people_dark_over(r, 24.0) == 80


def test_time_to_fraction():
    conn = np.ones((12, 1))
    conn[2:6] = 0
    r = fake(conn, [100.0], dt=1.0)
    assert time_to_fraction(r, 0.9) == 6.0
    assert time_to_fraction(fake(np.ones((4, 1)), [1.0]), 0.9) == 0.0
    never = np.ones((4, 1))
    never[1:] = 0
    assert time_to_fraction(fake(never, [1.0]), 0.9) == np.inf
