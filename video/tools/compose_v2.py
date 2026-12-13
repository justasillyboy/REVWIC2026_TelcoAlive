"""Compose the TelcoAlive round-1 video, v2: base frames + subtitles/HUD + audio -> MP4.

Run with the sim venv (PIL, numpy):  sim/.venv/bin/python video/tools/compose_v2.py [--only k1,r2] [--skip-audio]
Inputs:
  build/vtv/<id>/NNNNN.jpg        VTV frames cut earlier (c1, p1, c4); assets/vtv_audio/{c1,c4}.wav
  build/frames_v2/<shot>/f_*.jpg  blender_scene_v2.py
  build/web/<id>/f_*.jpg          capture_motion.py (HTML motion graphics and the dashboard)
  assets/vo/*.mp3                 make_vo.py (vi-VN-NamMinhNeural, +10%)
  assets/music/Five_Armies.mp3    Kevin MacLeod, incompetech.com, CC BY 4.0
Numbers on the 3D HUD come from assets/scene_data.npz (seed 26, case C1).
"""
import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from narration import VO  # noqa: E402
from timeline import FPS, H, SEGMENTS, TOTAL, VO_DUR, W  # noqa: E402

ROOT = HERE.parent
BUILD = ROOT / "build"
VER = "v3"  # 13/12: + k5 (backup plan), r1 folded into r2; v2 frames/mp4 stay as they were
FINAL = BUILD / f"final_{VER}"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
args = sys.argv[1:]
ONLY = args[args.index("--only") + 1].split(",") if "--only" in args else None
FONT = "/System/Library/Fonts/Avenir Next.ttc"
FACE = {"bold": 0, "demi": 2, "med": 5, "reg": 7}
_fc = {}
CYAN, AMBER, RED, WHITE, GREY, VIOLET = (56, 213, 255), (255, 194, 74), (255, 93, 93), (255, 255, 255), (170, 180, 196), (139, 115, 255)
OPC = {"Viettel": (242, 86, 109), "VNPT": (61, 149, 242), "MobiFone": (33, 185, 129)}
VO_TEXT = dict(VO)
VO_DELAY = 0.2
D = np.load(ROOT / "assets/scene_data.npz")
BP = D["baseline_pop"]

FR3D, _f = {}, 1  # same frame layout as blender_scene_v2.py
for _k in ["A", "B", "C", "D", "E", "H"]:
    _s = next(s for s in SEGMENTS if s.get("shot") == _k)
    FR3D[_k] = _f
    _f += _s["frames"]
SHOT_HOURS = {"A": (4, 40), "E": (2, 30)}


def font(size, face="demi"):
    if (size, face) not in _fc:
        _fc[(size, face)] = ImageFont.truetype(FONT, size, index=FACE[face])
    return _fc[(size, face)]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade(t, t0, d=0.4):
    return ease((t - t0) / d)


def vn(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def panel(d, box, a=0.62, r=12, fill=(7, 13, 24)):
    d.rounded_rectangle(box, r, fill=fill + (int(255 * a),))


def text(d, xy, s, size=34, face="demi", fill=WHITE, a=1.0, anchor="la", shadow=True):
    if a <= 0:
        return
    f = font(size, face)
    if shadow:
        d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0, int(150 * a)), anchor=anchor)
    d.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor=anchor)


def wrap(s, size, face, maxw):
    f, words, lines, cur = font(size, face), s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    return lines + ([cur] if cur else [])


def subtitle(d, s, a, bottom):
    lines = wrap(s, 38, "demi", 1500)
    f, lh = font(38, "demi"), 52
    y0 = H - bottom - lh * len(lines)
    wmax = max(f.getlength(x) for x in lines)
    panel(d, (W / 2 - wmax / 2 - 24, y0 - 12, W / 2 + wmax / 2 + 24, y0 + lh * len(lines) + 6), 0.74 * a, 12)
    for i, x in enumerate(lines):
        text(d, (W / 2, y0 + i * lh), x, 38, "demi", WHITE, a, "ma")


