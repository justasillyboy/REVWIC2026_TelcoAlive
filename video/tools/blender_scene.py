"""Build and render the 3D shots of the TelcoAlive round-1 video.

Run:  Blender -b --factory-startup -P blender_scene.py -- [--shots A,B] [--preview] [--still]
Terrain shots (A-E, H) use real Bao Yen data from assets/scene_data.npz: Copernicus DEM, WorldPop cells,
the 130 synthetic sites and one simulated outage (seed 26) for B2 manual rotation and TelcoAlive v1.
Site shots (F, G) are a close-up of one station in metres.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from timeline import FPS, SEGMENTS  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "build/frames"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in argv
STILL = "--still" in argv
SHOTS = None
if "--shots" in argv:
    SHOTS = argv[argv.index("--shots") + 1].split(",")

# ----------------------------------------------------------------------------- data
D = np.load(ROOT / "assets/scene_data.npz")
DEM = D["dem"]
LON0, LAT0, LON1, LAT1 = D["bbox"]
WKM = (LON1 - LON0) * 111.32 * math.cos(math.radians((LAT0 + LAT1) / 2))
HKM = (LAT1 - LAT0) * 110.6
ZX = 2.4  # vertical exaggeration
NR_, NC_ = DEM.shape


def xy(lon, lat):
    return (lon - LON0) / (LON1 - LON0) * WKM, (lat - LAT0) / (LAT1 - LAT0) * HKM


def zat(x, y):
    c = np.clip((np.asarray(x) / WKM) * (NC_ - 1), 0, NC_ - 1)
    r = np.clip((1 - np.asarray(y) / HKM) * (NR_ - 1), 0, NR_ - 1)
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
    c1, r1 = np.minimum(c0 + 1, NC_ - 1), np.minimum(r0 + 1, NR_ - 1)
    fc, fr = c - c0, r - r0
    z = (DEM[r0, c0] * (1 - fc) * (1 - fr) + DEM[r0, c1] * fc * (1 - fr)
         + DEM[r1, c0] * (1 - fc) * fr + DEM[r1, c1] * fc * fr)
    return z / 1000.0 * ZX


SITE_XY = np.array([xy(*p) for p in D["site_lonlat"]])
SITE_Z = zat(SITE_XY[:, 0], SITE_XY[:, 1])
CELL_XY = np.array([xy(*p) for p in D["cell_lonlat"]])
CELL_Z = zat(CELL_XY[:, 0], CELL_XY[:, 1])
OPS = D["site_op"]
COV = D["cov"]  # (sites, cells)
BASE = D["baseline"].astype(bool)
POP = D["cell_pop"]
NS, NCELL = COV.shape

# ----------------------------------------------------------------------------- shot frame layout
SHOT_SEG = {s["shot"]: s for s in SEGMENTS if s["kind"] == "3d"}
ORDER = ["A", "B", "C", "D", "E", "H", "F", "G"]
TERRAIN = ["A", "B", "C", "D", "E", "H"]
FR = {}
f = 1
for k in ORDER:
    n = SHOT_SEG[k]["frames"]
    FR[k] = (f, f + n - 1)
    f += n
TOTAL_TERRAIN_FRAMES = FR["H"][1]

# ----------------------------------------------------------------------------- per-frame colour tables
OPCOL = {"Viettel": np.array([1.0, 0.16, 0.2]), "VNPT": np.array([0.12, 0.5, 1.0]),
         "MobiFone": np.array([0.25, 1.0, 0.45])}
WARM = np.array([1.0, 0.5, 0.12]) * 1.7
CONN = np.array([0.08, 0.78, 1.0]) * 1.7
DARK = np.array([0.55, 0.035, 0.02]) * 0.75
NOBASE = np.array([0.02, 0.025, 0.03])
TOFF = np.array([0.06, 0.06, 0.07])
AMBER = np.array([1.0, 0.5, 0.03]) * 1.4
opc = np.array([OPCOL[o] for o in OPS])

ncov = COV.sum(0)
ncov_all = COV.sum(0)
sole = (ncov_all == 1) & BASE
sole_site = np.full(NCELL, -1)
sole_site[sole] = COV[:, sole].argmax(0)
sole_pop_by_site = np.bincount(sole_site[sole], weights=POP[sole], minlength=NS)
KEY = int(sole_pop_by_site.argmax())
print("key site", KEY, OPS[KEY], "sole pop", round(sole_pop_by_site[KEY]))

cellimg = np.zeros((TOTAL_TERRAIN_FRAMES, NCELL, 4), np.float32)
towimg = np.zeros((TOTAL_TERRAIN_FRAMES, NS, 4), np.float32)  # rgb + beam alpha in a
cellimg[..., 3] = 1
T_H = D["t_h"]


def put_state(fi, cellrgb, towrgb, beam):
    cellimg[fi - 1, :, :3] = cellrgb
    towimg[fi - 1, :, :3] = towrgb
    towimg[fi - 1, :, 3] = beam


def sim_state(modes_row, conn_row):
    c = np.where(conn_row[:, None], CONN, DARK)
    c = np.where(BASE[:, None], c, NOBASE)
    m = modes_row
    t = np.where((m == 3)[:, None], opc * 1.9, np.where((m >= 1)[:, None], opc * 1.1, TOFF))
    b = np.where(m == 3, 1.0, np.where(m >= 1, 0.5, 0.0))
    return c, t, b


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


lit_c = np.where(BASE[:, None], WARM, NOBASE)
for k in TERRAIN:
    a, b = FR[k]
    n = b - a + 1
    for i in range(n):
        fi = a + i
        u = i / max(n - 1, 1)
        sec = i / FPS
        if k == "A":  # manual rotation B2 through hours 4..40, storm mood
            step = int(np.clip((4 + 36 * u) / 0.25, 0, len(T_H) - 1))
            c, t, bm = sim_state(D["b2_modes"][step], D["b2_conn"][step])
            put_state(fi, c, t, bm)
        elif k == "B":  # digital twin reveal west->east
            front = WKM * ease(sec / 3.2) * 1.15
            on = CELL_XY[:, 0] < front
            c = np.where(on[:, None], lit_c, NOBASE * 0.5)
            ton = SITE_XY[:, 0] < front
            put_state(fi, c, np.where(ton[:, None], opc * 1.8, TOFF), np.where(ton, 0.9, 0.0))
        elif k == "C":  # grid failure sweeps east->west
            front = WKM * (1.15 - 1.3 * ease(sec / 3.4))
            hit = CELL_XY[:, 0] > front
            c = np.where(hit[:, None], np.where(BASE[:, None], DARK, NOBASE), lit_c)
            thit = SITE_XY[:, 0] > front
            put_state(fi, c, np.where(thit[:, None], AMBER, opc * 1.8), np.where(thit, 0.25, 0.9))
        elif k == "D":  # dependency map
            pulse = 0.65 + 0.35 * math.sin(sec * 2 * math.pi * 1.2)
            c = np.where(sole[:, None], np.array([1.0, 0.3, 0.04]) * 1.8 * pulse,
                         np.where((ncov >= 2)[:, None] & BASE[:, None],
                                  np.array([0.05, 0.3, 0.36]) * (0.5 + 0.2 * np.minimum(ncov, 4))[:, None], NOBASE))
            t = np.tile(TOFF * 2, (NS, 1))
            bm = np.zeros(NS)
            t[KEY] = np.array([1.0, 0.9, 0.7]) * 2.2 * pulse
            bm[KEY] = 1.0
            put_state(fi, c, t, bm)
        elif k == "E":  # TelcoAlive v1 schedule, hours 0..72
            step = int(np.clip(u * (len(T_H) - 1), 0, len(T_H) - 1))
            c, t, bm = sim_state(D["v1_modes"][step], D["v1_conn"][step])
            put_state(fi, c, t, bm)
        elif k == "H":  # dawn, power back
            r = ease((sec - 0.5) / 4.0)
            c = lit_c * r + np.where(BASE[:, None], DARK, NOBASE) * (1 - r)
            put_state(fi, c, opc * 1.8 * r + AMBER * (1 - r) * 0.5, np.full(NS, 0.2 + 0.7 * r))

# ----------------------------------------------------------------------------- blender helpers
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


ROW_NODES = []  # CombineXYZ nodes whose Y = image row; set per frame in the render loop


def set_row(frame):
    for c_ in ROW_NODES:
        c_.inputs["Y"].default_value = (frame - 0.5) / TOTAL_TERRAIN_FRAMES


def mat_emission_image(name, img, vnode_name, alpha=False, strength=1.0):
    """Emission sampled from img at (uv.x, row). row = z of RowClock, recovered as Position - ObjectCoord(RowClock):
    EEVEE bakes a Value node into the shader, but object transforms update every frame."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    val = None
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    tex.extension = "EXTEND"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    ROW_NODES.append(comb)
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 0.55
        grad = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["UV"], grad.inputs[0])
        fade = nt.nodes.new("ShaderNodeMath")  # fade along beam height (uv.y 0..1)
        fade.operation = "SUBTRACT"
        fade.inputs[0].default_value = 1.0
        nt.links.new(grad.outputs["Y"], fade.inputs[1])
        mul2 = nt.nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
        nt.links.new(mul.outputs[0], mul2.inputs[0])
        nt.links.new(fade.outputs[0], mul2.inputs[1])
        nt.links.new(mul2.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, val


def make_image(name, arr):
    h, w, _ = arr.shape
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.pack()
    return img


def key_rows(_unused, total):
    pass


def _fcurves(ad):
    """F-curves of this ID only (5.x layered actions may share one action across object and data slots)."""
    act = ad.action
    if act is None:
        return []
    if hasattr(act, "fcurves") and not getattr(act, "layers", None):
        return list(act.fcurves)
    slot = getattr(ad, "action_slot", None)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            cb = strip.channelbag(slot) if slot is not None else None
            if cb is not None:
                out.extend(cb.fcurves)
    return out


def mesh_from(name, verts, faces, uvs=None, mat=None, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f_) for f_ in faces])
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        vi = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", vi)
        layer.data.foreach_set("uv", np.asarray(uvs, np.float32)[vi].ravel())
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def principled(name, color, rough=0.6, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit is not None:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m, p


def look_cam(name, scene, lens=32):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    cd.clip_end = 3000
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_tgt", None)
    scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return cam, tgt


VIS = []  # (object, first_frame, last_frame): rendered only inside the range


def show_between(ob, a, b):
    VIS.append((ob, a, b))


def keys(ob, path, frames_vals, interp="BEZIER"):
    for fr, v in frames_vals:
        setattr(ob, path, v) if not isinstance(v, (tuple, list)) else setattr(ob, path, Vector(v))
        ob.keyframe_insert(path, frame=fr)
    if ob.animation_data:
        for fc in _fcurves(ob.animation_data):
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def setup_render(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960 if PREVIEW else 1920
    scene.render.resolution_y = 540 if PREVIEW else 1080
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 93
    scene.eevee.taa_render_samples = 16 if PREVIEW else 24
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
    except Exception as e:
        print("view transform", e)
    scene.render.use_motion_blur = False
    scene.eevee.use_raytracing = True
    # bloom through the compositor (EEVEE Next has no bloom toggle; 5.x uses a compositor node group)
    try:
        ng = bpy.data.node_groups.new(scene.name + "_comp", "CompositorNodeTree")
        rl = ng.nodes.new("CompositorNodeRLayers")
        rl.scene = scene
        g = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for name, val in (("Type", "Fog Glow"), ("Quality", "High")):
            if name in g.inputs:
                g.inputs[name].default_value = val
        for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "HIGH")):
            if hasattr(g, attr):
                setattr(g, attr, val)
        for name, val in (("Threshold", 0.9), ("Size", 0.55), ("Strength", 0.9)):
            if name in g.inputs:
                try:
                    g.inputs[name].default_value = val
                except Exception:
                    pass
        ng.links.new(rl.outputs["Image"], g.inputs["Image"])
        ng.links.new(g.outputs["Image"], out.inputs[0])
        scene.compositing_node_group = ng
        print("glare: compositor ok", [i.name for i in g.inputs])
    except Exception as e:
        print("glare: compositor unavailable:", e)


