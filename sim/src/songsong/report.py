"""Figures and tables for the round-1 dossier."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from songsong.depend import sole_server_pop  # noqa: E402
from songsong.runner import World, summarize  # noqa: E402

LABELS = {"B0": "B0 mỗi trạm tự chạy tới cạn", "B1": "B1 tắt 5G tĩnh",
          "B2-site": "B2-site luân phiên bật/tắt nguyên trạm", "B2": "B2 luân phiên, tắt lớp 5G",
          "SongSong-v0": "Sóng Sống v0 (tham lam)",
          "SongSong-v1": "Sóng Sống v1 (nhịp năng lượng toàn vùng)",
          "SongSong-v2": "Sóng Sống v2 (nhịp theo từng trạm)"}
ATTRIB = ("Dữ liệu: WorldPop 2020, Copernicus GLO-30; vị trí trạm TỔNG HỢP "
          "(OpenCelliD, CC BY-SA 4.0, không có cell trong vùng).")


def _dependency_map(world: World, out: Path) -> Path:
    sole = sole_server_pop(world.cmap)
    fig, ax = plt.subplots(figsize=(7, 6), dpi=150)
    ll = world.cmap.lonlat
    ax.scatter(ll[:, 0], ll[:, 1], s=2, c="#bbbbbb", label="ô có dân")
    xs = [s.lon for s in world.sites]
    ys = [s.lat for s in world.sites]
    sc = ax.scatter(xs, ys, c=sole, s=18 + 60 * (sole / max(sole.max(), 1)), cmap="Reds", edgecolor="k", lw=0.3)
    hard = [i for i, s in enumerate(world.sites) if s.hardened]
    ax.scatter([xs[i] for i in hard], [ys[i] for i in hard], marker="^", facecolor="none", edgecolor="b",
               s=40, lw=0.6, label="trạm kiên cố (giả định)")
    fig.colorbar(sc, ax=ax, label="dân số chỉ trạm này phủ")
    ax.set_title("Bản đồ phụ thuộc: thôn nào chỉ còn sống nhờ trạm nào")
    ax.set_xlabel("kinh độ")
    ax.set_ylabel("vĩ độ")
    ax.legend(loc="lower left", fontsize=7)
    fig.text(0.01, 0.01, ATTRIB, fontsize=6)
    p = out / "fig_dependency_map.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def _connected_over_time(kept: dict, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for (seed, name), r in sorted(kept.items(), key=lambda kv: list(LABELS).index(kv[0][1])):
        ax.plot(r.t_h, 100 * r.connected_pop / r.baseline_pop, label=LABELS.get(name, name), lw=1.6)
    seed = next(iter(kept))[0]
    ax.set_xlabel("giờ kể từ khi mất điện lưới")
    ax.set_ylabel("% dân còn liên lạc")
    ax.set_ylim(0, 102)
    ax.set_title(f"Dân còn liên lạc theo thời gian (kịch bản seed {seed})")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.text(0.01, -0.02, ATTRIB, fontsize=6)
    p = out / "fig_connected_over_time.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def make_figures(world: World, df: pd.DataFrame, kept: dict, out_dir: Path) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    s = summarize(df)
    runs = out / "runs_round1.csv"
    df.to_csv(runs, index=False)
    csv = out / "table_round1.csv"
    s.to_csv(csv)
    md = out / "table_round1.md"
    cols = ["people_hours", "ph_ci_low", "ph_ci_high", "ph_share_pct", "delta_vs_B2_pct",
            "people_dark_24h", "hamlets_dark_24h", "t90_h_median", "p5_connected_h", "switches_median",
            "switches_max"]
    lines = ["| chính sách | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for name, row in s.iterrows():
        lines.append(f"| {name} | " + " | ".join(f"{row[c]:.1f}" for c in cols) + " |")
    lines += ["", f"n seeds = {df['seed'].nunique()}. CI 95% bootstrap (2000, seed 0) của trung bình dân-giờ.", ATTRIB]
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [_dependency_map(world, out), _connected_over_time(kept, out), csv, md, runs]