def tag(d, s, t, sub=None, x=48, y=40, color=CYAN, right=False, alpha=0.62):
    a = fade(t, 0.15)
    wbox = max(font(32, "bold").getlength(s), font(23, "med").getlength(sub) if sub else 0) + 44
    if right:
        x = W - 48 - wbox
    hbox = 60 + (34 if sub else 0)
    panel(d, (x, y, x + wbox, y + hbox), alpha * a, 10)
    d.rectangle((x, y, x + 6, y + hbox), fill=color + (int(255 * a),))
    text(d, (x + 22, y + 12), s, 32, "bold", WHITE, a)
    if sub:
        text(d, (x + 22, y + 58), sub, 23, "med", GREY, a)


def sim_badge(d, t, s="MÔ PHỎNG · TRẠM TỔNG HỢP", fill_a=150):
    a = fade(t, 0.3)
    f = font(19, "bold")
    w_ = f.getlength(s) + 30
    d.rounded_rectangle((W - 48 - w_, 44, W - 48, 82), 7, outline=AMBER + (int(200 * a),), width=2, fill=(7, 13, 24, int(fill_a * a)))
    text(d, (W - 48 - w_ / 2, 52), s, 19, "bold", AMBER, a, "ma", shadow=False)


def legend(d, items, x, y, a, size=24):
    wmax = max(font(size, "med").getlength(s) for _, s, *_ in items) + 74
    panel(d, (x, y, x + wmax, y + 18 + len(items) * (size + 15)), 0.62 * a, 10)
    yy = y + 12
    for col, s, *shape in items:
        c = col + (int(255 * a),)
        if shape and shape[0] == "hex":
            cx, cy, r = x + 31, yy + size / 2 + 2, 10
            d.polygon([(cx + r * math.cos(k * math.pi / 3), cy + r * math.sin(k * math.pi / 3)) for k in range(6)], fill=c)
        elif shape and shape[0] == "line":
            d.line((x + 18, yy + size / 2 + 2, x + 46, yy + size / 2 + 2), fill=c, width=4)
        else:
            d.rounded_rectangle((x + 21, yy + 5, x + 41, yy + size - 1), 4, fill=c)
        text(d, (x + 58, yy), s, size, "med", WHITE, a)
        yy += size + 15


# ----------------------------------------------------------------------------- subtitles
def vo_subs(key, t_off):
    s = VO_TEXT[key]
    parts, cur = [], ""
    for tok in s.replace(": ", ":| ").replace(". ", ".| ").replace("? ", "?| ").split("|"):
        tok = tok.strip()
        if not tok:
            continue
        if len(cur) + len(tok) < 92:
            cur = (cur + " " + tok).strip()
        else:
            if cur:
                parts.append(cur)
            cur = tok
    if cur:
        parts.append(cur)
    final = []
    for p in parts:
        while len(p) > 105 and ", " in p[40:]:
            i = p.index(", ", 40) + 1
            final.append(p[:i].strip())
            p = p[i:].strip()
        final.append(p)
    merged = []
    for p in final:
        if merged and len(merged[-1]) < 25:
            merged[-1] += " " + p
        else:
            merged.append(p)
    dur, tot, out, t = VO_DUR[key] - 0.1, sum(len(p) for p in merged), [], t_off
    for p in merged:
        dt = dur * len(p) / tot
        out.append((t, t + dt, p))
        t += dt
    return out


def seg_subs(seg):
    if "subs" in seg:
        return seg["subs"]
    if seg["id"] == "e1":
        return vo_subs("e1", VO_DELAY) + vo_subs("e2", VO_DELAY + VO_DUR["e1"] + 0.6)
    return vo_subs(seg["vo"], VO_DELAY) if "vo" in seg else []