def world(scene, name, top, bottom, strength=1.0):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*top, 1)
    mapr = nt.nodes.new("ShaderNodeMapRange")
    mapr.inputs["From Min"].default_value = -1
    mapr.inputs["From Max"].default_value = 1
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
    nt.links.new(mapr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    scene.world = w
    return w, ramp, bg


# ============================================================================= TERRAIN SCENE
ter = bpy.context.scene
ter.name = "Terrain"
setup_render(ter)
wT, wramp, wbg = world(ter, "NightSky", (0.012, 0.02, 0.05), (0.002, 0.004, 0.01), 1.0)

# terrain mesh
step = 1
rows, cols = DEM.shape
xs = np.linspace(0, WKM, cols)
ys = np.linspace(HKM, 0, rows)
gx, gy = np.meshgrid(xs, ys)
gz = DEM / 1000.0 * ZX
verts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
idx = np.arange(rows * cols).reshape(rows, cols)
faces = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
tmat = bpy.data.materials.new("Terrain")
tmat.use_nodes = True
nt = tmat.node_tree
P = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
geo = nt.nodes.new("ShaderNodeNewGeometry")
sepp = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(geo.outputs["Position"], sepp.inputs[0])
ramp = nt.nodes.new("ShaderNodeValToRGB")
cr = ramp.color_ramp
cr.elements[0].position = 0.0
cr.elements[0].color = (0.05, 0.11, 0.07, 1)
cr.elements[1].position = 1.0
cr.elements[1].color = (0.22, 0.23, 0.2, 1)
e = cr.elements.new(0.35)
e.color = (0.07, 0.15, 0.08, 1)
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.1
mr.inputs["From Max"].default_value = 2.9
nt.links.new(sepp.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], P.inputs["Base Color"])
P.inputs["Roughness"].default_value = 0.85
# glowing contour lines every 100 m of real elevation
cm = nt.nodes.new("ShaderNodeMath")
cm.operation = "MULTIPLY"
cm.inputs[1].default_value = 1000 / ZX / 100
nt.links.new(sepp.outputs["Z"], cm.inputs[0])
fr_ = nt.nodes.new("ShaderNodeMath")
fr_.operation = "FRACT"
nt.links.new(cm.outputs[0], fr_.inputs[0])
pp = nt.nodes.new("ShaderNodeMath")
pp.operation = "PINGPONG"
pp.inputs[1].default_value = 0.5
nt.links.new(fr_.outputs[0], pp.inputs[0])
sm = nt.nodes.new("ShaderNodeMapRange")
sm.inputs["From Min"].default_value = 0.0
sm.inputs["From Max"].default_value = 0.045
sm.inputs["To Min"].default_value = 1.0
sm.inputs["To Max"].default_value = 0.0
nt.links.new(pp.outputs[0], sm.inputs["Value"])
cstr = nt.nodes.new("ShaderNodeMath")
cstr.operation = "MULTIPLY"
cstr.name = "ContourStrength"
cstr.inputs[1].default_value = 0.12
nt.links.new(sm.outputs["Result"], cstr.inputs[0])
P.inputs["Emission Color"].default_value = (0.1, 0.55, 0.65, 1)
nt.links.new(cstr.outputs[0], P.inputs["Emission Strength"])
terrain = mesh_from("Terrain", verts, faces, mat=tmat)
for poly in terrain.data.polygons:
    poly.use_smooth = True

