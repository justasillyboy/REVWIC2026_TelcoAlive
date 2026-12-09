"""Bake the terrain albedo for the 3D shots: elevation tint + river network (D8 flow accumulation) + soft noise.

Writes assets/terrain_albedo.png (same orientation as scene_data.npz dem: row 0 = north) and
assets/dem_smooth.npy (Gaussian-smoothed DEM used for the mesh, less 30 m noise at this scale).
Usage: cd sim && .venv/bin/python ../video/tools/bake_terrain_tex.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

A = Path(__file__).resolve().parents[1] / "assets"
D = np.load(A / "scene_data.npz")
dem = D["dem"].astype(float)
sm = gaussian_filter(dem, 1.1)
np.save(A / "dem_smooth.npy", sm.astype(np.float32))

# D8 flow accumulation on the depression-filled DEM (priority-flood, Barnes et al. 2014, with epsilon)
import heapq
H, W = sm.shape
filled = sm.copy()
seen = np.zeros((H, W), bool)
pq = []
for r in range(H):
    for c in (0, W - 1):
        heapq.heappush(pq, (filled[r, c], r, c)); seen[r, c] = True
for c in range(1, W - 1):
    for r in (0, H - 1):
        heapq.heappush(pq, (filled[r, c], r, c)); seen[r, c] = True
nbr = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
while pq:
    zc, r, c = heapq.heappop(pq)
    for dr, dc in nbr:
        rr, cc = r + dr, c + dc
        if 0 <= rr < H and 0 <= cc < W and not seen[rr, cc]:
            seen[rr, cc] = True
            filled[rr, cc] = max(filled[rr, cc], zc + 1e-3)
            heapq.heappush(pq, (filled[rr, cc], rr, cc))
z = filled.ravel()
order = np.argsort(z)[::-1]
acc = np.ones(H * W)
for idx in order:
    r, c = divmod(int(idx), W)
    best, bdz = -1, 0.0
    for dr, dc in nbr:
        rr, cc = r + dr, c + dc
        if 0 <= rr < H and 0 <= cc < W:
            j = rr * W + cc
            dz = (z[idx] - z[j]) / (1.414 if dr and dc else 1.0)
            if dz > bdz:
                best, bdz = j, dz
    if best >= 0:
        acc[best] += acc[idx]
acc = acc.reshape(H, W)
river = np.clip((np.log10(acc) - 2.7) / 1.3, 0, 1) ** 0.8  # only streams with > ~500 ha upstream
river = np.maximum(river, gaussian_filter(river, 0.6) * 1.2).clip(0, 1)  # soften edges

S = 5  # upsample for a crisp texture
t = (zoom(sm, S, order=1) - sm.min()) / (sm.max() - sm.min())
rv = zoom(river, S, order=1)
rng = np.random.default_rng(3)
noise = gaussian_filter(rng.standard_normal(t.shape), 2.0)
noise = noise / noise.std() * 0.035
stops = np.array([0.0, 0.18, 0.45, 0.75, 1.0])
cols = np.array([[0.030, 0.060, 0.055],   # valley floor: dark green-teal
                 [0.045, 0.085, 0.060],   # lower slopes: forest
                 [0.075, 0.110, 0.080],
                 [0.130, 0.145, 0.125],   # upper slopes: grey-green
                 [0.240, 0.240, 0.225]])  # ridges: pale rock
rgb = np.stack([np.interp(t, stops, cols[:, k]) for k in range(3)], -1)
rgb *= (1 + noise)[..., None]
water = np.array([0.08, 0.28, 0.45])
rgb = rgb * (1 - 0.7 * rv[..., None]) + water * 0.7 * rv[..., None]
Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(A / "terrain_albedo.png")
print("albedo", rgb.shape, "river cells", int((river > 0.3).sum()))
