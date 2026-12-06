import math
from pathlib import Path

import numpy as np

from songsong.data.sites import (load_opencellid, synthesize_hardened, synthesize_nr_layers,
                                 synthesize_sites)
from songsong.types import Region

FIX = Path(__file__).parent / "fixtures" / "ocid_sample.csv"
REGION = Region("t", (104.25, 22.10, 104.65, 22.45), 100)


def test_merge_same_operator_within_50m():
    viettel = [s for s in load_opencellid(FIX, REGION) if s.operator == "Viettel"]
    assert len(viettel) == 2  # 3 cell Viettel, 2 cell cách nhau ~5 m


def test_colocated_different_operators_are_separate():
    sites = load_opencellid(FIX, REGION)
    at_pt = [s for s in sites if abs(s.lon - 104.40) < 1e-4 and abs(s.lat - 22.30) < 1e-4]
    assert {s.operator for s in at_pt} == {"Viettel", "VNPT"}


def test_rows_without_coordinates_dropped():
    assert all(math.isfinite(s.lon) and math.isfinite(s.lat) for s in load_opencellid(FIX, REGION))


def test_lte_band_mapped_to_layer():
    assert all(set(s.layers) <= {"LTE900", "LTE1800", "LTE2100"} for s in load_opencellid(FIX, REGION))


def test_unknown_operator_gsm_and_out_of_bbox_ignored():
    ops = {s.operator for s in load_opencellid(FIX, REGION)}
    assert ops == {"Viettel", "VNPT"}


def test_synthesize_sites_inside_bbox_and_counts():
    rng = np.random.default_rng(0)
    pts = np.array([[104.3, 22.2], [104.5, 22.4], [104.6, 22.3]])
    sites = synthesize_sites(REGION, pts, np.array([100.0, 50.0, 10.0]),
                             {"Viettel": 4, "VNPT": 2}, rng)
    assert sum(s.operator == "Viettel" for s in sites) == 4
    lon0, lat0, lon1, lat1 = REGION.bbox
    assert all(lon0 <= s.lon <= lon1 and lat0 <= s.lat <= lat1 and s.synthetic for s in sites)
    assert len({s.site_id for s in sites}) == len(sites)


def test_nr_fraction_one_adds_nr_layer_to_all():
    sites = load_opencellid(FIX, REGION)
    out = synthesize_nr_layers(sites, {"Viettel": 1.0, "VNPT": 0.0}, np.random.default_rng(0))
    assert all(s.has_nr == (s.operator == "Viettel") for s in out)


def test_hardened_marks_nearest_site_per_settlement():
    sites = load_opencellid(FIX, REGION)
    out = synthesize_hardened(sites, np.array([[104.501, 22.351]]))
    hard = [s for s in out if s.hardened]
    assert len(hard) == 1 and hard[0].operator == "Viettel" and abs(hard[0].lon - 104.5) < 1e-6


def test_headerless_export_is_read():
    noheader = Path(__file__).parent / "fixtures" / "ocid_noheader.csv"
    assert len(load_opencellid(noheader, REGION)) == len(load_opencellid(FIX, REGION))


def test_hardened_with_no_sites_returns_empty():
    assert synthesize_hardened([], np.array([[104.5, 22.35]])) == []