# side skirt so the block reads as a model when seen from low angles
skirt_m, _ = principled("Skirt", (0.01, 0.012, 0.015), 0.9)
edge_pts = ([(x, HKM) for x in xs] + [(WKM, y) for y in ys[::-1]] + [(x, 0) for x in xs[::-1]] + [(0, y) for y in ys])
sv, sf = [], []
for i, (x, y) in enumerate(edge_pts):
    sv += [(x, y, float(zat(x, y))), (x, y, -0.6)]
for i in range(len(edge_pts) - 1):
    a = 2 * i
    sf.append((a, a + 1, a + 3, a + 2))
mesh_from("Skirt", sv, sf, mat=skirt_m)

# cells (populated 100 m cells): one quad each, UV.x = cell index
cell_tex = make_image("cellimg", cellimg)
cmat, cval = mat_emission_image("Cells", cell_tex, "row")
key_rows(cval, TOTAL_TERRAIN_FRAMES)
s = 0.11 + 0.1 * np.clip(np.log10(POP + 1) / 3, 0, 1)
cv, cf, cu = [], [], []
for i in range(NCELL):
    x, y, z = CELL_XY[i, 0], CELL_XY[i, 1], CELL_Z[i] + 0.035
    h = s[i]
    b = len(cv)
    cv += [(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)]
    cf.append((b, b + 1, b + 2, b + 3))
    u = (i + 0.5) / NCELL
    cu += [(u, 0.5)] * 4
mesh_from("Cells", cv, cf, cu, cmat)

