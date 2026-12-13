"""Radio power of a lean NR700 carrier relative to an LTE900 carrier at emergency load.

Source: 3GPP TR 38.864 v18.1.0 (Rel-18 NR network energy savings), BS power model
Tables 5.1-1/5.1-3/5.1-4/5.1-5, reference Set 2 (FR1 FDD 20 MHz), BS category 1:
  deep sleep 1, light sleep 25 (total transition 6 ms, extra energy 90 rel*ms),
  micro sleep 50 (immediate), active DL 200 at full band/PSD.
Scaling (clause 5.1): P = P_ref * (A + (1 - A) * ratio), A = 0.4 baseline.

Team assumptions (TR 38.864 models NR only; applying its table to the LTE CRS pattern
is our extrapolation, stated in the dossier):
- LTE, 2 antenna ports: CRS in 4 of 14 OFDM symbols every 1 ms over the full band,
  ~2 of 12 REs per port -> PSD ratio 1/6. Gaps of ~0.2 ms < 6 ms allow micro sleep only.
- NR, 10 MHz SCS 15 kHz, one SSB beam: ~10 active symbols per 20 ms (SSB 4, SIB1 and
  paging ~6) on ~20 of 52 RBs. Gaps of ~19 ms allow light sleep if the vendor implements it.
- Emergency traffic load rho: a fraction rho of the time runs at full active DL (200).
- UL reception (PRACH) is ignored for both RATs.
"""
from __future__ import annotations

P_MICRO, P_LIGHT, P_ACTIVE = 50.0, 25.0, 200.0
LIGHT_EXTRA_E = 90.0  # rel power x ms, ramp down + up
A_STATIC = 0.4
SYMBOLS_PER_20MS = 280  # 20 slots x 14 symbols at 15 kHz
NR_ACTIVE_SYMBOLS = 10
NR_BW_RATIO = 20 / 52
LTE_CRS_FRAC = 4 / 14
LTE_PSD_RATIO = 1 / 6


def _scaled(ratio: float) -> float:
    return P_ACTIVE * (A_STATIC + (1 - A_STATIC) * ratio)


def lte_rel_power(load: float) -> float:
    base = LTE_CRS_FRAC * _scaled(LTE_PSD_RATIO) + (1 - LTE_CRS_FRAC) * P_MICRO
    return base + load * (P_ACTIVE - base)


def nr_rel_power(load: float, sleep: str = "micro") -> float:
    duty = NR_ACTIVE_SYMBOLS / SYMBOLS_PER_20MS
    p_act = _scaled(NR_BW_RATIO)
    if sleep == "micro":
        base = duty * p_act + (1 - duty) * P_MICRO
    elif sleep == "light":
        act_ms = 20.0 * duty
        base = (act_ms * p_act + (20.0 - act_ms) * P_LIGHT + LIGHT_EXTRA_E) / 20.0
    else:
        raise ValueError(f"sleep must be 'micro' or 'light', got {sleep!r}")
    return base + load * (P_ACTIVE - base)


def nr_lean_ratio(load: float = 0.05, sleep: str = "micro") -> float:
    """NR700 lean carrier power / LTE900 carrier power, same sector, same load."""
    return nr_rel_power(load, sleep) / lte_rel_power(load)
