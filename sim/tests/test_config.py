from pathlib import Path

from songsong.config import load_config

CFG = Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml"


def test_load_baoyen_config():
    cfg = load_config(CFG)
    assert cfg.region.bbox == (104.25, 22.10, 104.65, 22.45)
    assert cfg.region.cell_m == 100
    assert cfg.scenario.horizon_h == 72 and cfg.scenario.dt_h == 0.25
    assert len(cfg.seeds) == 50


def test_power_yaml_has_sources():
    cfg = load_config(CFG)
    assert cfg.power.sources, "power.yaml phải có mục sources"
    for key, entry in cfg.power.sources.items():
        assert entry.strip(), f"thiếu nguồn cho {key}"