# towers: mast + head + beam, UV.x = site index
tow_tex = make_image("towimg", towimg)
hmat, hval = mat_emission_image("Heads", tow_tex, "row", strength=1.0)
key_rows(hval, TOTAL_TERRAIN_FRAMES)
bmat, bval = mat_emission_image("Beams", tow_tex, "row", alpha=True, strength=1.4)
key_rows(bval, TOTAL_TERRAIN_FRAMES)
mast_m, _ = principled("Mast", (0.5, 0.52, 0.55), 0.4, 0.6, emit=(0.3, 0.35, 0.4), estr=0.15)
MH, HR, BH = 0.6, 0.12, 2.2
mv, mf, hv, hf, hu, bv, bf, bu = [], [], [], [], [], [], [], []
seg = 8
for j in range(NS):
    x, y, z = SITE_XY[j, 0], SITE_XY[j, 1], SITE_Z[j]
    u = (j + 0.5) / NS
    # mast: 4-sided tapered
    b = len(mv)
    r0, r1 = 0.035, 0.012
    mv += [(x - r0, y - r0, z), (x + r0, y - r0, z), (x + r0, y + r0, z), (x - r0, y + r0, z),
           (x - r1, y - r1, z + MH), (x + r1, y - r1, z + MH), (x + r1, y + r1, z + MH), (x - r1, y + r1, z + MH)]
    mf += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    # head: octahedron-ish diamond
    b = len(hv)
    zc = z + MH + HR
    hv += [(x, y, zc + HR * 1.3), (x, y, zc - HR * 1.3), (x + HR, y, zc), (x, y + HR, zc), (x - HR, y, zc), (x, y - HR, zc)]
    for k_ in range(4):
        a1, a2 = b + 2 + k_, b + 2 + (k_ + 1) % 4
        hf += [(b, a1, a2), (b + 1, a2, a1)]
    hu += [(u, 0.5)] * 6
    # beam: open cylinder, uv.y = height fraction
    b = len(bv)
    for k_ in range(seg):
        ang = 2 * math.pi * k_ / seg
        bv += [(x + 0.04 * math.cos(ang), y + 0.04 * math.sin(ang), zc),
               (x + 0.11 * math.cos(ang), y + 0.11 * math.sin(ang), zc + BH)]
        bu += [(u, 0.0), (u, 1.0)]
    for k_ in range(seg):
        a1, a2 = b + 2 * k_, b + 2 * ((k_ + 1) % seg)
        bf.append((a1, a2, a2 + 1, a1 + 1))
mesh_from("Masts", mv, mf, mat=mast_m)
mesh_from("Heads", hv, hf, hu, hmat)
mesh_from("Beams", bv, bf, bu, bmat)

# shot D: ring + links from the key tower to the cells only it serves
kx, ky, kz = SITE_XY[KEY, 0], SITE_XY[KEY, 1], SITE_Z[KEY]
ring_m, ring_p = principled("Ring", (0, 0, 0), 1, emit=(1.0, 0.5, 0.15), estr=6)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.045, location=(kx, ky, kz + 0.9))
ring = bpy.context.active_object
ring.data.materials.append(ring_m)
d0, d1 = FR["D"]
dr = d0 + int(0.4 * (d1 - d0))
keys(ring, "scale", [(dr, (0.05, 0.05, 0.05)), (dr + 14, (1.6, 1.6, 1.6)), (d1, (1.9, 1.9, 1.9))])
show_between(ring, dr, d1)
link_m, _ = principled("Link", (0, 0, 0), 1, emit=(1.0, 0.45, 0.1), estr=5)
cells_k = np.where(sole_site == KEY)[0]
cells_k = cells_k[np.argsort(-POP[cells_k])][:28]
for n_, ci in enumerate(cells_k):
    cu_ = bpy.data.curves.new(f"link{n_}", "CURVE")
    cu_.dimensions = "3D"
    cu_.bevel_depth = 0.035
    sp = cu_.splines.new("BEZIER")
    sp.bezier_points.add(1)
    p0 = Vector((kx, ky, kz + MH + HR))
    p1 = Vector((CELL_XY[ci, 0], CELL_XY[ci, 1], CELL_Z[ci] + 0.04))
    mid = (p0 + p1) / 2 + Vector((0, 0, 0.6 + 0.1 * (p0 - p1).length))
    for bp, pt in zip(sp.bezier_points, (p0, p1)):
        bp.co = pt
        bp.handle_left_type = bp.handle_right_type = "FREE"
    sp.bezier_points[0].handle_right = p0 + (mid - p0) * 0.7
    sp.bezier_points[0].handle_left = p0
    sp.bezier_points[1].handle_left = p1 + (mid - p1) * 0.7
    sp.bezier_points[1].handle_right = p1
    ob = bpy.data.objects.new(f"link{n_}", cu_)
    ter.collection.objects.link(ob)
    cu_.materials.append(link_m)
    st = d0 + int(0.45 * (d1 - d0)) + n_ * 2
    cu_.bevel_factor_end = 0.0
    cu_.keyframe_insert("bevel_factor_end", frame=st)
    cu_.bevel_factor_end = 1.0
    cu_.keyframe_insert("bevel_factor_end", frame=st + 16)
    show_between(ob, d0, d1)

# light: moon; warm sun for dawn shot
moon_d = bpy.data.lights.new("Moon", "SUN")
moon_d.energy = 2.6
moon_d.color = (0.55, 0.68, 1.0)
moon_d.angle = math.radians(3)
moon = bpy.data.objects.new("Moon", moon_d)
ter.collection.objects.link(moon)
moon.rotation_euler = (math.radians(58), 0, math.radians(-140))
h0, h1 = FR["H"]
moon_d.energy = 2.6
moon_d.keyframe_insert("energy", frame=h0)
moon_d.color = (0.55, 0.68, 1.0)
moon_d.keyframe_insert("color", frame=h0)
moon_d.energy = 4.5
moon_d.keyframe_insert("energy", frame=h0 + 120)
moon_d.color = (1.0, 0.62, 0.35)
moon_d.keyframe_insert("color", frame=h0 + 120)
keys(moon, "rotation_euler", [(h0, (math.radians(58), 0, math.radians(-140))),
                              (h0 + 1, (math.radians(84), 0, math.radians(-95))),
                              (h1, (math.radians(76), 0, math.radians(-100)))], "LINEAR")
for el, col in ((wramp.color_ramp.elements[1], (0.012, 0.02, 0.05, 1)), (wramp.color_ramp.elements[0], (0.002, 0.004, 0.01, 1))):
    el.color = col
    el.keyframe_insert("color", frame=h0)
wramp.color_ramp.elements[1].color = (0.08, 0.13, 0.32, 1)
wramp.color_ramp.elements[1].keyframe_insert("color", frame=h0 + 130)
wramp.color_ramp.elements[0].color = (0.85, 0.36, 0.14, 1)
wramp.color_ramp.elements[0].keyframe_insert("color", frame=h0 + 130)

