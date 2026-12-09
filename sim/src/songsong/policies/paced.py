"""Song Song v1: v0 greedy plus energy pacing and priority for people dark the longest.

Design fixed before running (round-1 README, hypothesis 4):
- Pacing: watts switched on per step <= usable battery energy / hours until power is
  expected back (floored at 1 h). The best site is always allowed, so nobody is starved
  by rounding. expected_restore_h defaults to the scenario mean, not a tuned value.
- Priority: a cell's need is pop * (1 + hours dark so far / 6), so service rotates toward
  places that have waited longest. The policy remembers which cells it left dark.
"""
import numpy as np

from songsong.config import PowerParams
from songsong.energy import site_power_w
from songsong.policies.base import NetState
from songsong.radio.coverage import CoverageMap
from songsong.types import Mode, Site

AGE_SCALE_H = 6.0


class SongSongPaced:
    name = "SongSong-v1"

    def __init__(self, cmap: CoverageMap, sites: list[Site], p: PowerParams, expected_restore_h: float = 60.0,
                 dt_h: float = 0.25, reserve_h: float = 6.0, site_agent: bool = False,
                 parent: np.ndarray | None = None, relay: bool = False, frac_cost: bool = False):
        self.cov = cmap.cov
        self.pop = np.where(cmap.cov.any(axis=0), cmap.pop, 0.0)
        self.watts = np.array([site_power_w(s, Mode.COVERAGE_ONLY, p) for s in sites])
        self.floor = p.battery_wh * (1.0 - p.battery_dod)
        self.expected_restore_h, self.dt_h, self.reserve_h = expected_restore_h, dt_h, reserve_h
        self.dark_h = np.zeros(self.pop.size)
        self.site_agent = site_agent  # K3: use the flood forecast ("spend before it drowns")
        if site_agent:
            self.name = "SongSong-v1+agent"
        # Backhaul-aware (stress cases): a site is worth switching on only with its whole chain to a hub.
        self.A = None
        if parent is not None:
            from songsong.stress import ancestors_matrix, depth_order
            self.parent = np.asarray(parent)
            self.A = ancestors_matrix(self.parent)
            self.order = depth_order(self.parent)
            self.name = "SongSong-v1+tree" + ("+relay" if relay else "") + ("+frac" if frac_cost else "")
        self.relay, self.frac_cost = relay, frac_cost
        self.relay_w = p.relay_w

    def decide(self, state: NetState) -> np.ndarray:
        served = self.cov[state.powered].any(axis=0)
        cand = state.alive & ~state.powered
        usable = np.maximum(state.soc_wh - self.floor, 0.0)
        doomed = np.zeros_like(cand)
        if self.site_agent and state.flood_eta_h is not None:
            doomed = cand & np.isfinite(state.flood_eta_h)
        budget_w = usable[cand & ~doomed].sum() / max(self.expected_restore_h - state.t_h, 1.0)
        life = usable / self.watts
        weight = np.minimum(1.0, life / self.reserve_h) / self.watts
        # Energy of a site that will drown is lost anyway: it has no opportunity cost, so such
        # sites go first (lexicographic bonus) and do not draw on the pacing budget.
        weight = np.where(doomed, 1.0 / self.watts + 1.0, weight)
        need = np.where(served, 0.0, self.pop * (1.0 + self.dark_h / AGE_SCALE_H))
        modes = np.full(state.soc_wh.shape, int(Mode.OFF))
        used_w = 0.0
        if self.A is not None:
            return self._decide_tree(state, usable, life, budget_w)
        while cand.any():
            gain = self.cov @ need
            score = np.where(cand, gain * weight, -1.0)
            best = int(np.argmax(score))
            if gain[best] <= 0 or score[best] <= 0:
                break
            if not doomed[best] and used_w > 0 and used_w + self.watts[best] > budget_w:
                break
            modes[best] = int(Mode.COVERAGE_ONLY)
            used_w += 0.0 if doomed[best] else self.watts[best]
            served |= self.cov[best]
            need[self.cov[best]] = 0.0
            cand[best] = False
        self.dark_h = np.where(served, 0.0, self.dark_h + self.dt_h)
        return modes

    def _decide_tree(self, state: NetState, usable: np.ndarray, life: np.ndarray, budget_w: float) -> np.ndarray:
        """Backhaul-aware greedy: a candidate is a site plus the ancestors it needs.

        A powered site with a broken chain is a free candidate (its cost is the ancestors).
        relay: ancestors that are only needed as links go to RELAY (radio off, microwave on)
        instead of COVERAGE_ONLY. frac_cost: a watt costs more on a site with little energy
        left (cost = W / usable Wh), so shared hubs are not drained first.
        """
        from songsong.stress import chain_ok
        pw = state.powered
        pok = chain_ok(pw, self.parent, self.order)
        served = self.cov[pok].any(axis=0)
        need = np.where(served, 0.0, self.pop * (1.0 + self.dark_h / AGE_SCALE_H))
        mode = np.where(pw, int(Mode.FULL), int(Mode.OFF))
        linked = pw.copy()  # on air in any mode (counts as a link)
        broken = (self.A & ~(state.alive | pw)[None, :]).any(axis=1)
        cand = ((state.alive & ~pw) | (pw & ~pok)) & ~broken
        cov_w = np.where(pw, 0.0, self.watts)
        link_w = np.where(pw, 0.0, self.relay_w if self.relay else self.watts)
        lifefac = np.where(pw, 1.0, np.minimum(1.0, life / self.reserve_h))
        scale = np.where(pw, 0.0, 1.0 / np.maximum(usable, 1.0)) if self.frac_cost else np.ones_like(usable)
        used_w = 0.0
        while cand.any():
            gain = self.cov @ need
            chain = self.A & ~linked[None, :]
            own = np.where(mode == int(Mode.RELAY), cov_w - link_w, cov_w)  # upgrade a relay to coverage
            if self.relay:
                score_gain = gain
            else:
                score_gain = gain + chain @ gain
            cost_w = own + chain @ link_w
            cost = own * scale + chain @ (link_w * scale) if self.frac_cost else cost_w
            score = np.where(cand & (gain > 0), score_gain * lifefac / np.maximum(cost, 1e-9), -1.0)
            best = int(np.argmax(score))
            if score[best] <= 0:
                break
            if used_w > 0 and used_w + cost_w[best] > budget_w:
                break
            ups = list(np.flatnonzero(chain[best]))
            for i in ups:
                if not pw[i]:
                    mode[i] = int(Mode.RELAY) if self.relay else int(Mode.COVERAGE_ONLY)
                if not self.relay:
                    served |= self.cov[i]
                    need[self.cov[i]] = 0.0
                    cand[i] = False
                linked[i] = True
            if not pw[best]:
                mode[best] = int(Mode.COVERAGE_ONLY)
            served |= self.cov[best]
            need[self.cov[best]] = 0.0
            cand[best] = False
            linked[best] = True
            used_w += float(cost_w[best])
        self.dark_h = np.where(served, 0.0, self.dark_h + self.dt_h)
        return np.where(pw, int(Mode.FULL), mode)
