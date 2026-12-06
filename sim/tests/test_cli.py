from pathlib import Path

from songsong.cli import main

CFG = Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml"


def test_fetch_dry_run_lists_sources(capsys):
    assert main(["fetch", "--config", str(CFG), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "Copernicus_DSM_COG_10_N22_00_E104_00_DEM" in out
    assert "vnm_ppp_2020_constrained.tif" in out
