"""K5: where to put physical backup before the storm season (answers the dossier's mandatory
question 3, "fallback when coverage/devices/budget are limited").

Two kinds of backup, K units each:
  SAT  a satellite terminal (LEO/VSAT kit with its own battery or solar, Thông tư 14/2025 Đ6.2)
       at a hamlet: that hamlet keeps a rescue channel for the whole 72 h. No re-simulation.
  BAT  one extra battery bank at a site (48 V x 200 Ah at 70 % DoD = +6,720 Wh usable). Re-simulated
       with v3 (the operator still runs TelcoAlive).

Planner (fit on DEV seeds 1-50, both cases C1 + C8, v3):
  SAT  rank hamlets by expected people dark > 24 h (frequency x population, mean of C1 and C8).
  BAT  rank sites by sum over dark hamlet-events of pop / n_cover for the hamlets the site
       covers, plus the same credit to every ancestor on its backhaul chain (a battery on a
       hub keeps the chain up).
Baselines: most-populous hamlets (SAT) / sites covering the most people (BAT); hamlets with a
single covering site ranked by population (SAT, the K1 dependency map without simulation);
random (mean of 20 draws).
Evaluation on HELD-OUT seeds 101-150, run once. Metric: people in hamlets without a rescue
channel for > 24 h (s = 0.10, m = 0.8; rescue.py). Also: health facilities (rescue.facility_cells)
with < 24 h of channel; SAT units placed at facilities in a separate row.

Predictions, written before any planner/held-out run (diagnosis on dev seeds was run first,
results/k5/diagnose_dev.csv: in C1 5 hamlets carry ~72 % of the expected dark people;
dark hours 42 % chain breaks, 21 % dead batteries, 38 % sites idle by the pacing choice):
  Q1. C1: 5 SAT units placed by the planner cut held-out dark people >= 50 % vs v3 alone;
      5 at the most-populous hamlets cut < 15 %.
  Q2. The planner beats all three baselines for SAT and BAT at K = 5 and K = 10 in both cases.
  Q3. C8: 10 SAT units by the planner cut >= 20 %.
  Q4. 10 BAT units by the planner cut less than 10 SAT units by the planner (both cases),
      because chain breaks dominate and a battery cannot fix a broken microwave link.
  Q5. Held-out signs equal dev signs.

Development log (dev seeds only, before the held-out run):
  - Planner v1 ranked by the absolute mean over C1 and C8. C8's dark people are ~13x C1's, so
    v1 spent every unit on C8's large hamlets: C1 cut 0 % at K = 3 and 5 (single-site 33 % at K = 5).
    Changed to v2: each case weighs equally (score = share of that case's expected dark people,
    summed over cases), for SAT and BAT. Predictions Q1-Q5 unchanged.

Usage: cd sim && .venv/bin/python scripts/k5_backup.py {plan|holdout}
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import e5_rescue_layer as e5  # noqa: E402

from songsong.metrics import _longest_dark_run_steps  # noqa: E402
from songsong.policies.paced import SongSongPaced  # noqa: E402
from songsong.rescue import facility_hours, hamlet_channel  # noqa: E402
from songsong.simulate import simulate  # noqa: E402
from songsong.stress import ancestors_matrix  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results" / "k5"
CASES = ("C1 backhaul", "C8 all")
KS = (3, 5, 10)
BAT_WH = 9600 * 0.7
S, M = 0.10, 0.8


def _run(case, seed, extra_sites=()):
    cfg, w, steep, prone, parent, fac, deps = e5._world()
    hardened = np.array([s.hardened for s in w.sites])
    scen, hz = e5.build_case(case, w, cfg, seed, steep, prone, parent, hardened)
    if len(extra_sites):
        soc = scen.initial_soc_wh.copy()
        soc[list(extra_sites)] += BAT_WH
        scen = replace(scen, initial_soc_wh=soc)
    exp = sum(cfg.scenario.restore_h_range) / 2
    pol = SongSongPaced(w.cmap, w.sites, cfg.power, expected_restore_h=exp, dt_h=cfg.scenario.dt_h, parent=parent,
                        relay=True, frac_cost=True)
    return simulate(w.cmap, w.sites, scen, pol, cfg.power, hazards=hz)


def _dark(r, ham, sat_hamlets=()):
    ch = hamlet_channel(r, ham, S, M)
    if len(sat_hamlets):
        ch[:, list(sat_hamlets)] = True
    long_dark = _longest_dark_run_steps(ch) * r.dt_h > 24.0
    hpop = np.bincount(ham, weights=r.pop * r.baseline, minlength=ch.shape[1])
    return long_dark, hpop


def _base_job(job):
    cfg, w, *_ , fac, _deps = e5._world()
    r = _run(job["case"], job["seed"])
    ld, hpop = _dark(r, w.cmap.hamlet)
    fh = facility_hours(r, fac)
    return {"case": job["case"], "seed": job["seed"], "dark": ld, "hpop": hpop, "fac_h": fh}


def _bat_job(job):
    _cfg, w, *_ = e5._world()
    r = _run(job["case"], job["seed"], job["sites"])
    ld, hpop = _dark(r, w.cmap.hamlet)
    return {**{k: job[k] for k in ("case", "seed", "plan", "K")}, "dark_people": float(hpop[ld].sum())}


def _pool(fn, jobs):
    with ProcessPoolExecutor(max_workers=7) as ex:
        return list(ex.map(fn, jobs))


def make_plans(base_dev, w, parent, rng):
    ham, pop = w.cmap.hamlet, w.cmap.pop
    nh = ham.max() + 1
    hpop = np.bincount(ham, weights=pop * w.cmap.cov.any(axis=0), minlength=nh)
    # Each case counts equally: a hamlet's score is its share of that case's expected dark people,
    # summed over cases (planner v2, see the development log in the docstring).
    exp_people = np.zeros(nh)
    for case in CASES:
        bs = [b for b in base_dev if b["case"] == case]
        e = sum(b["dark"].astype(float) for b in bs) / len(bs) * hpop
        exp_people += e / max(e.sum(), 1e-9)
    cellh = np.zeros((pop.size, nh))
    cellh[np.arange(pop.size), ham] = 1.0
    cover_h = (w.cmap.cov.astype(float) @ cellh) > 0  # site x hamlet
    n_cover = cover_h.sum(axis=0)
    A = ancestors_matrix(parent)
    site_credit = cover_h @ (exp_people / np.maximum(n_cover, 1))
    site_credit = site_credit + A.T.astype(float) @ site_credit
    site_pop = w.cmap.cov @ pop
    covered = hpop > 0
    single = np.flatnonzero((n_cover == 1) & covered)
    plans = {}
    for K in KS:
        plans[("SAT", "planner", K)] = list(np.argsort(-exp_people)[:K])
        plans[("SAT", "most-populous", K)] = list(np.argsort(-hpop)[:K])
        plans[("SAT", "single-site", K)] = list(single[np.argsort(-hpop[single])][:K])
        plans[("BAT", "planner", K)] = list(np.argsort(-site_credit)[:K])
        plans[("BAT", "most-people", K)] = list(np.argsort(-site_pop)[:K])
        for j in range(20):
            plans[("SAT", f"random{j}", K)] = list(rng.choice(np.flatnonzero(covered), K, replace=False))
        for j in range(5):  # re-simulation is costlier; 5 random draws for BAT
            plans[("BAT", f"random{j}", K)] = list(rng.choice(len(w.sites), K, replace=False))
    return plans, exp_people


def evaluate(base, plans, w, seeds, tag):
    rows = []
    for b in base:
        rows.append({"case": b["case"], "seed": b["seed"], "kind": "none", "plan": "v3 only", "K": 0,
                     "dark_people": float(b["hpop"][b["dark"]].sum())})
        for (kind, plan, K), units in plans.items():
            if kind != "SAT":
                continue
            d = b["dark"].copy()
            d[units] = False
            rows.append({"case": b["case"], "seed": b["seed"], "kind": kind, "plan": plan, "K": K,
                         "dark_people": float(b["hpop"][d].sum())})
    jobs = [{"case": c, "seed": s, "plan": plan, "K": K, "sites": units}
            for (kind, plan, K), units in plans.items() if kind == "BAT" for c in CASES for s in seeds]
    for out in _pool(_bat_job, jobs):
        rows.append({**out, "kind": "BAT"})
    df = pd.DataFrame(rows)
    df["plan_group"] = df.plan.str.replace(r"random\d+", "random", regex=True)
    df.to_csv(OUT / f"runs_k5_{tag}.csv", index=False)
    t = df.groupby(["case", "kind", "plan_group", "K"]).dark_people.mean().unstack("K")
    return df, t


def facility_table(base, fac_names):
    fh = np.array([b["fac_h"] for b in base])  # seeds x facilities (baseline-covered only)
    return fh


def main(step):
    OUT.mkdir(parents=True, exist_ok=True)
    cfg, w, steep, prone, parent, fac, deps = e5._world()
    rng = np.random.default_rng(2026)
    if step == "plan":
        base_dev = _pool(_base_job, [{"case": c, "seed": s} for c in CASES for s in range(1, 51)])
        plans, exp_people = make_plans(base_dev, w, parent, rng)
        (OUT / "plans.json").write_text(json.dumps({"|".join(map(str, k)): [int(x) for x in v]
                                                    for k, v in plans.items()}, ensure_ascii=False))
        df, t = evaluate(base_dev, plans, w, range(1, 51), "dev")
        fh = np.array([b["fac_h"] for b in base_dev])
        np.save(OUT / "facility_hours_dev.npy", fh)
    else:
        plans = {tuple(int(x) if x.isdigit() else x for x in k.split("|")): v
                 for k, v in json.loads((OUT / "plans.json").read_text()).items()}
        base = _pool(_base_job, [{"case": c, "seed": s} for c in CASES for s in range(101, 151)])
        df, t = evaluate(base, plans, w, range(101, 151), "holdout")
        fh = np.array([b["fac_h"] for b in base])
        np.save(OUT / "facility_hours_holdout.npy", fh)
    print(t.round(0).to_string())
    for case in CASES:
        ref = t.loc[(case, "none", "v3 only"), 0]
        print(case, "v3 only", round(ref), "| cut % by plan:")
        print((100 * (1 - t.loc[case] / ref)).drop(index=("none", "v3 only")).round(1).to_string())
    print("facility hours: min", fh.min(axis=1).mean().round(1), "| facilities < 24 h per seed",
          (fh < 24).sum(axis=1).mean().round(2), "of", fh.shape[1])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "plan")
