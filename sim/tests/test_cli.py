from pathlib import Path

from songsong.cli import main

CFG = Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml"


def test_fetch_dry_run_lists_sources(capsys):
    assert main(["fetch", "--config", str(CFG), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "Copernicus_DSM_COG_10_N22_00_E104_00_DEM" in out
    assert "vnm_ppp_2020_constrained.tif" in out


def test_sites_synthetic_writes_csv(tmp_path):
    import pandas as pd
    import pytest

    raw = CFG.resolve().parents[2] / "data" / "raw" / "vnm_ppp_2020_constrained.tif"
    if not raw.exists():
        pytest.skip("cần data/raw (chạy songsong fetch)")
    out = tmp_path / "sites.csv"
    assert main(["sites", "--config", str(CFG), "--synthetic", "--out", str(out)]) == 0
    df = pd.read_csv(out)
    assert set(df["operator"]) == {"Viettel", "VNPT", "MobiFone"}
    assert df["synthetic"].all() and df["hardened"].any()


def test_run_two_seeds_writes_table(tmp_path):
    import pytest

    root = CFG.resolve().parents[2]
    if not (root / "data" / "cache" / "sites_baoyen.csv").exists():
        pytest.skip("cần data/cache/sites_baoyen.csv (chạy songsong sites)")
    assert main(["run", "--config", str(CFG), "--seeds", "2", "--out", str(tmp_path)]) == 0
    assert "SongSong-v0" in (tmp_path / "table_round1.md").read_text(encoding="utf-8")
