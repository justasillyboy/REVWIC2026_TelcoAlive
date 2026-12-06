import numpy as np
import pytest

from songsong.radio.pathloss import hata_rural_db, knife_edge_j_db, profile_diffraction_db


def test_knife_edge_j_at_zero():
    assert knife_edge_j_db(0.0) == pytest.approx(6.03, abs=0.02)


def test_knife_edge_negligible_below_threshold():
    assert knife_edge_j_db(-0.8) == 0.0


def test_flat_profile_has_no_diffraction():
    d = np.linspace(0, 5000, 101)
    z = np.zeros_like(d)
    assert profile_diffraction_db(z, d, 900, 30, 1.5) == 0.0


def test_ridge_blocks_more_than_flat():
    d = np.linspace(0, 5000, 101)
    z = np.zeros_like(d)
    z[50] = 200
    assert profile_diffraction_db(z, d, 900, 30, 1.5) > 15


def test_hata_increases_with_distance():
    assert hata_rural_db(900, 5, 30, 1.5) > hata_rural_db(900, 1, 30, 1.5)


def test_hata_rural_reference_value():
    # tính tay: Hata thành phố nhỏ 161,63 dB ở 10 km, trừ hiệu chỉnh nông thôn mở 28,5 dB
    assert hata_rural_db(900, 10, 30, 1.5) == pytest.approx(133.1, abs=0.3)


def test_hata_suburban_reference_value():
    from songsong.radio.pathloss import hata_db
    # 161,63 dB thành phố nhỏ - hiệu chỉnh ngoại ô 2(log(900/28))^2 + 5,4 = 9,95 dB
    assert hata_db(900, 10, 30, 1.5, env="suburban") == pytest.approx(151.7, abs=0.3)
    assert hata_db(900, 10, 30, 1.5, env="open") == pytest.approx(hata_rural_db(900, 10, 30, 1.5))