# ----------------------------------------------------------------------------- base frames
def base_frame(seg, i):
    k = seg["kind"]
    if k in ("vtv", "vtvvo"):
        d_ = BUILD / "vtv" / seg["id"]
        n = len(list(d_.glob("*.jpg")))
        j = min(int(round(seg.get("cache_from", 0) * FPS)) + i + 1, n)
        return Image.open(d_ / f"{j:05d}.jpg").convert("RGB").resize((W, H))
    if k == "3d":
        d_ = BUILD / "frames_v2" / seg["shot"]
        p = d_ / f"f_{FR3D[seg['shot']] + i:05d}.jpg"
        if not p.exists():  # tolerate a frame or two of drift
            p = sorted(d_.glob("f_*.jpg"))[-1]
        return Image.open(p).convert("RGB")
    if k == "tower":
        t, (t2, t3) = i / FPS, tower_beats()
        web = Image.open(BUILD / "web" / "k2b" / f"f_{min(i + 1, len(list((BUILD / 'web' / 'k2b').glob('f_*.jpg')))):05d}.jpg").convert("RGB")
        if t >= t3 + 0.3:
            return web
        fl = sorted((BUILD / "frames" / "F").glob("f_*.jpg"))
        j = int(round((t + TOWER_SWITCH - (t2 + 1.6)) * FPS))
        tower = Image.open(fl[min(max(j, 0), len(fl) - 1)]).convert("RGB")
        a = ease((t - t3) / 0.3) if t >= t3 else 0.0
        return Image.blend(tower, web, a) if a > 0 else tower
    d_ = BUILD / "web" / seg["id"]
    p = d_ / f"f_{i + 1:05d}.jpg"
    if not p.exists():
        p = sorted(d_.glob("f_*.jpg"))[-1]
    img = Image.open(p).convert("RGB")
    if k == "dash":
        return dash_camera(img, seg["id"], i / max(seg["frames"] - 1, 1))
    return img


TOWER_SWITCH = 8.0  # old shot F (blender_scene.py): the 5G rings stop 8.0 s into the shot


def tower_beats():
    """Start times of the 2nd and 3rd subtitle chunks of k2b: "Qua giao diện mở O-RAN…" and "Ở trạm trung chuyển…"."""
    ch = vo_subs("k2b", VO_DELAY)
    return ch[1][0], ch[2][0]


# dashboard camera: keyframes (segment fraction, (centre x, centre y) as fraction of the page, zoom)
DASH_CAM = {
    "k3": [(0.0, (0.5, 0.5), 1.0), (0.14, (0.69, 0.40), 1.55), (1.0, (0.69, 0.40), 1.6)],
    "k4": [(0.0, (0.5, 0.5), 1.0), (0.10, (0.69, 0.42), 1.5), (0.55, (0.69, 0.42), 1.55), (0.61, (0.5, 0.5), 1.0),
           (0.72, (0.69, 0.5), 1.5), (1.0, (0.69, 0.5), 1.56)],
    # k5: whole console, then the map with the 10 sites ("đặt ở đâu"), then the comparison table (the numbers)
    "k5": [(0.0, (0.5, 0.5), 1.0), (0.09, (0.24, 0.46), 1.3), (0.36, (0.24, 0.46), 1.34), (0.45, (0.73, 0.50), 1.6),
           (1.0, (0.73, 0.50), 1.64)],  # table framed below the KPI row (those KPIs are one outage replay, not K5)
}


def dash_camera(img, sid, u):
    keys = DASH_CAM[sid]
    j = max(n for n, kf in enumerate(keys) if kf[0] <= u)
    (a, c0, z0), (b, c1, z1) = keys[j], keys[min(j + 1, len(keys) - 1)]
    v = ease((u - a) / (b - a)) if b > a else 1.0
    cx, cy = c0[0] + (c1[0] - c0[0]) * v, c0[1] + (c1[1] - c0[1]) * v
    z = z0 + (z1 - z0) * v
    Wi, Hi = img.size
    w_, h_ = Wi / z, Hi / z
    x0 = min(max(cx * Wi - w_ / 2, 0), Wi - w_)
    y0 = min(max(cy * Hi - h_ / 2, 0), Hi - h_)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w_, y0 + h_))


def make_vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = np.zeros((H, W, 4), np.uint8)
    v[..., 3] = (np.clip((r - 0.7) / 0.7, 0, 1) ** 1.5 * 170).astype(np.uint8)
    return Image.fromarray(v, "RGBA")


VIGN = make_vignette()
RAIN = np.random.default_rng(3).uniform(0, 1, (650, 3))


