from conftest import tiny_world
from test_runner import TINY_CFG, tiny

from songsong.report import make_figures
from songsong.runner import DEFAULT_POLICIES, run_experiment


def test_make_figures_writes_outputs(tmp_path):
    w = tiny()
    df, kept = run_experiment(w, TINY_CFG, DEFAULT_POLICIES, seeds=[1, 2, 3], keep={2})
    paths = make_figures(w, df, kept, tmp_path)
    names = {p.name for p in paths}
    assert {"fig_dependency_map.png", "fig_connected_over_time.png", "table_round1.csv",
            "table_round1.md", "runs_round1.csv", "fig_connected_over_time_all.png"} <= names
    assert all(p.stat().st_size > 0 for p in paths)
    md = (tmp_path / "table_round1.md").read_text(encoding="utf-8")
    assert "SongSong-v0" in md and "OpenCelliD" in md
