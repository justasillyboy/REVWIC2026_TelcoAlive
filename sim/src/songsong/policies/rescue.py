"""TelcoAlive v4 (design 2026-12-13): v3 plus a lean NR700 rescue layer and essential facilities.

Candidates are (site, mode) pairs, mode in {COVERAGE_ONLY (LTE900, every phone), NR_LEAN
(NR700, 5G phones only)}; NR_LEAN only on sites with an NR700 layer. Gain of a candidate:
  people     LTE: unserved pop (aged as in v1); NR: s * pop of cells with neither LTE nor NR
  hamlets    lam_h * pop of hamlets that get their first rescue channel (aged by hamlet dark hours)
  facilities lam_f * facilities that get their first channel (aged)
Cost, backhaul chains, relay links, pacing budget and fractional cost are those of v3.
"""
from __future__ import annotations

import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.policies.paced import AGE_SCALE_H, SongSongPaced
from songsong.radio.coverage import CoverageMap
from songsong.rescue import LN2
from songsong.stress import chain_ok
from songsong.types import Mode, Site

LTE, NR = int(Mode.COVERAGE_ONLY), int(Mode.NR_LEAN)


class SongSongRescue(SongSongPaced):
    def __init__(self, cmap: CoverageMap, sites: list[Site], p: PowerParams, cov_nr: np.ndarray,
                 parent: np.ndarray, s: float = 0.10, m: float = 0.8, lam_h: float = 1.0, lam_f: float = 0.0,
                 facilities: np.ndarray | None = None, expected_restore_h: float = 60.0, dt_h: float = 0.25):
        super().__init__(cmap, sites, p, expected_restore_h=expected_restore_h, dt_h=dt_h, parent=parent,
                         relay=True, frac_cost=True)
        self.name = "TelcoAlive-v4"
        self.cov_nr = cov_nr & cmap.cov.any(axis=0)[None, :]
        self.has_nr = np.array([s_.has_nr700 for s_ in sites])
        self.w_nr = np.array([site_power_w(s_, Mode.NR_LEAN, p) if s_.has_nr700 else np.inf for s_ in sites])
        self.s, self.m, self.lam_h, self.lam_f = s, m, lam_h, lam_f
        k = cmap.hamlet.max() + 1
        self.H = np.zeros((cmap.pop.size, k))
        self.H[np.arange(cmap.pop.size), cmap.hamlet] = 1.0
        self.hpop = self.pop @ self.H
        self.hdark = np.zeros(k)
        self.fac = np.zeros(cmap.pop.size, bool)
        if facilities is not None:
            self.fac[facilities] = True
        self.fdark = np.zeros(cmap.pop.size)

    def decide(self, state: NetState) -> np.ndarray:
        usable = np.maximum(state.soc_wh - self.floor, 0.0)
        cand_any = state.alive & ~state.powered
        budget_w = usable[cand_any].sum() / max(self.expected_restore_h - state.t_h, 1.0)
        pw = state.powered
        pok = chain_ok(pw, self.parent, self.order)
        lte_cells = self.cov[pok].any(axis=0)
        nr_cells = self.cov_nr[pok].any(axis=0) & ~lte_cells
        mode = np.where(pw, int(Mode.FULL), int(Mode.OFF))
        linked = pw.copy()
        broken = (self.A & ~(state.alive | pw)[None, :]).any(axis=1)
        cand = ((state.alive & ~pw) | (pw & ~pok)) & ~broken
        own_l = np.where(pw, 0.0, self.watts)
        own_n = np.where(pw, 0.0, self.w_nr)
        link_w = np.where(pw, 0.0, self.relay_w)
        life_l = usable / self.watts
        lifefac = np.where(pw, 1.0, np.minimum(1.0, life_l / self.reserve_h))
        scale = np.where(pw, 0.0, 1.0 / np.maximum(usable, 1.0))
        age_c = 1.0 + self.dark_h / AGE_SCALE_H
        used_w = 0.0
        thr = LN2 / max(self.s * self.m, 1e-9)
        while cand.any():
            nr_pop_h = (nr_cells * self.pop) @ self.H
            has_ch = ((lte_cells.astype(float) @ self.H) > 0) | (nr_pop_h >= thr)
            fac_ch = lte_cells | nr_cells
            need_l = np.where(lte_cells, 0.0, self.pop * age_c)
            need_n = np.where(lte_cells | nr_cells, 0.0, self.s * self.pop * age_c)
            hw = np.where(has_ch, 0.0, self.lam_h * self.hpop * (1.0 + self.hdark / AGE_SCALE_H))
            fw = np.where(self.fac & ~fac_ch, self.lam_f * (1.0 + self.fdark / AGE_SCALE_H), 0.0)
            # LTE: hamlets touched get a channel; NR: hamlet gets one if NR-only pop crosses the threshold
            g_l = self.cov @ need_l + ((self.cov.astype(float) @ self.H) > 0) @ hw + self.cov @ fw
            add_n = (self.cov_nr & ~lte_cells[None, :]) * self.pop
            gets = ((nr_pop_h[None, :] + add_n @ self.H) >= thr)
            g_n = self.cov_nr @ need_n + gets @ hw + (self.cov_nr & ~nr_cells[None, :]) @ fw
            g_n = np.where(self.has_nr, g_n, 0.0)
            chain = self.A & ~linked[None, :]
            relay_up = mode == int(Mode.RELAY)
            o_l = np.where(relay_up, own_l - link_w, own_l)
            o_n = np.where(relay_up, own_n - link_w, own_n)
            chain_cost = chain @ (link_w * scale)
            chain_w = chain @ link_w
            c_l, c_n = o_l * scale + chain_cost, np.where(self.has_nr, o_n * scale + chain_cost, np.inf)
            sc_l = np.where(cand & (g_l > 0), g_l * lifefac / np.maximum(c_l, 1e-12), -1.0)
            sc_n = np.where(cand & (g_n > 0), g_n * lifefac / np.maximum(c_n, 1e-12), -1.0)
            bl, bn = int(np.argmax(sc_l)), int(np.argmax(sc_n))
            if max(sc_l[bl], sc_n[bn]) <= 0:
                break
            use_nr = sc_n[bn] > sc_l[bl]
            best = bn if use_nr else bl
            cost_w = float((o_n if use_nr else o_l)[best] + chain_w[best])
            if used_w > 0 and used_w + cost_w > budget_w:
                break
            for i in np.flatnonzero(chain[best]):
                if not pw[i]:
                    mode[i] = int(Mode.RELAY)
                linked[i] = True
            if not pw[best]:
                mode[best] = NR if use_nr else LTE
            if use_nr:
                nr_cells |= self.cov_nr[best] & ~lte_cells
            else:
                lte_cells |= self.cov[best]
                nr_cells &= ~lte_cells
            cand[best] = False
            linked[best] = True
            used_w += cost_w
        nr_pop_h = (nr_cells * self.pop) @ self.H
        has_ch = ((lte_cells.astype(float) @ self.H) > 0) | (nr_pop_h >= thr)
        self.dark_h = np.where(lte_cells, 0.0, self.dark_h + self.dt_h)
        self.hdark = np.where(has_ch, 0.0, self.hdark + self.dt_h)
        self.fdark = np.where(lte_cells | nr_cells, 0.0, self.fdark + self.dt_h)
        return np.where(pw, int(Mode.FULL), mode)


class NRAlwaysOn:
    """Naive baseline: a v3 schedule, plus NR_LEAN on every alive NR700 site v3 left OFF, with
    the OFF sites on its backhaul chain put in RELAY."""

    def __init__(self, inner, sites: list[Site], parent: np.ndarray):
        from songsong.stress import ancestors_matrix
        self.inner, self.name = inner, inner.name + "+NR-always"
        self.has_nr = np.array([s.has_nr700 for s in sites])
        self.A = ancestors_matrix(np.asarray(parent))

    def decide(self, state: NetState) -> np.ndarray:
        modes = np.asarray(self.inner.decide(state)).copy()
        add = self.has_nr & state.alive & ~state.powered & (modes == int(Mode.OFF))
        modes[add] = NR
        need_link = (self.A[add].any(axis=0)) & (modes == int(Mode.OFF)) & state.alive & ~state.powered
        modes[need_link] = int(Mode.RELAY)
        return modes
