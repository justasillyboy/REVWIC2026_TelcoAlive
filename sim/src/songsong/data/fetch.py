"""Download open datasets once into a raw directory and record their provenance.

Files are kept whole (national WorldPop raster, 1-degree DEM tiles); cropping to the
region happens at read time with a rasterio window.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import math
from pathlib import Path

import requests

from songsong.types import Region

DEM_BASE = "https://copernicus-dem-30m.s3.amazonaws.com"
WORLDPOP_URL = (
    "https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/VNM/"
    "vnm_ppp_2020_constrained.tif"
)
OVERPASS_URLS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
OVERPASS_URL = OVERPASS_URLS[0]
USER_AGENT = "songsong-research"


def _download(url: str, dst: Path) -> None:
    tmp = dst.with_suffix(dst.suffix + ".part")
    with requests.get(url, stream=True, timeout=120, headers={"User-Agent": USER_AGENT}) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.rename(dst)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record_manifest(path: Path, url: str, manifest: Path) -> None:
    line = f"| {path.name} | {url} | {dt.date.today().isoformat()} | {_sha256(path)} |\n"
    if not manifest.exists():
        manifest.write_text("| file | source | fetched | sha256 |\n|---|---|---|---|\n", encoding="utf-8")
    with manifest.open("a", encoding="utf-8") as f:
        f.write(line)


def dem_tile_names(region: Region) -> list[str]:
    lon0, lat0, lon1, lat1 = region.bbox
    names = []
    for lat in range(math.floor(lat0), math.floor(lat1) + 1):
        for lon in range(math.floor(lon0), math.floor(lon1) + 1):
            ns = f"N{lat:02d}" if lat >= 0 else f"S{-lat:02d}"
            ew = f"E{lon:03d}" if lon >= 0 else f"W{-lon:03d}"
            names.append(f"Copernicus_DSM_COG_10_{ns}_00_{ew}_00_DEM")
    return names


def _fetch(url: str, dst: Path, manifest: Path | None) -> Path:
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        _download(url, dst)
        if manifest is not None:
            record_manifest(dst, url, manifest)
    return dst


def fetch_dem(region: Region, out_dir: Path, manifest: Path | None = None) -> list[Path]:
    return [
        _fetch(f"{DEM_BASE}/{name}/{name}.tif", Path(out_dir) / f"{name}.tif", manifest)
        for name in dem_tile_names(region)
    ]


def fetch_population(region: Region, out_dir: Path, manifest: Path | None = None) -> Path:
    return _fetch(WORLDPOP_URL, Path(out_dir) / "vnm_ppp_2020_constrained.tif", manifest)


def overpass_query(region: Region) -> str:
    lon0, lat0, lon1, lat1 = region.bbox
    bb = f"({lat0},{lon0},{lat1},{lon1})"
    return f'[out:json][timeout:120];node["place"~"^(village|hamlet|isolated_dwelling)$"]{bb};out body;'


def fetch_hamlets(region: Region, out_dir: Path, manifest: Path | None = None) -> Path:
    """Write a GeoJSON FeatureCollection of OSM settlement points in the region."""
    import json

    dst = Path(out_dir) / f"hamlets_{region.name}.geojson"
    if dst.exists():
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    last_err: Exception | None = None
    for url in OVERPASS_URLS:
        try:
            r = requests.post(url, data={"data": overpass_query(region)}, timeout=180,
                              headers={"User-Agent": USER_AGENT})
            r.raise_for_status()
            elements = r.json().get("elements", [])
            break
        except requests.RequestException as e:  # try the next public mirror
            last_err = e
    else:
        raise RuntimeError(f"all Overpass mirrors failed: {last_err}")
    feats = [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [e["lon"], e["lat"]]},
         "properties": {"osm_id": e["id"], "name": e.get("tags", {}).get("name", ""),
                        "place": e.get("tags", {}).get("place", "")}}
        for e in elements if e.get("type") == "node"
    ]
    dst.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False),
                   encoding="utf-8")
    if manifest is not None:
        record_manifest(dst, f"{url} :: {overpass_query(region)}", manifest)
    return dst
