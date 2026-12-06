from pathlib import Path

from songsong.config import load_config
from songsong.radio.coverage import build_coverage

P = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml").power


def test_coverage_shape_and_dtype(tiny_inputs):
    region, sites, dems, pop = tiny_inputs
    cm = build_coverage(sites, region, dems, pop, None, P)
    assert cm.cov.dtype == bool and cm.cov.shape == (len(cm.site_ids), cm.pop.size)
    assert cm.pop.sum() == 60 and cm.hamlet.shape == cm.pop.shape


def test_near_site_covers_flat_terrain_far_site_does_not(tiny_inputs):
    region, sites, dems, pop = tiny_inputs
    cm = build_coverage(sites, region, dems, pop, None, P)
    assert cm.cov[0].all() and not cm.cov[1].any()