# cameras (km units)
C = (WKM / 2, HKM / 2, 0.5)
TCAM = {
    "A": dict(lens=30, pos=[(0, (44, -12, 27)), (1, (36, -17, 24))], tgt=[(0, (21, 19, 0.3)), (1, (19, 20, 0.3))]),
    "B": dict(lens=28, pos=[(0, (2, -22, 34)), (0.55, (20, -16, 25)), (1, (38, -9, 19))],
              tgt=[(0, (20, 18, 0)), (1, (20, 21, 0.4))]),
    "C": dict(lens=30, pos=[(0, (68, 8, 28)), (1, (62, 4, 23))], tgt=[(0, (21, 20, 0.2)), (1, (22, 21, 0.2))]),
    "D": dict(lens=30, pos=[(0, (WKM / 2, -8, 42)), (0.45, (kx - 2, ky - 9, 14)), (1, (kx - 1.0, ky - 5.5, 7.0))],
              tgt=[(0, (WKM / 2, HKM / 2, 0)), (0.45, (kx, ky, kz)), (1, (kx, ky + 0.3, kz))]),
    "E": dict(lens=30, orbit=dict(r=31, z=(27, 22), a=(-100, -50))),
    "H": dict(lens=28, pos=[(0, (-16, -6, 14)), (1, (-10, 0, 12))], tgt=[(0, (22, 22, 0.3)), (1, (23, 22, 0.6))]),
}
cams = {}
for k, spec in TCAM.items():
    cam, tgt = look_cam(f"Cam{k}", ter, spec["lens"])
    a, b = FR[k]
    if "orbit" in spec:
        o = spec["orbit"]
        fv = []
        for i in range(0, 5):
            u = i / 4
            ang = math.radians(o["a"][0] + (o["a"][1] - o["a"][0]) * u)
            fv.append((a + u * (b - a), (C[0] + o["r"] * math.cos(ang), C[1] + o["r"] * math.sin(ang),
                                         o["z"][0] + (o["z"][1] - o["z"][0]) * u)))
        keys(cam, "location", fv, "LINEAR")
        keys(tgt, "location", [(a, C), (b, C)], "LINEAR")
    else:
        keys(cam, "location", [(a + u * (b - a), p) for u, p in spec["pos"]])
        keys(tgt, "location", [(a + u * (b - a), p) for u, p in spec["tgt"]])
    cams[k] = cam

# ============================================================================= SITE SCENE (metres)
site = bpy.data.scenes.new("Site")
setup_render(site)
world(site, "DuskSky", (0.05, 0.07, 0.14), (0.012, 0.014, 0.02), 1.0)
SC = site.collection


