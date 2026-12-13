import pytest

from songsong.nrlean import lte_rel_power, nr_lean_ratio, nr_rel_power


def test_lte_empty_matches_hand_calculation():
    # 4/14 symbols CRS at 200*(0.4+0.6/6)=100, rest micro sleep 50
    assert lte_rel_power(0.0) == pytest.approx(4 / 14 * 100 + 10 / 14 * 50)


def test_nr_micro_sleep_empty_matches_hand_calculation():
    p_act = 200 * (0.4 + 0.6 * 20 / 52)
    duty = 10 / 280
    assert nr_rel_power(0.0, "micro") == pytest.approx(duty * p_act + (1 - duty) * 50)


def test_nr_light_sleep_empty_matches_hand_calculation():
    p_act = 200 * (0.4 + 0.6 * 20 / 52)
    act_ms = 20 * 10 / 280
    expected = (act_ms * p_act + (20 - act_ms) * 25 + 90) / 20
    assert nr_rel_power(0.0, "light") == pytest.approx(expected)


def test_ratio_ranges_from_design():
    assert nr_lean_ratio(0.0, "micro") == pytest.approx(0.82, abs=0.01)
    assert nr_lean_ratio(0.0, "light") == pytest.approx(0.52, abs=0.01)


def test_load_raises_both_and_narrows_the_gap():
    assert nr_lean_ratio(0.10, "light") > nr_lean_ratio(0.0, "light")
    assert lte_rel_power(0.05) > lte_rel_power(0.0)


def test_full_load_is_parity():
    assert nr_lean_ratio(1.0, "micro") == pytest.approx(1.0)


def test_unknown_sleep_rejected():
    with pytest.raises(ValueError):
        nr_rel_power(0.0, "deep")