def rain(img, t, strength=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, sp in RAIN:
        y = ((y0 + t * (1.4 + sp)) % 1.0) * (H + 200) - 100
        x = (x0 * (W + 400) - 200 + (y / H) * 160) % (W + 200) - 100
        d.line((x, y, x + 10, y + 30 + sp * 50), fill=(190, 210, 235, int((40 + 50 * sp) * strength)), width=2)
    img.alpha_composite(lay)


# ----------------------------------------------------------------------------- HUD
def clock(d, t, hour, pct, pct_b2=None):
    a = fade(t, 0.3)
    panel(d, (W - 400, 100, W - 48, 250 if pct_b2 is not None else 210), 0.62 * a, 12)
    text(d, (W - 376, 112), f"Giờ {int(hour):02d}:{int((hour % 1) * 60):02d} sau mất điện", 23, "med", GREY, a)
    text(d, (W - 376, 140), f"{vn(100 * pct, 1)}%", 48, "bold", AMBER, a)
    text(d, (W - 220, 160), "dân còn sóng", 23, "med", WHITE, a)
    if pct_b2 is not None:  # cumulative people-hours vs manual rotation up to this hour (the fair comparison)
        text(d, (W - 376, 210), f"Dân-giờ cộng dồn so với làm tay: {'+' if pct_b2 >= 0 else '−'}{vn(abs(100 * pct_b2), 1)}%", 21, "med", GREY, a)


def hud(seg, d, img, t, dur):
    sid, kind = seg["id"], seg["kind"]
    if kind in ("vtv", "vtvvo"):
        tag(d, "Nguồn: " + seg["source"], t, "Kênh YouTube VTV24 · trích đoạn có ghi nguồn", color=RED, right=True)
        return
    if kind == "tower":
        t2, t3 = tower_beats()
        if t < t3:
            a = fade(t, 0.15) * (1 - fade(t, t3 - 0.2, 0.3))
            tag(d, "Chức năng 2 · Điều khiển theo lớp qua O-RAN", t, "Trong mỗi trạm được bật")
            off = fade(t, t2 + 1.6, 0.8)
            x0, y0 = W - 620, 120
            panel(d, (x0, y0, W - 48, y0 + 250), 0.66 * a, 12)
            text(d, (x0 + 24, y0 + 16), "Công suất một trạm 3 sector (mô hình)", 24, "demi", GREY, a)
            wfull, wcov = 4800, 1050
            w_ = wfull + (wcov - wfull) * off
            bw = 500 * w_ / wfull
            d.rounded_rectangle((x0 + 24, y0 + 62, x0 + 24 + bw, y0 + 100), 6, fill=(255, 120, 200, int(255 * a)) if off < 0.5 else CYAN + (int(255 * a),))
            text(d, (x0 + 24, y0 + 110), f"{vn(w_)} W", 44, "bold", WHITE, a)
            lbl = "5G + 4G băng cao + 4G băng thấp" if off < 0.5 else "Chỉ giữ 4G băng thấp cho cuộc gọi"
            text(d, (x0 + 24, y0 + 170), lbl, 24, "med", WHITE, a)
            if off > 0:
                text(d, (x0 + 24, y0 + 204), "Lệnh O-RAN: tắt 5G và 4G băng cao", 23, "demi", AMBER, a * off)
            sim_badge(d, t, "MÔ HÌNH CÔNG SUẤT · GIẢ ĐỊNH CÓ NGUỒN")
        return
    if kind == "dash":
        title, prob = {"k3": ("Chức năng 3 · Lớp dữ liệu trạm", "Vấn đề: nhiều trạm cũ không báo được ắc quy"),
                       "k4": ("Chức năng 4 · Bảng điều hành", "Vấn đề: quyết định cuối cùng phải do con người"),
                       "k5": ("Chức năng 5 · Dự phòng trước mùa bão", "Vấn đề: nơi đứt hết viba, lịch nào cũng không cứu được")}[sid]
        tag(d, title, t, prob, alpha=0.95)
        if sid == "k5":
            sim_badge(d, t, "MÔ PHỎNG · ĐẦU CUỐI VỆ TINH GIẢ ĐỊNH CÓ NGUỒN RIÊNG 72 GIỜ", fill_a=240)
        return
    if kind != "3d":
        return
    shot = seg["shot"]
    if shot in "ACDE":
        sim_badge(d, t)
    if shot == "A":
        u = t / dur
        h0, h1 = SHOT_HOURS["A"]
        hr = h0 + (h1 - h0) * u
        st = min(int(hr / 0.25), len(D["t_h"]) - 1)
        tag(d, "Luân phiên bằng tay hôm nay", t, "Mỗi mạng phát 6 giờ, các mạng khác roaming sang")
        clock(d, t, hr, D["b2_pop"][st] / BP)
        legend(d, [(AMBER, "Dân còn sóng"), (RED, "Dân mất sóng")], 48, 160, fade(t, 0.6))
    elif shot == "B":
        tag(d, "Bản sao số Bảo Yên, Lào Cai", t, "Địa hình Copernicus DEM 30 m · dân số WorldPop 2020")
        legend(d, [(AMBER, "Dân (ô 100 m)"), (OPC["Viettel"], "Viettel · 60 trạm", "hex"), (OPC["VNPT"], "VNPT · 40 trạm", "hex"),
                   (OPC["MobiFone"], "MobiFone · 30 trạm", "hex"), (GREY, "Viba nối trạm về điểm cáp quang", "line")], 48, 160, fade(t, 1.2))
    elif shot == "C":
        tag(d, "Bão cắt điện lưới", t, "Mỗi trạm chỉ còn ắc quy cho vài giờ", color=RED)
        rain(img, t, 0.9)
    elif shot == "D":
        tag(d, "Chức năng 1 · Bản đồ phụ thuộc", t, "Vấn đề: tắt nhầm một trạm, cả bản có thể mất sóng")
        legend(d, [((255, 120, 30), "Dân chỉ còn sóng từ một trạm"), (WHITE, "Chuỗi viba của một trạm gốc", "line")], 48, 160, fade(t, 0.8))
    elif shot == "E":
        u = t / dur
        h0, h1 = SHOT_HOURS["E"]
        hr = h0 + (h1 - h0) * u
        st = min(int(hr / 0.25), len(D["t_h"]) - 1)
        tag(d, "Chức năng 2 · Lập lịch lại mỗi 15 phút", t, "Vấn đề: ắc quy có hạn, không biết khi nào có điện")
        clock(d, t, hr, D["v3_pop"][st] / BP, D["v3_pop"][:st + 1].sum() / max(D["b2_pop"][:st + 1].sum(), 1) - 1)
        legend(d, [(CYAN, "Trạm phát · chỉ 4G băng thấp", "hex"), (VIOLET, "Chỉ chuyển tiếp viba", "hex"),
                   (WHITE, "Đã có điện lưới / máy phát", "hex"), ((70, 80, 100), "Tắt để giữ ắc quy", "hex")], 48, 160, fade(t, 0.6))
    elif shot == "H":
        e1_end = VO_DELAY + VO_DUR["e1"] + 0.3
        a = fade(t, 0.4) * (1 - fade(t, e1_end, 0.5))
        if a > 0:
            panel(d, (48, 40, 900, 330), 0.62 * a, 12)
            text(d, (76, 60), "Vòng tới", 34, "bold", CYAN, a)
            for j, s in enumerate(["Dữ liệu ẩn danh của nhà mạng", "Mạng 5G phần mềm chuẩn O-RAN, không phát sóng",
                                   "Trạm mini có ắc quy thật: Raspberry Pi 5 + Hailo-8L"]):
                text(d, (76, 120 + j * 64), "›  " + s, 29, "med", WHITE, a * fade(t, 0.8 + j * 1.6))
        b = fade(t, e1_end + 0.2, 0.7)
        if b > 0:
            text(d, (W / 2, 330), "TelcoAlive", 120, "bold", WHITE, b, "ma")
            text(d, (W / 2, 480), "Giữ cho còn sóng, để mọi lời kêu cứu đều đến được", 44, "demi", AMBER, b, "ma")


# ----------------------------------------------------------------------------- frames
def render_segment(si):
    seg = SEGMENTS[si]
    subs = seg_subs(seg)
    n, g0 = seg["frames"], sum(x["frames"] for x in SEGMENTS[:si])
    k = seg["kind"]
    for i in range(n):
        t = i / FPS
        img = base_frame(seg, i).convert("RGBA")
        if k == "3d":
            img.alpha_composite(VIGN)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        hud(seg, d, img, t, seg["dur"])
        for s0, s1, s in subs:
            if s0 <= t < s1:
                subtitle(d, s, min(1.0, (t - s0) / 0.12, (s1 - t) / 0.12 + 0.3), 240 if k in ("vtv", "vtvvo") else 46)
        img.alpha_composite(lay)
        edge = min(i, n - 1 - i)
        if edge < 5 and k in ("vtv", "vtvvo", "3d", "tower") and seg["id"] != "title":
            img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, 0.3 + 0.7 * edge / 5)
        img.convert("RGB").save(FINAL / f"{g0 + i + 1:05d}.jpg", quality=93)
    return seg["id"], n