def box(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    [c_.objects.unlink(ob) for c_ in list(ob.users_collection)]
    SC.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.active_object
    ob.name = name
    [c_.objects.unlink(ob) for c_ in list(ob.users_collection)]
    SC.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


ground_m, gp = principled("Ground", (0.05, 0.07, 0.04), 0.95)
noise = ground_m.node_tree.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 0.6
gramp = ground_m.node_tree.nodes.new("ShaderNodeValToRGB")
gramp.color_ramp.elements[0].color = (0.03, 0.05, 0.025, 1)
gramp.color_ramp.elements[1].color = (0.09, 0.08, 0.05, 1)
ground_m.node_tree.links.new(noise.outputs["Fac"], gramp.inputs["Fac"])
ground_m.node_tree.links.new(gramp.outputs["Color"], gp.inputs["Base Color"])
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
g = bpy.context.active_object
[c_.objects.unlink(g) for c_ in list(g.users_collection)]
SC.objects.link(g)
g.data.materials.append(ground_m)

# hills behind, from a corner of the real DEM
sub = DEM[40:140, 220:340] / 1000.0
hv_ = []
hr, hc = sub.shape
for r in range(hr):
    for c in range(hc):
        hv_.append(((c / (hc - 1) - 0.5) * 900, 140 + (1 - r / (hr - 1)) * 600, (sub[r, c] - sub.min()) * 260 - 5))
hidx = np.arange(hr * hc).reshape(hr, hc)
hfaces = np.stack([hidx[:-1, :-1].ravel(), hidx[1:, :-1].ravel(), hidx[1:, 1:].ravel(), hidx[:-1, 1:].ravel()], 1)
hill_m, _ = principled("Hills", (0.025, 0.04, 0.03), 0.95)
hills = mesh_from("Hills", hv_, hfaces, mat=hill_m, coll=SC)
for poly in hills.data.polygons:
    poly.use_smooth = True

conc_m, _ = principled("Concrete", (0.35, 0.34, 0.32), 0.85)
steel_m, _ = principled("Steel", (0.62, 0.64, 0.66), 0.35, 0.9)
cab_m, _ = principled("Cabinet", (0.75, 0.77, 0.78), 0.45, 0.3)
gen_m, _ = principled("Generator", (0.12, 0.42, 0.22), 0.5, 0.2)
lte_m, _ = principled("LTEpanel", (0.85, 0.86, 0.87), 0.5)
aau_m, _ = principled("AAU", (0.16, 0.17, 0.19), 0.4, 0.4)
box("Pad", (7, 7, 0.25), (0, 0, 0.125), conc_m)
# lattice mast, 24 m
legs = [(-0.9, -0.9), (0.9, -0.9), (0.9, 0.9), (-0.9, 0.9)]
TOP = 24.0
for i, (lx, ly) in enumerate(legs):
    top = (lx * 0.35, ly * 0.35, TOP)
    bot = Vector((lx, ly, 0.25))
    vec = Vector(top) - bot
    mid = bot + vec / 2
    rot = vec.to_track_quat("Z", "Y").to_euler()
    cyl(f"leg{i}", 0.06, vec.length, mid, steel_m, rot, 8)
for lev in np.arange(1.5, TOP, 2.2):
    f_ = 1 - (lev / TOP) * 0.65
    for i in range(4):
        a_ = Vector((legs[i][0] * f_, legs[i][1] * f_, lev))
        b_ = Vector((legs[(i + 1) % 4][0] * f_, legs[(i + 1) % 4][1] * f_, lev + 2.2))
        v = b_ - a_
        cyl(f"br{lev:.1f}_{i}", 0.025, v.length, a_ + v / 2, steel_m, v.to_track_quat("Z", "Y").to_euler(), 6)
box("Platform", (2.2, 2.2, 0.12), (0, 0, 20.4), steel_m)
cyl("Pole", 0.07, 6, (0, 0, 22.5), steel_m)

# sectors: LTE panel (stays) + 5G AAU (switched off); LED strip on each
led_lte_m, _ = principled("LEDlte", (0, 0, 0), 1, emit=(0.15, 0.85, 1.0), estr=12)
led_nr_m, led_nr_p = principled("LEDnr", (0, 0, 0), 1, emit=(0.95, 0.25, 1.0), estr=14)
f0, f1 = FR["F"]
SW = f0 + int(8.0 * FPS)  # 5G layer switched off when the voice says it
led_nr_p.inputs["Emission Strength"].default_value = 14
led_nr_p.inputs["Emission Strength"].keyframe_insert("default_value", frame=SW)
led_nr_p.inputs["Emission Strength"].default_value = 0.0
led_nr_p.inputs["Emission Strength"].keyframe_insert("default_value", frame=SW + 10)
for k_ in range(3):
    ang = math.radians(90 + 120 * k_)
    dx, dy = math.cos(ang), math.sin(ang)
    rotz = ang - math.pi / 2
    box(f"LTE{k_}", (0.32, 0.12, 1.5), (1.05 * dx + 0.35 * dy, 1.05 * dy - 0.35 * dx, 21.6), lte_m, (0, 0, rotz))
    box(f"AAU{k_}", (0.45, 0.16, 0.85), (1.05 * dx - 0.35 * dy, 1.05 * dy + 0.35 * dx, 21.8), aau_m, (0, 0, rotz))
    box(f"LEDl{k_}", (0.3, 0.02, 0.05), (1.12 * dx + 0.35 * dy, 1.12 * dy - 0.35 * dx, 22.25), led_lte_m, (0, 0, rotz))
    box(f"LEDn{k_}", (0.42, 0.02, 0.05), (1.14 * dx - 0.35 * dy, 1.14 * dy + 0.35 * dx, 22.15), led_nr_m, (0, 0, rotz))
    # "5G" label as text
    cu_ = bpy.data.curves.new(f"lbl{k_}", "FONT")
    cu_.body = "5G"
    cu_.size = 0.28
    cu_.align_x = "CENTER"
    tob = bpy.data.objects.new(f"lbl{k_}", cu_)
    SC.objects.link(tob)
    tob.location = (1.14 * dx - 0.35 * dy, 1.14 * dy + 0.35 * dx, 21.7)
    tob.rotation_euler = (math.pi / 2, 0, rotz)
    cu_.materials.append(led_nr_m)

# radio waves: expanding rings, LTE (cyan) always, NR (magenta) until switch-off
wave_lte_m, wl_p = principled("WaveLTE", (0, 0, 0), 1, emit=(0.15, 0.85, 1.0), estr=3, alpha=0.35)
wave_nr_m, wn_p = principled("WaveNR", (0, 0, 0), 1, emit=(0.95, 0.25, 1.0), estr=3.5, alpha=0.35)
PERIOD = 36
for kind, mat_, z_, stop in (("l", wave_lte_m, 21.6, f1), ("n", wave_nr_m, 21.85, SW)):
    for w_ in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.014, location=(0, 0, z_))
        ob = bpy.context.active_object
        [c_.objects.unlink(ob) for c_ in list(ob.users_collection)]
        SC.objects.link(ob)
        ob.data.materials.append(mat_)
        fvals = []
        start = f0 + w_ * PERIOD // 3
        fr = start
        while fr < stop:
            fvals += [(fr, (1.4, 1.4, 1.0)), (fr + PERIOD - 1, (11, 11, 1.0))]
            fr += PERIOD
        keys(ob, "scale", fvals, "LINEAR")
        show_between(ob, start, min(stop, fr))

# ground equipment
box("Cabinet", (1.2, 0.8, 1.8), (2.0, -1.6, 1.15), cab_m)
box("Battery", (1.0, 0.8, 1.2), (0.5, -2.2, 0.85), cab_m)
box("Generator", (1.6, 0.9, 1.1), (-2.2, -1.8, 0.8), gen_m)
door_m, _ = principled("Door", (0.6, 0.62, 0.63), 0.5, 0.3)
box("CabDoor", (1.1, 0.02, 1.6), (2.0, -2.01, 1.15), door_m)
vent_m, _ = principled("Vent", (0.05, 0.05, 0.06), 0.7)
for i in range(5):
    box(f"vent{i}", (0.6, 0.012, 0.035), (2.0, -2.03, 1.55 + i * 0.07), vent_m)
sign_m, _ = principled("Sign", (0.95, 0.75, 0.05), 0.5)
box("Sign", (0.28, 0.012, 0.2), (1.65, -2.03, 1.2), sign_m)
for i in range(4):
    box(f"bvent{i}", (0.6, 0.012, 0.03), (0.5, -2.62, 0.7 + i * 0.08), vent_m)
fence_m, _ = principled("Fence", (0.3, 0.32, 0.33), 0.5, 0.8)
for i in range(13):
    x_ = -3.6 + i * 0.6
    cyl(f"fp{i}", 0.03, 1.8, (x_, 3.6, 0.9), fence_m, verts=6)
    cyl(f"fq{i}", 0.03, 1.8, (-3.6, -3.6 + i * 0.6, 0.9), fence_m, verts=6)
