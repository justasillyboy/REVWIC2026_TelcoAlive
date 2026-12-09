import numpy as np
from conftest import P, tiny_world

from songsong.policies.base import NetState
from songsong.policies.telemetry import PartialTelemetry
from songsong.types import Mode


class Spy:
    name = "spy"

    def __init__(self):
        self.seen = []

    def decide(self, state):
        self.seen.append(state.soc_wh.copy())
        return np.array([Mode.COVERAGE_ONLY, Mode.OFF, Mode.OFF])


def st(t, soc):
    return NetState(t, np.array(soc, float), np.ones(3, bool), np.zeros(3, bool))


def test_monitored_sites_pass_real_soc_unmonitored_get_dead_reckoning():
    _, sites = tiny_world()
    spy = Spy()
    pol = PartialTelemetry(spy, sites, P, monitored=np.array([False, True, False]), dt_h=0.25)
    pol.decide(st(0.0, [5000, 6000, 7000]))
    pol.decide(st(0.25, [4700, 6000, 7000]))
    nominal = np.mean(P.initial_soc_range) * P.battery_wh
    assert spy.seen[0].tolist() == [nominal, 6000, nominal]
    # site 0 was commanded COVERAGE_ONLY (1050 W) for 0.25 h
    assert spy.seen[1].tolist() == [nominal - 1050 * 0.25, 6000, nominal]
    assert pol.name == "spy@33%tele"