def compose():
    FINAL.mkdir(parents=True, exist_ok=True)
    todo = [i for i, s in enumerate(SEGMENTS) if ONLY is None or s["id"] in ONLY]
    with ProcessPoolExecutor(8) as ex:
        for sid, n in ex.map(render_segment, todo):
            print("segment", sid, n, flush=True)


# ----------------------------------------------------------------------------- audio
MUSIC = ROOT / "assets/music/Five_Armies.mp3"
MUSIC_AT = next(s["start"] for s in SEGMENTS if s["id"] == "c4")  # music enters under the Director's quote


def audio():
    inputs, filters, mix = [], [], []
    # music gain per segment from the track's own loudness there: under speech -28 dB, VTV -32 dB, no speech -21 dB
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(MUSIC), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    mus = np.frombuffer(raw, np.float32)
    vol = []
    for s in SEGMENTS:
        a0, a1 = s["start"] - MUSIC_AT, s["start"] + s["dur"] - MUSIC_AT
        if a1 <= 0:
            continue
        seg_ = mus[int(max(a0, 0) * 8000):int(a1 * 8000)]
        rms = 20 * np.log10(np.sqrt(np.mean(seg_ ** 2)) + 1e-9) if seg_.size else -60
        target = -32 if s["kind"] in ("vtv", "vtvvo") else (-28 if "vo" in s else -21)
        g = float(np.clip(10 ** ((target - rms) / 20), 0.04, 0.9))
        vol.append(f"{g:.3f}*clip((t-{a0 - 0.3:.2f})/0.6,0,1)*clip(({a1 + 0.3:.2f}-t)/0.6,0,1)")  # 0.6 s crossfades
    inputs += ["-i", str(MUSIC)]
    filters.append(f"[0:a]aformat=channel_layouts=stereo,volume='{'+'.join(vol)}':eval=frame,"
                   f"afade=t=in:d=2.0,adelay={int(MUSIC_AT * 1000)}|{int(MUSIC_AT * 1000)}[mus]")
    mix.append("[mus]")
    n = 1
    for s in SEGMENTS:
        if s["kind"] == "vtv":
            inputs += ["-i", str(ROOT / "assets/vtv_audio" / f"{s['id']}.wav")]
            dl = int(s["start"] * 1000)
            filters.append(f"[{n}:a]aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-2,atrim=0:{s['dur']},"
                           f"afade=t=in:d=0.2,afade=t=out:st={max(s['dur'] - 0.35, 0)}:d=0.35,adelay={dl}|{dl}[a{n}]")
            mix.append(f"[a{n}]")
            n += 1
        keys = [("e1", VO_DELAY), ("e2", VO_DELAY + VO_DUR["e1"] + 0.6)] if s["id"] == "e1" else ([(s["vo"], VO_DELAY)] if "vo" in s else [])
        for kk, off in keys:
            inputs += ["-i", str(ROOT / "assets/vo" / f"{kk}.mp3")]
            dl = int((s["start"] + off) * 1000)
            filters.append(f"[{n}:a]aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,adelay={dl}|{dl}[a{n}]")
            mix.append(f"[a{n}]")
            n += 1
    filters.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.95,"
                   f"atrim=0:{TOTAL},afade=t=out:st={TOTAL - 2.5}:d=2.5[out]")
    out = BUILD / f"mix_{VER}.m4a"
    subprocess.run([FFMPEG, "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)], check=True)
    return out


def encode(aud):
    out = ROOT / f"TelcoAlive_REVWIC2026_vong1_{VER}.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-framerate", str(FPS), "-i", str(FINAL / "%05d.jpg"), "-i", str(aud),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-movflags", "+faststart", "-c:a", "copy", "-shortest", str(out)], check=True)
    return out


if __name__ == "__main__":
    if "--audio-only" not in args:
        compose()
    if "--skip-audio" not in args and ONLY is None:
        print("video:", encode(audio()))
