"""Core value types shared by every module. Units: hours (_h), W, Wh, metres."""
from __future__ import annotations

import enum
from dataclasses import dataclass

LAYERS = frozenset({"LTE900", "LTE1800", "LTE2100", "NR700", "NR2600", "NR3500"})


class Mode(enum.IntEnum):
    OFF = 0
    COVERAGE_ONLY = 1  # one low-band LTE carrier, 5G layer off
    NR_NES = 2  # all layers, NR in a network-energy-saving state
    FULL = 3
    RELAY = 4  # radio off, microwave/transmission kept on for the sites behind it
    NR_LEAN = 5  # v4: only a lean NR700 carrier (5G phones), LTE off; needs an NR700 layer


@dataclass(frozen=True)
class Site:
    site_id: str
    operator: str
    lon: float
    lat: float
    height_m: float
    layers: tuple[str, ...]
    hardened: bool
    synthetic: bool

    @property
    def has_nr(self) -> bool:
        return any(layer.startswith("NR") for layer in self.layers)

    @property
    def has_nr700(self) -> bool:
        return "NR700" in self.layers


@dataclass(frozen=True)
class Region:
    name: str
    bbox: tuple[float, float, float, float]  # lon_min, lat_min, lon_max, lat_max (EPSG:4326)
    cell_m: int
