from pathlib import Path

import numpy as np
import pytest

from songsong.config import load_config
from songsong.energy import site_power_w, step_battery
from songsong.types import Mode, Site

P = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml").power
SITE_LTE_NR = Site("a", "Viettel", 104.3, 22.2, 30, ("LTE900", "NR2600"), False, True)
SITE_LTE = Site("b", "VNPT", 104.3, 22.2, 30, ("LTE900",), False, True)


def test_off_draws_zero():
    assert site_power_w(SITE_LTE_NR, Mode.OFF, P) == 0.0


def test_mode_ordering():
    w = [site_power_w(SITE_LTE_NR, m, P) for m in (Mode.COVERAGE_ONLY, Mode.NR_NES, Mode.FULL)]
    assert w[0] < w[1] < w[2]


def test_full_with_nr_matches_params():
    assert site_power_w(SITE_LTE_NR, Mode.FULL, P) == pytest.approx(300 + 3 * 250 + 3 * 1000)


SITE_2LTE_NR = Site("c", "Viettel", 104.3, 22.2, 30, ("LTE1800", "LTE900", "NR2600"), False, True)


def test_coverage_only_keeps_low_band_on_every_sector():
    # vùng phủ COVERAGE_ONLY = vùng phủ của sóng mang băng thấp trên cả 3 sector, nên điện phải tính cả 3 sector
    assert site_power_w(SITE_LTE_NR, Mode.COVERAGE_ONLY, P) == pytest.approx(300 + 3 * 250)


def test_single_lte_layer_site_without_nr_saves_nothing_in_coverage_only():
    # hồi quy cho lỗi review #1: không có lớp dung lượng để tắt thì không được "tiết kiệm" gì
    assert site_power_w(SITE_LTE, Mode.COVERAGE_ONLY, P) == site_power_w(SITE_LTE, Mode.FULL, P)


def test_full_counts_every_lte_carrier_and_nr():
    assert site_power_w(SITE_2LTE_NR, Mode.FULL, P) == pytest.approx(300 + 3 * 2 * 250 + 3 * 1000)
    assert site_power_w(SITE_2LTE_NR, Mode.COVERAGE_ONLY, P) == pytest.approx(300 + 3 * 250)


def test_lte_only_site_nr_nes_equals_full():
    assert site_power_w(SITE_LTE, Mode.NR_NES, P) == site_power_w(SITE_LTE, Mode.FULL, P)


def test_battery_never_below_floor_and_dies():
    soc, alive = step_battery(np.array([3000.0]), np.array([4050.0]), 0.25, np.array([2880.0]))
    assert soc[0] == pytest.approx(2880.0) and not alive[0]


def test_battery_discharges_linearly_when_above_floor():
    soc, alive = step_battery(np.array([9600.0]), np.array([550.0]), 0.25, np.array([2880.0]))
    assert soc[0] == pytest.approx(9600 - 137.5) and alive[0]


def test_zero_power_keeps_site_alive_at_floor():
    soc, alive = step_battery(np.array([2880.0]), np.array([0.0]), 0.25, np.array([2880.0]))
    assert alive[0] and soc[0] == 2880.0


SITE_NR700 = Site("d", "VNPT", 104.3, 22.2, 30, ("LTE900", "NR700"), False, True)


def test_nr_lean_cheaper_than_lte_coverage():
    from songsong.nrlean import nr_lean_ratio
    w = site_power_w(SITE_NR700, Mode.NR_LEAN, P)
    assert w == pytest.approx(300 + 3 * 250 * nr_lean_ratio(P.emergency_load, P.nr_lean_sleep))
    assert w < site_power_w(SITE_NR700, Mode.COVERAGE_ONLY, P)


def test_nr_lean_unavailable_without_nr700():
    import math
    assert math.isnan(site_power_w(SITE_LTE, Mode.NR_LEAN, P))
