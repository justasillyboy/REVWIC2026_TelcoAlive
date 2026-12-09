"""3D map shots of the TelcoAlive video, v2 (09/12/2026): one visual language, "light = signal".

Run:  Blender -b --factory-startup -P blender_scene_v2.py -- [--shots A,B] [--preview] [--still]
Data: assets/scene_data.npz (export_scene_data.py: seed 26, backhaul case C1, B2 and v3),
      assets/dem_smooth.npy + assets/terrain_albedo.png (bake_terrain_tex.py).

Look:
- terrain: baked albedo (elevation tint + river network), moonlight, soft rim, no glowing contours;
- people (WorldPop cells): warm amber when they have signal, deep red when dark;
- sites: short mast + hexagonal pin; operator colour when broadcasting, violet when relay-only,
  white when on grid/generator, slate when off; no tall beams;
- microwave links: thin arcs child -> parent, lit in the operator colour when the chain is serving.
Shots: A manual rotation (B2, h 4-40), B twin reveal, C grid failure, D dependency map, E v3 schedule (h 2-30), H dawn.
"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import FPS, SEGMENTS  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "build/frames_v2"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in argv
STILL = "--still" in argv
SHOTS = argv[argv.index("--shots") + 1].split(",") if "--shots" in argv else None

# ----------------------------------------------------------------------------- data
D = np.load(ROOT / "assets/scene_data.npz")
DEM = np.load(ROOT / "assets/dem_smooth.npy")
LON0, LAT0, LON1, LAT1 = D["bbox"]
WKM = (LON1 - LON0) * 111.32 * math.cos(math.radians((LAT0 + LAT1) / 2))
HKM = (LAT1 - LAT0) * 110.6
ZX = 2.2
NR_, NC_ = DEM.shape


def xy(lon, lat):
    return (lon - LON0) / (LON1 - LON0) * WKM, (lat - LAT0) / (LAT1 - LAT0) * HKM


def zat(x, y):
    c = np.clip((np.asarray(x) / WKM) * (NC_ - 1), 0, NC_ - 1)
    r = np.clip((1 - np.asarray(y) / HKM) * (NR_ - 1), 0, NR_ - 1)
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
    c1, r1 = np.minimum(c0 + 1, NC_ - 1), np.minimum(r0 + 1, NR_ - 1)
    fc, fr = c - c0, r - r0
    z = (DEM[r0, c0] * (1 - fc) * (1 - fr) + DEM[r0, c1] * fc * (1 - fr) + DEM[r1, c0] * (1 - fc) * fr + DEM[r1, c1] * fc * fr)
    return z / 1000.0 * ZX


SITE_XY = np.array([xy(*p) for p in D["site_lonlat"]])
SITE_Z = zat(SITE_XY[:, 0], SITE_XY[:, 1])
CELL_XY = np.array([xy(*p) for p in D["cell_lonlat"]])
CELL_Z = zat(CELL_XY[:, 0], CELL_XY[:, 1])
OPS = D["site_op"]
PARENT = D["parent"]
COV = D["cov"]
BASE = D["baseline"].astype(bool)
POP = D["cell_pop"]
NS, NCELL = COV.shape
LINKS = [i for i in range(NS) if PARENT[i] >= 0]  # one link per non-hub site, to its parent
NL = len(LINKS)
T_H = D["t_h"]

# ----------------------------------------------------------------------------- frame layout
SHOT_SEG = {s["shot"]: s for s in SEGMENTS if s["kind"] == "3d"}
ORDER = ["A", "B", "C", "D", "E", "H"]
FR, f = {}, 1
for k in ORDER:
    n = SHOT_SEG[k]["frames"]
    FR[k] = (f, f + n - 1)
    f += n
NF = FR["H"][1]

# ----------------------------------------------------------------------------- colours (linear, emission)
# same hues as the dashboard (#f2566d, #3d95f2, #21b981), in linear light
OPCOL = {"Viettel": np.array([0.89, 0.09, 0.15]), "VNPT": np.array([0.05, 0.30, 0.89]), "MobiFone": np.array([0.016, 0.49, 0.22])}
opc = np.array([OPCOL[o] for o in OPS])
AMBER = np.array([1.0, 0.55, 0.10]) * 2.0
RED = np.array([0.75, 0.05, 0.06]) * 0.9
NOBASE = np.array([0.0, 0.0, 0.0])
VIOLET = np.array([0.55, 0.38, 1.0]) * 1.8
WHITE = np.array([1.0, 1.0, 1.0]) * 2.4
SLATE = np.array([0.10, 0.12, 0.16])
LINK_OFF = np.array([0.012, 0.016, 0.022])
ORANGE = np.array([1.0, 0.38, 0.05]) * 2.4

cellimg = np.zeros((NF, NCELL, 4), np.float32); cellimg[..., 3] = 1
pinimg = np.zeros((NF, NS, 4), np.float32); pinimg[..., 3] = 1
linkimg = np.zeros((NF, NL, 4), np.float32); linkimg[..., 3] = 1


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def sim_state(modes, conn, serv):
    c = np.where(conn[:, None], AMBER, RED)
    c = np.where(BASE[:, None], c, NOBASE)
    pin = np.where((modes == 3)[:, None], WHITE,
                   np.where((modes == 4)[:, None], VIOLET,
                            np.where((modes >= 1)[:, None], opc * 2.2, SLATE)))
    pin = np.where(((modes >= 1) & (modes != 4) & ~serv)[:, None], opc * 0.5, pin)  # on but chain broken
    live = np.array([serv[i] and serv[PARENT[i]] for i in LINKS])
    lk = np.where(live[:, None], opc[LINKS] * 1.6, LINK_OFF)
    return c, pin, lk


lit_c = np.where(BASE[:, None], AMBER, NOBASE)
ncov = COV.sum(0)
sole = (ncov == 1) & BASE
sole_site = np.full(NCELL, -1)
sole_site[sole] = COV[:, sole].argmax(0)
sole_pop = np.bincount(sole_site[sole], weights=POP[sole], minlength=NS)


def subtree(i):
    out, st = [], [i]
    while st:
        j = st.pop()
        kids = [k for k in range(NS) if PARENT[k] == j]
        out += kids
        st += kids
    return out


# key site for shot D: the hub whose subtree keeps the most sole-served people
hub_val = {i: float(sole_pop[[i] + subtree(i)].sum()) for i in range(NS) if PARENT[i] < 0 and len(subtree(i)) >= 4}
KEY = max(hub_val, key=lambda i: hub_val[i])
KEY_TREE = [KEY] + subtree(KEY)
print("key hub", KEY, OPS[KEY], "subtree", len(KEY_TREE), "sole pop", round(hub_val[KEY]))

for k in ORDER:
    a, b = FR[k]
    n = b - a + 1
    for i in range(n):
        fi, u, sec = a + i, i / max(n - 1, 1), i / FPS
        if k == "A":  # manual rotation, hours 4..40
            st = int(np.clip((4 + 36 * u) / 0.25, 0, len(T_H) - 1))
            c, p, l = sim_state(D["b2_modes"][st], D["b2_conn"][st], D["b2_serv"][st])
        elif k == "B":  # reveal west -> east: people lights, then pins, then links
            front = WKM * ease(sec / 4.0) * 1.15
            c = np.where((CELL_XY[:, 0] < front)[:, None], lit_c * 0.85, NOBASE)
            on = SITE_XY[:, 0] < front - 2.0
            p = np.where(on[:, None], opc * 2.0, SLATE * 0.3)
            lon_ = np.array([SITE_XY[j, 0] < front - 5.0 for j in LINKS])
            l = np.where(lon_[:, None], opc[LINKS] * 1.2, LINK_OFF * 0.3)
        elif k == "C":  # grid failure sweeps east -> west
            front = WKM * (1.15 - 1.3 * ease(sec / 3.2))
            hit = CELL_XY[:, 0] > front
            c = np.where(hit[:, None], np.where(BASE[:, None], RED, NOBASE), lit_c * 0.85)
            th = SITE_XY[:, 0] > front
            blink = 0.5 + 0.5 * math.sin(sec * 9)
            p = np.where(th[:, None], ORANGE * (0.3 + 0.5 * blink), opc * 2.0)
            lh = np.array([SITE_XY[j, 0] > front for j in LINKS])
            l = np.where(lh[:, None], LINK_OFF, opc[LINKS] * 1.2)
        elif k == "D":  # dependency: sole-served people pulse, key hub's microwave tree lights up
            pulse = 0.7 + 0.3 * math.sin(sec * 2 * math.pi * 0.9)
            c = np.where(sole[:, None], ORANGE * pulse, np.where(BASE[:, None], AMBER * 0.12, NOBASE))
            p = np.tile(SLATE, (NS, 1))
            grow = ease((sec - 1.5) / 3.0)
            depth = {KEY: 0}
            for j in KEY_TREE[1:]:
                d_, q = 0, j
                while q != KEY:
                    q, d_ = PARENT[q], d_ + 1
                depth[j] = d_
            maxd = max(depth.values())
            for j in KEY_TREE:
                if grow * (maxd + 1) > depth[j]:
                    p[j] = WHITE if j == KEY else opc[j] * 2.2
            l = np.tile(LINK_OFF, (NL, 1))
            for li, j in enumerate(LINKS):
                if j in depth and grow * (maxd + 1) > depth[j]:
                    l[li] = np.array([1.0, 0.95, 0.8]) * 2.0
        elif k == "E":  # v3 schedule, hours 2..30 (the stretch where the scheduler works hardest)
            st = int(np.clip((2 + 28 * u) / 0.25, 0, len(T_H) - 1))
            c, p, l = sim_state(D["v3_modes"][st], D["v3_conn"][st], D["v3_serv"][st])
        else:  # H dawn: power returns
            r = ease((sec - 0.5) / 4.0)
            c = lit_c * r + np.where(BASE[:, None], RED, NOBASE) * (1 - r)
            p = opc * 2.0 * r + SLATE * (1 - r)
            l = opc[LINKS] * 1.2 * r + LINK_OFF * (1 - r)
        cellimg[fi - 1, :, :3], pinimg[fi - 1, :, :3], linkimg[fi - 1, :, :3] = c, p, l

# ----------------------------------------------------------------------------- blender helpers
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ROW_NODES = []


def set_row(frame):
    for c_ in ROW_NODES:
        c_.inputs["Y"].default_value = (frame - 0.5) / NF


def make_image(name, arr):
    h, w, _ = arr.shape
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.pack()
    return img


def mat_rows(name, img, strength=1.0):
    """Emission sampled from img at (uv.x, current frame row)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation, tex.extension = img, "Closest", "EXTEND"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    ROW_NODES.append(comb)
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def mesh_from(name, verts, faces, uvs=None, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f_) for f_ in faces])
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        vi = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", vi)
        layer.data.foreach_set("uv", np.asarray(uvs, np.float32)[vi].ravel())
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def principled(name, color, rough=0.6, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit is not None:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = estr
    return m, p


def look_cam(name, scene, lens=32):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.01, 3000
    cd.dof.use_dof = False
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_tgt", None)
    scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    return cam, tgt


def spline(frames_vals, fr):
    """Smooth (cosine-eased) piecewise interpolation of vectors keyed at frames."""
    fs = [a for a, _ in frames_vals]
    if fr <= fs[0]:
        return Vector(frames_vals[0][1])
    for (a, va), (b, vb) in zip(frames_vals, frames_vals[1:]):
        if a <= fr <= b:
            u = ease((fr - a) / max(b - a, 1))
            return Vector(va).lerp(Vector(vb), float(u))
    return Vector(frames_vals[-1][1])


# ----------------------------------------------------------------------------- scene
scene = bpy.context.scene
scene.name = "Map"
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = (960, 540) if PREVIEW else (1920, 1080)
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.eevee.taa_render_samples = 16 if PREVIEW else 32
try:
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
except Exception as e:
    print("view transform", e)
for attr, val in (("use_raytracing", True), ("use_shadows", True)):
    if hasattr(scene.eevee, attr):
        setattr(scene.eevee, attr, val)
# bloom via compositor glare (5.x node-group compositor)
try:
    ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
    rl = ng.nodes.new("CompositorNodeRLayers"); rl.scene = scene
    g = ng.nodes.new("CompositorNodeGlare")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    for name, val in (("Type", "Fog Glow"), ("Quality", "High")):
        if name in g.inputs:
            g.inputs[name].default_value = val
    for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH")):
        if hasattr(g, attr):
            setattr(g, attr, val)
    for name, val in (("Threshold", 1.0), ("Size", 0.5), ("Strength", 0.7)):
        if name in g.inputs:
            try:
                g.inputs[name].default_value = val
            except Exception:
                pass
    ng.links.new(rl.outputs["Image"], g.inputs["Image"])
    ng.links.new(g.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
except Exception as e:
    print("glare unavailable:", e)

# world: night gradient, animated to dawn in H
w = bpy.data.worlds.new("Sky")
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.02, 0.2
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
SKY_NIGHT = [(0.0, (0.008, 0.013, 0.030)), (1.0, (0.001, 0.002, 0.006))]
SKY_DAWN = [(0.0, (0.40, 0.24, 0.17)), (1.0, (0.02, 0.05, 0.14))]
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.0, 1.0
bg.inputs["Strength"].default_value = 1.0
scene.world = w

# terrain
rows, cols = DEM.shape
xs, ys = np.linspace(0, WKM, cols), np.linspace(HKM, 0, rows)
gx, gy = np.meshgrid(xs, ys)
verts = np.stack([gx.ravel(), gy.ravel(), (DEM / 1000.0 * ZX).ravel()], 1)
idx = np.arange(rows * cols).reshape(rows, cols)
faces = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
uvs = np.stack([gx.ravel() / WKM, gy.ravel() / HKM], 1)
tmat = bpy.data.materials.new("Terrain")
tmat.use_nodes = True
tn = tmat.node_tree
TP = next(n for n in tn.nodes if n.type == "BSDF_PRINCIPLED")
alb = tn.nodes.new("ShaderNodeTexImage")
alb.image = bpy.data.images.load(str(ROOT / "assets/terrain_albedo.png"))
alb.extension = "EXTEND"
tuv = tn.nodes.new("ShaderNodeUVMap")
tn.links.new(tuv.outputs["UV"], alb.inputs["Vector"])
gain = tn.nodes.new("ShaderNodeMath"); gain.operation = "MULTIPLY"
bright = tn.nodes.new("ShaderNodeMixRGB"); bright.blend_type = "MULTIPLY"
bright.inputs["Fac"].default_value = 1.0
bright.inputs["Color2"].default_value = (2.6, 2.6, 2.6, 1)
tn.links.new(alb.outputs["Color"], bright.inputs["Color1"])
tn.links.new(bright.outputs["Color"], TP.inputs["Base Color"])
TP.inputs["Roughness"].default_value = 0.92
terrain = mesh_from("Terrain", verts, faces, uvs, tmat)
for poly in terrain.data.polygons:
    poly.use_smooth = True
# base block sides
skirt_m, _ = principled("Skirt", (0.012, 0.016, 0.022), 0.9)
edge = ([(x, HKM) for x in xs] + [(WKM, y) for y in ys[::-1]] + [(x, 0) for x in xs[::-1]] + [(0, y) for y in ys])
sv, sf = [], []
for i, (x, y) in enumerate(edge):
    sv += [(x, y, float(zat(x, y))), (x, y, -0.5)]
for i in range(len(edge) - 1):
    sf.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
mesh_from("Skirt", sv, sf, mat=skirt_m)

# people: one small quad per populated cell
cmat = mat_rows("Cells", make_image("cellimg", cellimg), 1.0)
s = 0.07 + 0.07 * np.clip(np.log10(POP + 1) / 3, 0, 1)
cv, cf, cu = [], [], []
for i in range(NCELL):
    if not BASE[i]:
        continue
    x, y, z = CELL_XY[i, 0], CELL_XY[i, 1], CELL_Z[i] + 0.03
    h = s[i]
    b = len(cv)
    cv += [(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)]
    cf.append((b, b + 1, b + 2, b + 3))
    cu += [((i + 0.5) / NCELL, 0.5)] * 4
mesh_from("Cells", cv, cf, cu, cmat)

# sites: mast + hexagonal pin
pmat = mat_rows("Pins", make_image("pinimg", pinimg), 1.0)
mast_m, _ = principled("Mast", (0.35, 0.38, 0.42), 0.45, 0.5)
MH, PR, PH = 0.45, 0.17, 0.08
mv, mf, pv, pf, pu = [], [], [], [], []
for j in range(NS):
    x, y, z = SITE_XY[j, 0], SITE_XY[j, 1], SITE_Z[j]
    r0 = 0.018
    b = len(mv)
    mv += [(x - r0, y - r0, z), (x + r0, y - r0, z), (x + r0, y + r0, z), (x - r0, y + r0, z),
           (x - r0 * 0.5, y - r0 * 0.5, z + MH), (x + r0 * 0.5, y - r0 * 0.5, z + MH),
           (x + r0 * 0.5, y + r0 * 0.5, z + MH), (x - r0 * 0.5, y + r0 * 0.5, z + MH)]
    mf += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    rr = PR * (1.35 if PARENT[j] < 0 else 1.0)  # hubs slightly bigger
    zc = z + MH
    b = len(pv)
    for k_ in range(6):
        ang = math.pi / 3 * k_
        pv += [(x + rr * math.cos(ang), y + rr * math.sin(ang), zc), (x + rr * math.cos(ang), y + rr * math.sin(ang), zc + PH)]
    pv += [(x, y, zc), (x, y, zc + PH)]
    c0, c1 = b + 12, b + 13
    for k_ in range(6):
        a0, a1 = b + 2 * k_, b + 2 * ((k_ + 1) % 6)
        pf += [(a0, a1, a1 + 1, a0 + 1), (c1, a0 + 1, a1 + 1), (c0, a1, a0)]
    pu += [((j + 0.5) / NS, 0.5)] * 14
mesh_from("Masts", mv, mf, mat=mast_m)
mesh_from("Pins", pv, pf, pu, pmat)

# microwave links: square tubes along a shallow arc, UV.x = link index
lmat = mat_rows("Links", make_image("linkimg", linkimg), 1.0)
lv, lf, lu = [], [], []
SEG, TR = 16, 0.012
for li, j in enumerate(LINKS):
    pj = PARENT[j]
    p0 = Vector((SITE_XY[j, 0], SITE_XY[j, 1], SITE_Z[j] + MH + PH))
    p1 = Vector((SITE_XY[pj, 0], SITE_XY[pj, 1], SITE_Z[pj] + MH + PH))
    L = (p1 - p0).length
    pts = [p0.lerp(p1, t_) + Vector((0, 0, 0.12 * L * 4 * t_ * (1 - t_) / max(L, 1) ** 0.3)) for t_ in np.linspace(0, 1, SEG + 1)]
    u = (li + 0.5) / NL
    for a_, b_ in zip(pts, pts[1:]):
        d = (b_ - a_).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized() * TR
        up = Vector((0, 0, TR))
        base = len(lv)
        for q in (a_, b_):
            lv += [q + side + up, q - side + up, q - side - up, q + side - up]
        for k_ in range(4):
            lf.append((base + k_, base + (k_ + 1) % 4, base + 4 + (k_ + 1) % 4, base + 4 + k_))
        lu += [(u, 0.5)] * 8
mesh_from("Links", lv, lf, lu, lmat)

# lights: cool moon key + faint warm fill from the valley side
moon_d = bpy.data.lights.new("Moon", "SUN")
moon_d.energy, moon_d.color, moon_d.angle = 4.5, (0.62, 0.74, 1.0), math.radians(2)
moon = bpy.data.objects.new("Moon", moon_d)
scene.collection.objects.link(moon)
moon.rotation_euler = (math.radians(66), 0, math.radians(-135))
fill_d = bpy.data.lights.new("Fill", "SUN")
fill_d.energy, fill_d.color = 1.0, (0.4, 0.5, 0.7)
fill = bpy.data.objects.new("Fill", fill_d)
scene.collection.objects.link(fill)
fill.rotation_euler = (math.radians(70), 0, math.radians(60))

# cameras (km)
C = (WKM / 2, HKM / 2, 0.4)
kx, ky, kz = SITE_XY[KEY, 0], SITE_XY[KEY, 1], SITE_Z[KEY]
tree_xy = SITE_XY[KEY_TREE]
tcx, tcy = tree_xy[:, 0].mean(), tree_xy[:, 1].mean()
tz = float(zat(tcx, tcy))
TCAM = {
    "A": dict(lens=32, pos=[(0, (46, -10, 26)), (1, (38, -15, 23))], tgt=[(0, (21, 19, 0.3)), (1, (19, 20, 0.3))]),
    "B": dict(lens=28, pos=[(0, (2, -24, 36)), (0.5, (20, -17, 26)), (1, (40, -9, 20))], tgt=[(0, (20, 18, 0)), (1, (21, 21, 0.4))]),
    "C": dict(lens=30, pos=[(0, (66, 6, 27)), (1, (60, 2, 22))], tgt=[(0, (21, 20, 0.2)), (1, (22, 21, 0.2))]),
    "D": dict(lens=30, pos=[(0, (WKM / 2, -10, 40)), (0.4, (tcx - 3, tcy - 13, 15)), (1, (tcx - 1.5, tcy - 9, 10))],
              tgt=[(0, (WKM / 2, HKM / 2, 0)), (0.4, (tcx, tcy, tz)), (1, (tcx, tcy + 0.5, tz))]),
    "E": dict(lens=30, orbit=dict(r=31, z=(26, 21), a=(-100, -55))),
    "H": dict(lens=28, pos=[(0, (-16, -6, 13)), (1, (-10, 0, 11))], tgt=[(0, (22, 22, 0.3)), (1, (23, 22, 0.6))]),
}
CAMS = {}
for k, spec in TCAM.items():
    cam, tgt = look_cam(f"Cam{k}", scene, spec["lens"])
    a, b = FR[k]
    if "orbit" in spec:
        o = spec["orbit"]
        pos = []
        for i in range(5):
            u = i / 4
            ang = math.radians(o["a"][0] + (o["a"][1] - o["a"][0]) * u)
            pos.append((a + u * (b - a), (C[0] + o["r"] * math.cos(ang), C[1] + o["r"] * math.sin(ang), o["z"][0] + (o["z"][1] - o["z"][0]) * u)))
        CAMS[k] = (cam, tgt, pos, [(a, C), (b, C)], True)
    else:
        CAMS[k] = (cam, tgt, [(a + u * (b - a), p) for u, p in spec["pos"]], [(a + u * (b - a), p) for u, p in spec["tgt"]], False)


def set_frame(k, fr):
    cam, tgt, pos, tg, linear = CAMS[k]
    if linear:
        fs = [x for x, _ in pos]
        cam.location = Vector(np.array([np.interp(fr, fs, [p[i] for _, p in pos]) for i in range(3)]))
    else:
        cam.location = spline(pos, fr)
    tgt.location = spline(tg, fr)
    scene.camera = cam
    set_row(fr)
    # sky + moon: night, warming to dawn in H
    a, b = FR["H"]
    r = float(ease((fr - a - 0.5 * FPS) / (4.5 * FPS))) if k == "H" else 0.0
    for el, (_, n_), (_, d_) in zip(ramp.color_ramp.elements, SKY_NIGHT, SKY_DAWN):
        el.color = (*(np.array(n_) * (1 - r) + np.array(d_) * r), 1)
    moon_d.color = tuple(np.array((0.62, 0.74, 1.0)) * (1 - r) + np.array((1.0, 0.72, 0.5)) * r)
    moon_d.energy = 4.5 + 2.0 * r
    moon.rotation_euler = (math.radians(66 + 14 * r), 0, math.radians(-135 + 40 * r))
    bpy.context.view_layer.update()


todo = SHOTS or ORDER
for k in todo:
    a, b = FR[k]
    (OUT / k).mkdir(parents=True, exist_ok=True)
    frames = [int(a + u * (b - a)) for u in (0.1, 0.5, 0.9)] if STILL else range(a, b + 1)
    t0 = time.time()
    for fr in frames:
        out = OUT / k / (f"still_{fr:05d}.jpg" if STILL else f"f_{fr:05d}.jpg")
        if out.exists() and not STILL:
            continue
        scene.frame_set(fr)
        set_frame(k, fr)
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
    print("RENDERED", k, a, b, f"{time.time() - t0:.1f}s", flush=True)
