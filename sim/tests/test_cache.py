from dataclasses import replace
from pathlib import Path

from songsong.cache import coverage_cache_key
from songsong.config import load_config

CFG = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")


def _inputs(tmp_path):
    files = []
    for n in ("sites.csv", "dem.tif", "pop.tif"):
        f = tmp_path / n
        f.write_bytes(n.encode())
        files.append(f)
    return files


def test_key_changes_with_bbox_and_radio_params(tmp_path):
    s, d, p = _inputs(tmp_path)
    k = coverage_cache_key(CFG.region, CFG.power, s, [d], p)
    assert k != coverage_cache_key(replace(CFG.region, bbox=(104.2, 22.1, 104.6, 22.4)), CFG.power, s, [d], p)
    assert k != coverage_cache_key(CFG.region, replace(CFG.power, link_margin_db=10), s, [d], p)


def test_key_changes_with_input_file_contents(tmp_path):
    s, d, p = _inputs(tmp_path)
    k = coverage_cache_key(CFG.region, CFG.power, s, [d], p)
    d.write_bytes(b"other dem")
    assert k != coverage_cache_key(CFG.region, CFG.power, s, [d], p)


def test_key_ignores_battery_and_power_draw(tmp_path):
    s, d, p = _inputs(tmp_path)
    k = coverage_cache_key(CFG.region, CFG.power, s, [d], p)
    assert k == coverage_cache_key(CFG.region, replace(CFG.power, battery_wh=19200, lte_sector_w=400), s, [d], p)