cyl("rail1", 0.02, 7.2, (0, 3.6, 1.7), fence_m, (0, math.pi / 2, 0), 6)
cyl("rail2", 0.02, 7.2, (-3.6, 0, 1.7), fence_m, (math.pi / 2, 0, 0), 6)
# flood gauge with flood mark (red line at 0.8 m above pad)
gauge_m = bpy.data.materials.new("Gauge")
gauge_m.use_nodes = True
gn = gauge_m.node_tree
gP = next(n for n in gn.nodes if n.type == "BSDF_PRINCIPLED")
gco = gn.nodes.new("ShaderNodeTexCoord")
gsep = gn.nodes.new("ShaderNodeSeparateXYZ")
gmul = gn.nodes.new("ShaderNodeMath")
gmul.operation = "MULTIPLY"
gmul.inputs[1].default_value = 10
gfr = gn.nodes.new("ShaderNodeMath")
gfr.operation = "FRACT"
glt = gn.nodes.new("ShaderNodeMath")
glt.operation = "LESS_THAN"
glt.inputs[1].default_value = 0.5
gmix = gn.nodes.new("ShaderNodeMix")
gmix.data_type = "RGBA"
gmix.inputs["A"].default_value = (0.95, 0.95, 0.92, 1)
gmix.inputs["B"].default_value = (0.05, 0.05, 0.05, 1)
gn.links.new(gco.outputs["Object"], gsep.inputs[0])
gn.links.new(gsep.outputs["Z"], gmul.inputs[0])
gn.links.new(gmul.outputs[0], gfr.inputs[0])
gn.links.new(gfr.outputs[0], glt.inputs[0])
gn.links.new(glt.outputs[0], gmix.inputs["Factor"])
gn.links.new(gmix.outputs["Result"], gP.inputs["Base Color"])
GX, GY = 3.1, -2.6
gauge = box("Gauge", (0.14, 0.03, 1.6), (GX, GY, 1.05), gauge_m)
mark_m, _ = principled("FloodMark", (0.9, 0.05, 0.05), 0.4, emit=(1, 0.05, 0.03), estr=3)
box("FloodMark", (0.3, 0.035, 0.04), (GX, GY - 0.005, 0.25 + 0.8), mark_m)

# AI eye: Pi 5 + Hailo-8L enclosure on a short pole, lens looking at the gauge
EX, EY, EZ = 1.0, -3.6, 2.4
cyl("EyePole", 0.04, 2.3, (EX, EY, 1.35), steel_m)
eye_m, _ = principled("EyeBox", (0.08, 0.09, 0.1), 0.35, 0.2)
eye = box("EyeBox", (0.22, 0.16, 0.12), (EX, EY, EZ), eye_m)
lens_m, _ = principled("Lens", (0.01, 0.01, 0.01), 0.05, 0.0)
look_dir = (Vector((GX, GY, 0.9)) - Vector((EX, EY, EZ))).normalized()
lens = cyl("Lens", 0.045, 0.08, Vector((EX, EY, EZ)) + look_dir * 0.12, lens_m, look_dir.to_track_quat("Z", "Y").to_euler())
led_m, _ = principled("EyeLED", (0, 0, 0), 1, emit=(0.2, 1.0, 0.5), estr=20)
box("EyeLED", (0.03, 0.01, 0.015), (EX + 0.08, EY - 0.081, EZ + 0.03), led_m)
# vision cone
cone_m, cone_p = principled("VisionCone", (0, 0, 0), 1, emit=(0.2, 0.9, 1.0), estr=2.0, alpha=0.12)
dist = (Vector((GX, GY, 0.9)) - Vector((EX, EY, EZ))).length
bpy.ops.mesh.primitive_cone_add(radius1=0.0, radius2=0.75, depth=dist, vertices=32,
                                location=Vector((EX, EY, EZ)) + look_dir * dist / 2,
                                rotation=look_dir.to_track_quat("Z", "Y").to_euler())
cone = bpy.context.active_object
[c_.objects.unlink(cone) for c_ in list(cone.users_collection)]
SC.objects.link(cone)
cone.data.materials.append(cone_m)
g0, g1 = FR["G"]
cone_p.inputs["Alpha"].default_value = 0.0
cone_p.inputs["Alpha"].keyframe_insert("default_value", frame=g0 + 30)
cone_p.inputs["Alpha"].default_value = 0.14
cone_p.inputs["Alpha"].keyframe_insert("default_value", frame=g0 + 48)
# detection box around the gauge's waterline
det_m, det_p = principled("Detect", (0, 0, 0), 1, emit=(0.2, 1.0, 0.5), estr=8)
det = []
for (sx, sz, ox, oz) in ((0.5, 0.02, 0, 0.18), (0.5, 0.02, 0, -0.18), (0.02, 0.38, 0.25, 0), (0.02, 0.38, -0.25, 0)):
    det.append(box("det", (sx, 0.02, sz), (GX + ox, GY - 0.06, 0.6 + oz), det_m))
# water
water_m, wp = principled("Water", (0.2, 0.15, 0.08), 0.02, 0.0, alpha=0.9)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.3))
water = bpy.context.active_object
[c_.objects.unlink(water) for c_ in list(water.users_collection)]
SC.objects.link(water)
water.data.materials.append(water_m)
wn = water_m.node_tree
wnoise = wn.nodes.new("ShaderNodeTexNoise")
wnoise.inputs["Scale"].default_value = 3.0
wbump = wn.nodes.new("ShaderNodeBump")
wbump.inputs["Strength"].default_value = 0.35
wn.links.new(wnoise.outputs["Fac"], wbump.inputs["Height"])
wn.links.new(wbump.outputs["Normal"], next(n for n in wn.nodes if n.type == "BSDF_PRINCIPLED").inputs["Normal"])
WL = [(f0, -0.3), (g0, 0.05), (g0 + int(9 * FPS), 0.62), (g1, 0.7)]
keys(water, "location", [(fr_, (0, 0, z_)) for fr_, z_ in WL])
for ob in det:  # detection box rides the waterline
    z0 = ob.location.z - 0.6
    keys(ob, "location", [(fr_, (ob.location.x, ob.location.y, z0 + max(z_, 0.3) + 0.0)) for fr_, z_ in WL[1:]])
    show_between(ob, g0 + 50, 10 ** 9)
