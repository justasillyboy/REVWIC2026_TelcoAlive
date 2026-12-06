"""Re-run round 1 with one power parameter changed at a time; print the headline columns.

Usage: uv run python scripts/sensitivity.py [n_seeds]
"""
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from songsong.cli import _repo_root, build_world
from songsong.config import load_config
from songsong.runner import DEFAULT_POLICIES, run_experiment, summarize

cfg = load_config(Path(__file__).resolve().parents[1] / "configs" / "baoyen_yagi.yaml")
n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
root = _repo_root(cfg.path)
cases = [("baseline", {}), ("lte_sector_w=150", {"lte_sector_w": 150}), ("lte_sector_w=400", {"lte_sector_w": 400}),
         ("battery_wh=4800", {"battery_wh": 4800}), ("battery_wh=19200", {"battery_wh": 19200}),
         ("hata_env=open", {"hata_env": "open"}), ("link_margin_db=10", {"link_margin_db": 10})]
rows = []
for label, change in cases:
    c = replace(cfg, power=replace(cfg.power, **change))
    s = summarize(run_experiment(build_world(c, root), c, DEFAULT_POLICIES, c.seeds[:n]))
    for pol in ("B2", "SongSong-v0", "SongSong-v1", "SongSong-v2"):
        rows.append({"case": label, "policy": pol, "ph_share_pct": s.loc[pol, "ph_share_pct"],
                     "delta_vs_B2_pct": s.loc[pol, "delta_vs_B2_pct"], "people_dark_24h": s.loc[pol, "people_dark_24h"],
                     "layer_gain_pct(B2 vs B2-site)": 100 * (s.loc["B2", "people_hours"] / s.loc["B2-site", "people_hours"] - 1)})
df = pd.DataFrame(rows)
print(df.round(1).to_string(index=False))
out = root / "results" / "round1" / "sensitivity.md"
out.write_text("| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n" +
               "\n".join("| " + " | ".join(f"{v:.1f}" if isinstance(v, float) else str(v) for v in r) + " |"
                         for r in df.itertuples(index=False)) + f"\n\nn seeds = {n}\n", encoding="utf-8")
