"""Command line entry point: `songsong <command> --config <yaml>`."""
from __future__ import annotations

import argparse
from pathlib import Path

from songsong.config import load_config
import os

import numpy as np
import pandas as pd

from songsong.data import fetch
from songsong.data.population import cluster_settlements, load_population, settlement_centroids
from songsong.data.sites import load_opencellid, synthesize_hardened, synthesize_nr_layers, synthesize_sites

# Giả định vòng 1 (ghi trong data/MANIFEST.md): Lào Cai có 1.221 BTS trên ~6.364 km2;
# vùng núi thưa hơn, bbox ~1.600 km2 -> ~130 trạm, Viettel chiếm đa số ở nông thôn.
SYNTH_SITES = {"Viettel": 60, "VNPT": 40, "MobiFone": 30}
COMMUNE_LINK_M = 2500.0  # 27 cụm ~ số xã trong bbox (Bảo Yên cũ có 17 xã + phần huyện lân cận)
NR_FRACTION = {"Viettel": 0.3, "VNPT": 0.15, "MobiFone": 0.1}


def _repo_root(cfg_path: Path) -> Path:
    return cfg_path.resolve().parents[2]  # REVWIC2026/sim/configs/x.yaml -> REVWIC2026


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


def _cmd_sites(args) -> int:
    cfg = load_config(Path(args.config))
    root = _repo_root(cfg.path)
    rng = np.random.default_rng(args.seed)
    lonlat, pop = load_population(root / "data" / "raw" / "vnm_ppp_2020_constrained.tif", cfg.region)
    if args.synthetic:
        sites = synthesize_sites(cfg.region, lonlat, pop, SYNTH_SITES, rng)
    else:
        token = os.environ.get("OPENCELLID_TOKEN")
        csv = root / "data" / "raw" / "452.csv.gz"
        if not csv.exists():
            raise SystemExit(f"thiếu {csv}; tải bằng token OpenCelliD (OPENCELLID_TOKEN={'có' if token else 'chưa có'}) "
                             "hoặc chạy --synthetic")
        sites = load_opencellid(csv, cfg.region)
        if not sites:
            raise SystemExit("OpenCelliD không có cell LTE/NR nào trong bbox (dữ liệu cộng đồng thưa ở vùng núi); "
                             "chạy lại với --synthetic")
    sites = synthesize_nr_layers(sites, NR_FRACTION, rng)
    centroids, _ = settlement_centroids(lonlat, pop, cluster_settlements(lonlat, link_m=COMMUNE_LINK_M))
    sites = synthesize_hardened(sites, centroids)
    out = Path(args.out) if args.out else root / "data" / "cache" / f"sites_{cfg.region.name}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([{**s.__dict__, "layers": "|".join(s.layers)} for s in sites])
    df.to_csv(out, index=False)
    print(df.groupby("operator").size().to_string(), f"\nhardened={int(df.hardened.sum())} -> {out}")
    return 0


def build_world(cfg, root: Path):
    import hashlib
    from dataclasses import astuple

    from songsong.radio.coverage import CoverageMap, build_coverage
    from songsong.runner import World
    from songsong.types import Site

    sites_csv = root / "data" / "cache" / f"sites_{cfg.region.name}.csv"
    df = pd.read_csv(sites_csv)
    sites = [Site(r.site_id, r.operator, float(r.lon), float(r.lat), float(r.height_m),
                  tuple(str(r.layers).split("|")), bool(r.hardened), bool(r.synthetic)) for r in df.itertuples()]
    key = hashlib.sha256(sites_csv.read_bytes() + repr(astuple(cfg.power)).encode()).hexdigest()[:12]
    cache = root / "data" / "cache" / f"coverage_{cfg.region.name}_{key}.npz"
    if cache.exists():
        z = np.load(cache)
        cmap = CoverageMap(z["cov"], z["pop"], z["hamlet"], list(z["site_ids"]), z["lonlat"])
    else:
        raw = root / "data" / "raw"
        dems = [raw / f"{n}.tif" for n in fetch.dem_tile_names(cfg.region)]
        cmap = build_coverage(sites, cfg.region, dems, raw / "vnm_ppp_2020_constrained.tif", None, cfg.power)
        np.savez_compressed(cache, cov=cmap.cov, pop=cmap.pop, hamlet=cmap.hamlet,
                            site_ids=np.array(cmap.site_ids), lonlat=cmap.lonlat)
    return World(sites=sites, cmap=cmap)


def _cmd_run(args) -> int:
    import time

    from songsong.report import make_figures
    from songsong.runner import DEFAULT_POLICIES, run_experiment, summarize

    cfg = load_config(Path(args.config))
    root = _repo_root(cfg.path)
    seeds = cfg.seeds[: args.seeds] if args.seeds else cfg.seeds
    t0 = time.time()
    world = build_world(cfg, root)
    mid = seeds[len(seeds) // 2]
    df, kept = run_experiment(world, cfg, DEFAULT_POLICIES, seeds, keep={mid})
    make_figures(world, df, kept, Path(args.out))
    print(summarize(df).round(1).to_string())
    print(f"seeds={len(seeds)} sites={len(world.sites)} cells={world.cmap.pop.size} time={time.time() - t0:.1f}s")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="songsong")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="tải dữ liệu mở vào data/raw")
    f.add_argument("--config", required=True)
    f.add_argument("--dry-run", action="store_true")
    f.set_defaults(func=_cmd_fetch)
    s = sub.add_parser("sites", help="dựng danh sách trạm theo nhà mạng")
    s.add_argument("--config", required=True)
    s.add_argument("--synthetic", action="store_true")
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out")
    s.set_defaults(func=_cmd_sites)
    r = sub.add_parser("run", help="Monte Carlo các chính sách, xuất bảng và hình")
    r.add_argument("--config", required=True)
    r.add_argument("--seeds", type=int, default=0, help="chỉ chạy N seed đầu (0 = tất cả)")
    r.add_argument("--out", required=True)
    r.set_defaults(func=_cmd_run)
    args = ap.parse_args(argv)
    return args.func(args)