# status packet: small glowing cube up the mast and away to the sky, three times
pk_m, _ = principled("Packet", (0, 0, 0), 1, emit=(0.3, 1.0, 0.6), estr=25)
for n_, t0 in enumerate((int(7.5 * FPS), int(11.0 * FPS), int(14.0 * FPS))):
    pk = box(f"packet{n_}", (0.12, 0.12, 0.12), (EX, EY, EZ), pk_m)
    s0 = g0 + t0
    path = [(s0, (EX, EY, EZ + 0.1)), (s0 + 10, (0.3, -0.3, 6)), (s0 + 26, (0.2, 0.0, 21.6)),
            (s0 + 46, (-30, 120, 60))]
    keys(pk, "location", path, "LINEAR")
    show_between(pk, s0, s0 + 45)

# lights
sun_d = bpy.data.lights.new("Dusk", "SUN")
sun_d.energy = 1.6
sun_d.color = (0.6, 0.7, 1.0)
sun = bpy.data.objects.new("Dusk", sun_d)
SC.objects.link(sun)
sun.rotation_euler = (math.radians(62), 0, math.radians(-35))
lamp_d = bpy.data.lights.new("SiteLamp", "AREA")
lamp_d.energy = 900
lamp_d.size = 2
lamp_d.color = (1.0, 0.8, 0.6)
lamp = bpy.data.objects.new("SiteLamp", lamp_d)
SC.objects.link(lamp)
lamp.location = (4, -6, 6)
lamp.rotation_euler = (math.radians(50), 0, math.radians(35))
rim_d = bpy.data.lights.new("Rim", "AREA")
rim_d.energy = 2500
rim_d.size = 6
rim_d.color = (0.5, 0.6, 1.0)
rim = bpy.data.objects.new("Rim", rim_d)
SC.objects.link(rim)
rim.location = (-6, 10, 26)
rim.rotation_euler = (math.radians(-35), 0, math.radians(200))

for k, spec in {
    "F": dict(lens=26, pos=[(0, (10, -14, 1.8)), (0.45, (6.5, -8.5, 13)), (1, (5.2, -4.6, 22.6))],
              tgt=[(0, (0, 0, 14)), (0.45, (0, 0, 19)), (1, (0, 0, 21.7))]),
    "G": dict(lens=30, pos=[(0, (6.5, -10.5, 3.4)), (0.35, (-0.6, -6.2, 3.0)), (0.62, (-0.3, -5.4, 2.8)), (1, (5, -10, 8))],
              tgt=[(0, (1.6, -2.4, 1.0)), (0.35, (2.4, -2.9, 1.1)), (0.62, (2.6, -2.7, 1.0)), (1, (0.2, -0.5, 17))]),
}.items():
    bpy.context.window.scene = site if hasattr(bpy.context, "window") and bpy.context.window else site
    cam, tgt = look_cam(f"Cam{k}", site, spec["lens"])
    a, b = FR[k]
    keys(cam, "location", [(a + u * (b - a), p) for u, p in spec["pos"]])
    keys(tgt, "location", [(a + u * (b - a), p) for u, p in spec["tgt"]])
    cams[k] = cam

# ============================================================================= render
todo = SHOTS or ORDER
import time


ANIM = []  # (id, owner_path, attr, index, fcurve) for non-object animation, evaluated by hand
for idb in list(bpy.data.materials) + list(bpy.data.worlds) + list(bpy.data.curves) + list(bpy.data.lights) + list(bpy.data.objects):
    holder = idb.node_tree if getattr(idb, "node_tree", None) is not None and idb.node_tree.animation_data else idb
    ad = holder.animation_data
    if not ad or not ad.action:
        continue
    ad.action.use_fake_user = True
    for fc in _fcurves(ad):
        owner_path, attr = fc.data_path.rsplit(".", 1) if "." in fc.data_path else ("", fc.data_path)
        ANIM.append((holder, owner_path, attr, fc.array_index, fc))
    ad.action = None  # detach: EEVEE ignores these keys at render time, plain RNA sets work


def refresh_node_anims(fr):
    vals = {}
    for holder, owner_path, attr, idx, fc in ANIM:
        vals.setdefault((holder.as_pointer(), owner_path, attr), [holder, owner_path, attr, {}])[3][idx] = fc.evaluate(fr)
    for holder, owner_path, attr, comp in vals.values():
        owner = holder.path_resolve(owner_path) if owner_path else holder
        if attr == "hide_render":
            continue
        cur = getattr(owner, attr)
        if hasattr(cur, "__len__"):
            cur = list(cur)
            for i_, v_ in comp.items():
                cur[i_] = v_
            setattr(owner, attr, cur)
        else:
            setattr(owner, attr, comp[0])
    for ob, a_, b_ in VIS:
        ob.hide_render = not (a_ <= fr <= b_)
    bpy.context.view_layer.update()
    return len(ANIM)


if "--campath" in argv:
    for k in todo:
        sc_ = ter if k in TERRAIN else site
        a, b = FR[k]
        for fr in (a, (a + b) // 2, b):
            sc_.frame_set(fr)
            print("CAM", k, fr, [round(x, 2) for x in cams[k].location], [round(x, 2) for x in cams[k].matrix_world.translation])
    raise SystemExit
for k in todo:
    scene = ter if k in TERRAIN else site
    scene.camera = cams[k]
    a, b = FR[k]
    (OUT / k).mkdir(parents=True, exist_ok=True)
    frames = [int(a + u * (b - a)) for u in (0.1, 0.5, 0.9)] if STILL else range(a, b + 1)
    t0 = time.time()
    for fr in frames:
        out = OUT / k / (f"still_{fr:05d}.jpg" if STILL else f"f_{fr:05d}.jpg")
        if out.exists() and not STILL:
            continue
        scene.frame_set(fr)
        set_row(fr)
        refresh_node_anims(fr)
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True, scene=scene.name)
    print("RENDERED", k, a, b, f"{time.time() - t0:.1f}s")
