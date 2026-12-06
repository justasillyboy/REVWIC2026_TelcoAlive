"""Command line entry point: `songsong <command> --config <yaml>`."""
from __future__ import annotations

import argparse
from pathlib import Path

from songsong.config import load_config
from songsong.data import fetch


def _repo_root(cfg_path: Path) -> Path:
    return cfg_path.resolve().parents[2]  # REVWIC2027/sim/configs/x.yaml -> REVWIC2027


def _cmd_fetch(args) -> int:
    cfg = load_config(Path(args.config))
    root = _repo_root(cfg.path)
    raw, manifest = root / "data" / "raw", root / "data" / "MANIFEST.md"
    if args.dry_run:
        for name in fetch.dem_tile_names(cfg.region):
            print(f"{fetch.DEM_BASE}/{name}/{name}.tif")
        print(fetch.WORLDPOP_URL)
        print(fetch.OVERPASS_URL, fetch.overpass_query(cfg.region))
        return 0
    for p in fetch.fetch_dem(cfg.region, raw, manifest):
        print("dem", p)
    print("pop", fetch.fetch_population(cfg.region, raw, manifest))
    print("hamlets", fetch.fetch_hamlets(cfg.region, raw, manifest))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="songsong")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="tải dữ liệu mở vào data/raw")
    f.add_argument("--config", required=True)
    f.add_argument("--dry-run", action="store_true")
    f.set_defaults(func=_cmd_fetch)
    args = ap.parse_args(argv)
    return args.func(args)
