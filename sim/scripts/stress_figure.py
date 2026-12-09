"""Print-size figure for the dossier: TelcoAlive v3 vs manual rotation (B2) in the 9 mountain stress cases,
held-out seeds 101-150. Usage: cd sim && .venv/bin/python scripts/stress_figure.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
df = pd.read_csv(ROOT / "results/stress/runs_stress_holdout.csv")
LABEL = {"C0 round-1": "Mô hình vòng 1 (không viba)", "C1 backhaul": "Có truyền dẫn viba", "C2 +landslide": "+ sạt lở phá trạm",
         "C3 +flood": "+ ngập trạm", "C4 +long outage": "+ mất điện 2–7 ngày", "C5 +no generator": "+ đường cắt, thiếu máy phát",
         "C6 +old batteries": "+ ắc quy cũ", "C7 +storm track": "+ bão quét đông → tây", "C8 all": "Tất cả cùng lúc"}
order = list(LABEL)[1:] + ["C0 round-1"]
m = df.groupby(["case", "policy"]).people_hours.mean().unstack()
d1 = 100 * (m["v1"] / m["B2"] - 1)
d3 = 100 * (m["v3"] / m["B2"] - 1)
fig, ax = plt.subplots(figsize=(6.3, 3.3), dpi=300)
y = range(len(order))
ax.barh(list(y), [d3[c] for c in order], height=0.6, color="#1f77b4")
for i, c in enumerate(order):
    ax.text(d3[c] + 0.4, i, f"{d3[c]:+.1f}%".replace(".", ","), va="center", fontsize=7)
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(list(y), [LABEL[c] for c in order], fontsize=7.5)
ax.invert_yaxis()
ax.set_xlabel("TelcoAlive: dân-giờ có liên lạc so với luân phiên bằng tay (%)", fontsize=8)
ax.set_xlim(0, 25)
ax.tick_params(axis="x", labelsize=7)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.grid(axis="x", color="#e5e5e5", lw=0.6)
ax.set_axisbelow(True)
fig.tight_layout()
out = ROOT / "results/stress/fig_stress_holdout.png"
fig.savefig(out)
print(out)
