"""Cache key for the coverage map: everything that changes coverage, nothing that does not."""
from __future__ import annotations

import hashlib
from pathlib import Path

from songsong.config import PowerParams
from songsong.types import Region

RADIO_FIELDS = ("eirp_dbm", "rx_threshold_dbm", "link_margin_db", "hata_env", "ue_height_m")
_RADIO_SRC = sorted((Path(__file__).parent / "radio").glob("*.py")) + [Path(__file__).parent / "data" / "population.py"]


def _file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def coverage_cache_key(region: Region, p: PowerParams, sites_csv: Path, dem_paths: list[Path], pop_path: Path) -> str:
    h = hashlib.sha256()
    h.update(repr((region.bbox, region.cell_m)).encode())
    h.update(repr(tuple(getattr(p, f) for f in RADIO_FIELDS)).encode())
    for f in [sites_csv, *dem_paths, pop_path, *_RADIO_SRC]:
        h.update(_file_sha(f).encode())
    return h.hexdigest()[:16]
