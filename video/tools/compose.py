"""Compose the final TelcoAlive round-1 video: base frames + subtitles/HUD + audio -> MP4.

Run with the sim venv (PIL, numpy, matplotlib):  sim/.venv/bin/python video/tools/compose.py [--only s4,r1] [--skip-audio]
Inputs: build/frames/<shot>/f_*.jpg (blender_scene.py), assets/vo/*.mp3 (make_vo.py), VTV clips dir (VTV_DIR).
All on-screen numbers come from results/round1/README.md (50 seeds) or assets/scene_data.npz (seed 26).
"""
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from narration import VO  # noqa: E402
from timeline import FPS, H, SEGMENTS, TOTAL, VO_DUR, W  # noqa: E402

ROOT = HERE.parent
REPO = ROOT.parent
BUILD = ROOT / "build"
FINAL = BUILD / "final"
VTV_DIR = Path(os.environ.get("VTV_DIR", "/private/tmp/claude-501/s/161066796677/scratchpad/vtvclips"))
FFMPEG = "/opt/homebrew/bin/ffmpeg"
args = sys.argv[1:]
ONLY = args[args.index("--only") + 1].split(",") if "--only" in args else None

FONT = "/System/Library/Fonts/Avenir Next.ttc"
FACE = {"bold": 0, "demi": 2, "med": 5, "reg": 7, "heavy": 0}
_fc = {}


def font(size, face="demi"):
    k = (size, face)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT, size, index=FACE[face])
    return _fc[k]


CYAN = (40, 200, 255)
ORANGE = (255, 130, 30)
RED = (235, 60, 50)
AMBER = (255, 170, 30)
WHITE = (255, 255, 255)
GREY = (170, 178, 190)
OPC = {"Viettel": (255, 50, 60), "VNPT": (40, 130, 255), "MobiFone": (70, 255, 120)}

D = np.load(ROOT / "assets/scene_data.npz")
HAM = np.load(REPO / "data/cache/coverage_baoyen_fa776965ed61a49b.npz")["hamlet"]
VO_TEXT = {k: sub for k, _, sub in VO}
VO_DELAY = 0.2


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade(t, t0, dur=0.4):
    return ease((t - t0) / dur)


def vn(n, dec=0):
    """Vietnamese number format: 21.012 / 3,1"""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ----------------------------------------------------------------------------- drawing helpers
def panel(d, box, alpha=0.62, r=14, fill=(8, 12, 20), outline=None):
    d.rounded_rectangle(box, r, fill=fill + (int(255 * alpha),), outline=outline, width=2 if outline else 0)


def text(d, xy, s, size=34, face="demi", fill=WHITE, a=1.0, anchor="la", shadow=True):
    if a <= 0:
        return
    f = font(size, face)
    col = fill + (int(255 * a),)
    if shadow:
        d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0, int(160 * a)), anchor=anchor)
    d.text(xy, s, font=f, fill=col, anchor=anchor)


def wrap(s, size, face, maxw):
    f = font(size, face)
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def subtitle(d, s, a=1.0, bottom=70):
    if not s or a <= 0:
        return
    lines = wrap(s, 40, "demi", 1560)
    f = font(40, "demi")
    lh = 54
    y0 = H - bottom - lh * len(lines)
    wmax = max(f.getlength(l_) for l_ in lines)
    panel(d, (W / 2 - wmax / 2 - 26, y0 - 14, W / 2 + wmax / 2 + 26, y0 + lh * len(lines) + 8), 0.72 * a, 12)
    for i, l_ in enumerate(lines):
        text(d, (W / 2, y0 + i * lh), l_, 40, "demi", WHITE, a, "ma")


def tag(d, s, t, x=48, y=44, color=CYAN, size=30, sub=None, right=False):
    a = fade(t, 0.2)
    f = font(size, "bold")
    wbox = f.getlength(s) + 40
    if sub:
        wbox = max(wbox, font(24, "med").getlength(sub) + 40)
    if right:
        x = W - 48 - wbox
    hbox = 58 + (34 if sub else 0)
    panel(d, (x, y, x + wbox, y + hbox), 0.6 * a, 10)
    d.rectangle((x, y, x + 6, y + hbox), fill=color + (int(255 * a),))
    text(d, (x + 22, y + 12), s, size, "bold", WHITE, a)
    if sub:
        text(d, (x + 22, y + 56), sub, 24, "med", GREY, a)


def legend(d, items, x, y, a, title=None, size=26):
    rows = len(items) + (1 if title else 0)
    wmax = max(font(size, "med").getlength(s) for _, s in items) + 70
    if title:
        wmax = max(wmax, font(size, "bold").getlength(title) + 40)
    panel(d, (x, y, x + wmax, y + 20 + rows * (size + 16)), 0.6 * a, 10)
    yy = y + 14
    if title:
        text(d, (x + 20, yy), title, size, "bold", WHITE, a)
        yy += size + 16
    for col, s in items:
        d.rounded_rectangle((x + 20, yy + 5, x + 42, yy + size - 1), 4, fill=col + (int(255 * a),))
        text(d, (x + 56, yy), s, size, "med", WHITE, a)
        yy += size + 16


# ----------------------------------------------------------------------------- subtitles timing
def vo_subs(key, t_off):
    """Split one voice-over line into chunks, timed by character share."""
    s = VO_TEXT[key]
    parts, cur = [], ""
    for tok in s.replace(": ", ":| ").replace(". ", ".| ").replace("? ", "?| ").split("|"):
        tok = tok.strip()
        if not tok:
            continue
        if len(cur) + len(tok) < 95:
            cur = (cur + " " + tok).strip()
        else:
            if cur:
                parts.append(cur)
            cur = tok
    if cur:
        parts.append(cur)
    final = []
    for p in parts:  # split long chunks at commas
        while len(p) > 110 and ", " in p[40:]:
            i = p.index(", ", 40) + 1
            final.append(p[:i].strip())
            p = p[i:].strip()
        final.append(p)
    merged = []
    for p in final:  # never show a fragment like "Khối 1:" alone
        if merged and len(merged[-1]) < 25:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    final = merged
    dur = VO_DUR[key] - 0.15
    tot = sum(len(p) for p in final)
    out, t = [], t_off
    for p in final:
        dt = dur * len(p) / tot
        out.append((t, t + dt, p))
        t += dt
    return out


def seg_subs(seg):
    if "subs" in seg:
        return seg["subs"]
    if seg["id"] == "e1":
        a = vo_subs("e1", VO_DELAY)
        return a + vo_subs("e2", VO_DELAY + VO_DUR["e1"] + 0.6)
    if "vo" in seg:
        return vo_subs(seg["vo"], VO_DELAY)
    return []


# ----------------------------------------------------------------------------- base frames
def vtv_frames(seg, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for src, a, b in seg["video"]:
        tmp = out_dir / "tmp"
        tmp.mkdir(exist_ok=True)
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{a}", "-i", str(VTV_DIR / src), "-t", f"{b - a}",
                        "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-q:v", "2", str(tmp / "%05d.jpg")], check=True)
        for f_ in sorted(tmp.glob("*.jpg")):
            n += 1
            f_.rename(out_dir / f"{n:05d}.jpg")
        shutil.rmtree(tmp)
    return [out_dir / f"{i:05d}.jpg" for i in range(1, n + 1)]


SHOT_FIRST = {}
_f = 1
for _k in ["A", "B", "C", "D", "E", "H", "F", "G"]:
    _s = next(s for s in SEGMENTS if s.get("shot") == _k)
    SHOT_FIRST[_k] = _f
    _f += _s["frames"]


def base_frame(seg, i, cache):
    k = seg["kind"]
    if k in ("vtv", "vtvvo"):
        fl = cache.setdefault(seg["id"], vtv_frames(seg, BUILD / "vtv" / seg["id"]))
        return Image.open(fl[min(i, len(fl) - 1)]).convert("RGB")
    if k == "3d":
        p = BUILD / "frames" / seg["shot"] / f"f_{SHOT_FIRST[seg['shot']] + i:05d}.jpg"
        return Image.open(p).convert("RGB")
    return None  # 2D / cards draw their own


# ----------------------------------------------------------------------------- rain
RNG = np.random.default_rng(3)
RAIN = RNG.uniform(0, 1, (700, 3))


def rain(img, t, strength=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, sp in RAIN:
        y = ((y0 + t * (1.4 + sp)) % 1.0) * (H + 200) - 100
        x = (x0 * (W + 400) - 200 + (y / H) * 160) % (W + 200) - 100
        ln = 30 + sp * 50
        d.line((x, y, x + 10, y + ln), fill=(190, 210, 235, int((50 + 60 * sp) * strength)), width=2)
    img.alpha_composite(lay)


# ----------------------------------------------------------------------------- HUD per segment
SCEN = dict(t_h=D["t_h"], b2=D["b2_pop"] / D["baseline_pop"], v1=D["v1_pop"] / D["baseline_pop"])
OPS = D["site_op"]


def hud(seg, d, img, t, dur):
    sid = seg["id"]
    if sid in ("c1", "c4"):
        tag(d, "Nguồn: " + seg["source"], t, color=RED, size=26, sub="Kênh YouTube VTV24 · trích đoạn có ghi nguồn", right=True)
    elif sid == "p1":
        tag(d, "Nguồn: " + seg["source"], t, color=RED, size=26, sub="Kênh YouTube VTV24 · trích đoạn có ghi nguồn", right=True)
    elif sid == "p2":
        rain(img, t, 0.9)
        tag(d, "Luân phiên bằng tay hôm nay (đối chứng B2)", t, color=AMBER, size=30,
            sub="Bản sao số Bảo Yên · mỗi nhà mạng phát 6 giờ rồi nhường lượt")
        hr = 4 + 36 * min(t / dur, 1)
        legend(d, [(CYAN[:3], "Có sóng"), ((150, 20, 15), "Mất sóng")], 48, 170, fade(t, 0.5), size=24)
        text(d, (W - 60, 52), f"Giờ thứ {vn(hr, 1)}", 34, "bold", WHITE, fade(t, 0.3), "ra")
        a = fade(t, 6.2, 0.6)
        if a > 0:
            panel(d, (W / 2 - 560, 330, W / 2 + 560, 470), 0.55 * a, 18)
            text(d, (W / 2, 352), "Bật trạm nào? Của mạng nào? Lúc nào?", 58, "bold", WHITE, a, "ma")
            text(d, (W / 2, 425), "để nhiều người nhất còn gọi được cứu hộ", 32, "med", AMBER, a, "ma")
    elif sid == "s1":
        tag(d, "TelcoAlive · bản sao số vùng núi Bảo Yên, Lào Cai", t, color=CYAN,
            sub="Địa hình Copernicus DEM 30 m · dân số WorldPop 2020 (ô 100 m)")
        a = fade(t, 3.0)
        legend(d, [(OPC["Viettel"], "Viettel · 60 trạm"), (OPC["VNPT"], "VNPT · 40 trạm"), (OPC["MobiFone"], "MobiFone · 30 trạm"),
                   ((255, 150, 40), "Ô dân cư có sóng")], 48, H - 420, a, "130 trạm mô phỏng (21 trạm có 5G)", 24)
        a2 = fade(t, 5.0)
        panel(d, (W - 470, 150, W - 48, 330), 0.8 * a2, 12)
        text(d, (W - 450, 165), "168.095", 64, "heavy", WHITE, a2)
        text(d, (W - 450, 245), "dân trong vùng 41 × 39 km", 28, "med", GREY, a2)
        text(d, (W - 450, 284), "1.016 ô dân cư · 70 cụm thôn", 28, "med", GREY, a2)
        text(d, (W - 48, H - 20), "Vị trí trạm là tổng hợp (OpenCelliD không có dữ liệu trong vùng)", 22, "med", GREY,
             fade(t, 3.0), "rs")
    elif sid == "s2":
        rain(img, t, 1.0)
        a = fade(t, 0.3, 0.3) * (0.75 + 0.25 * math.sin(t * 8))
        panel(d, (W / 2 - 330, 60, W / 2 + 330, 150), 0.7, 14, fill=(90, 10, 10))
        text(d, (W / 2, 78), "MẤT ĐIỆN LƯỚI", 52, "heavy", WHITE, a, "ma")
        legend(d, [(AMBER, "Trạm chạy ắc quy"), ((150, 20, 15), "Ô dân cư mất sóng")], 48, H - 300, fade(t, 1.2), size=26)
    elif sid == "s3":
        tag(d, "Khối 1 · Bản đồ phụ thuộc", t, color=ORANGE, sub="Vùng phủ tính theo địa hình × dân số, từng nhà mạng")
        legend(d, [(ORANGE, "Chỉ 1 trạm phủ sóng: thôn phụ thuộc"), ((20, 110, 125), "Từ 2 trạm trở lên")], 48, H - 300,
               fade(t, 0.8), size=26)
        a = fade(t, 3.6, 0.5)
        if a > 0:
            panel(d, (W - 640, 170, W - 48, 330), 0.65 * a, 14, outline=ORANGE + (int(220 * a),))
            text(d, (W - 616, 188), "Trạm VNPT này là nguồn sóng duy nhất của", 28, "med", WHITE, a)
            text(d, (W - 616, 230), "5.380 người", 60, "heavy", ORANGE, a)
    elif sid == "s4":
        tag(d, "Khối 2 · Lập lịch luân phiên liên nhà mạng", t, color=CYAN,
            sub="Chạy lại mỗi 15 phút · roaming theo Thông tư 14/2025 Điều 9.1.g")
        u = min(t / dur, 1)
        step = int(u * (len(SCEN["t_h"]) - 1))
        hr = SCEN["t_h"][step]
        pct = SCEN["v1"][step] * 100
        modes = D["v1_modes"][step]
        a = fade(t, 0.4)
        panel(d, (W - 520, 150, W - 48, 470), 0.8 * a, 12)
        text(d, (W - 500, 165), f"Giờ {vn(hr, 1)} / 72", 40, "bold", WHITE, a)
        text(d, (W - 500, 225), "Dân còn liên lạc", 26, "med", GREY, a)
        text(d, (W - 500, 258), f"{vn(pct, 0)}%", 62, "heavy", CYAN, a)
        yy = 345
        for op in ("Viettel", "VNPT", "MobiFone"):
            m = modes[OPS == op]
            text(d, (W - 500, yy), f"{op}: {int((m == 3).sum())} đầy đủ · {int(((m >= 1) & (m < 3)).sum())} chỉ phủ",
                 24, "med", OPC[op], a)
            yy += 38
        legend(d, [(CYAN, "Ô dân cư có sóng"), ((150, 20, 15), "Ô dân cư mất sóng"), ((235, 235, 235), "Cột sáng cao: phát đầy đủ"),
                   ((140, 140, 140), "Cột sáng mờ: chỉ giữ vùng phủ")], 48, H - 420, fade(t, 1.0), size=24)
        text(d, (W - 48, H - 20), "Một kịch bản mô phỏng (seed 26) · TelcoAlive v1", 22, "med", GREY, fade(t, 1.0), "rs")
    elif sid == "s5":
        tag(d, "Lớp 5G là tải lớn nhất của trạm", t, color=(240, 70, 255), sub="Khi mất điện: tắt lớp dung lượng qua O-RAN (E2/A1)")
        sw = 8.0
        a = fade(t, 1.0)
        x0, y0 = W - 700, 170
        panel(d, (x0, y0, W - 48, y0 + 330), 0.66 * a, 14)
        text(d, (x0 + 24, y0 + 16), "Công suất một trạm 3 sector (mô hình)", 26, "bold", WHITE, a)
        full_w, cov_w, usable = 4800, 1050, 9600 * 0.7
        for i, (lab, wv, col, on) in enumerate((("4G + 5G đầy đủ", full_w, (240, 70, 255), t < sw),
                                               ("Chỉ 4G băng thấp", cov_w, CYAN, t >= sw))):
            yy = y0 + 70 + i * 120
            aa = a * (1.0 if on else 0.45)
            text(d, (x0 + 24, yy), lab, 26, "demi", WHITE, aa)
            bw = int(430 * wv / full_w * ease((t - 1.2 - i * 0.4) / 1.2))
            d.rounded_rectangle((x0 + 24, yy + 38, x0 + 24 + max(bw, 4), yy + 70), 6, fill=col + (int(255 * aa),))
            text(d, (x0 + 34 + max(bw, 4), yy + 36), f"{vn(wv)} W", 26, "bold", WHITE, aa)
            text(d, (x0 + 24, yy + 76), f"ắc quy 9,6 kWh (xả 70%) đủ ~{vn(usable / wv, 1)} giờ", 22, "med", GREY, aa)
        a2 = fade(t, sw, 0.4)
        if a2 > 0:
            panel(d, (W / 2 - 430, H - 330, W / 2 + 430, H - 220), 0.7 * a2, 14, outline=(240, 70, 255, int(220 * a2)))
            text(d, (W / 2, H - 316), "Lệnh O-RAN: tắt lớp 5G, giữ 4G băng thấp", 38, "bold", WHITE, a2, "ma")
            text(d, (W / 2, H - 266), "cuộc gọi khẩn cấp vẫn đi qua mọi nhà mạng", 26, "med", CYAN, a2, "ma")
        text(d, (W - 48, H - 20), "Giả định công suất vòng 1: sim/configs/power.yaml (có nguồn)", 22, "med", GREY, a, "rs")
    elif sid == "s6":
        tag(d, "Khối 3 · Mắt AI tại trạm", t, color=(60, 255, 140), sub="Raspberry Pi 5 + Hailo-8L · chạy tại biên, không cần cloud")
        # water reading in step with the Blender water keys (pad top 0.25 m)
        wl = np.interp(t, [0, 9, dur], [0.05, 0.62, 0.70])
        cm = max(0.0, (wl - 0.25) * 100)
        a = fade(t, 1.8)
        x0, y0 = W - 640, 160
        panel(d, (x0, y0, W - 48, y0 + 250), 0.66 * a, 14)
        text(d, (x0 + 24, y0 + 16), "Nhận diện từ camera", 26, "bold", WHITE, a)
        text(d, (x0 + 24, y0 + 60), f"Mực nước trên nền trạm: {vn(cm)} cm", 28, "demi", CYAN, a)
        text(d, (x0 + 24, y0 + 100), "Vạch ngập thiết bị: 80 cm", 26, "med", (255, 110, 100), a)
        text(d, (x0 + 24, y0 + 140), "Lối vào: bị nước chặn · Nhiên liệu: 35%", 26, "med", WHITE, a)
        text(d, (x0 + 24, y0 + 186), "Tần suất nhìn: dày khi nước lên, thưa khi đứng yên", 22, "med", GREY, a)
        msg = json.dumps({"site": "VNPT-068", "bat_h": 5.4, "fuel": 0.35, "water_cm": int(round(cm)), "mark_cm": 80,
                          "road": "blocked", "eta_h": 3.1}, separators=(",", ":"))
        a2 = fade(t, 7.5, 0.4)
        if a2 > 0:
            y1 = y0 + 280
            lines = [msg[i:i + 39] for i in range(0, len(msg), 39)]
            panel(d, (x0, y1, W - 48, y1 + 110 + 34 * len(lines)), 0.72 * a2, 14, outline=(60, 255, 140, int(200 * a2)))
            text(d, (x0 + 24, y1 + 14), f"Bản tin về trung tâm: {len(msg.encode())} byte (tối đa vài trăm byte)", 28, "bold", (60, 255, 140), a2)
            for i, l_ in enumerate(lines):
                d.text((x0 + 24, y1 + 60 + i * 34), l_, font=MONO,
                       fill=(210, 255, 225, int(255 * a2)))
            text(d, (x0 + 24, y1 + 66 + 34 * len(lines)), "không gửi video · đi được qua đường truyền yếu", 22, "med", GREY, a2)
        text(d, (W - 48, H - 20), "Số liệu trên bảng là ví dụ minh họa", 22, "med", GREY, a, "rs")
    elif sid == "e1":
        a = fade(t, 0.5) * (1 - fade(t, VO_DUR["e1"] + 0.3, 0.4))
        if a > 0:
            panel(d, (48, 150, 820, 470), 0.6 * a, 14)
            text(d, (72, 168), "Vòng 2 sẽ thêm", 32, "bold", WHITE, a)
            for i, s in enumerate(("Hậu cần xăng dầu, máy phát trên đường bị sạt",
                                   "Mạng 5G phần mềm chuẩn O-RAN, không phát sóng",
                                   "Trạm mini có ắc quy thật + đo điện năng AI",
                                   "Phỏng vấn kỹ sư nhà mạng, ban chỉ huy xã")):
                aa = a * fade(t, 0.9 + i * 0.9)
                text(d, (72, 228 + i * 58), "•  " + s, 27, "med", WHITE, aa)
        a2 = fade(t, VO_DUR["e1"] + 0.6, 0.6)
        if a2 > 0:
            panel(d, (W / 2 - 620, 300, W / 2 + 620, 560), 0.55 * a2, 22)
            text(d, (W / 2, 330), "TelcoAlive", 120, "heavy", WHITE, a2, "ma")
            text(d, (W / 2, 480), "Giữ cho còn sóng, để mọi lời kêu cứu đều đến được.", 40, "demi", (255, 200, 120), a2, "ma")


# ----------------------------------------------------------------------------- 2D segments & cards
BG = (9, 13, 22)
MONO = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)


def bg_grad():
    y = np.linspace(0, 1, H)[:, None, None]
    top = np.array([16, 24, 40])
    bot = np.array([6, 8, 14])
    arr = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


BGI = None


def card(seg, t, dur):
    img = BGI.copy()
    d = ImageDraw.Draw(img)
    if seg["id"] == "title":
        a = fade(t, 0.1, 0.5) * (1 - fade(t, dur - 0.45, 0.4))
        text(d, (W / 2, 330), "REV WIC 2026 · Chủ đề 5G", 34, "demi", CYAN, a, "ma")
        text(d, (W / 2, 400), "TelcoAlive", 132, "heavy", WHITE, a, "ma")
        text(d, (W / 2, 570), "Điều phối phát sóng luân phiên liên nhà mạng khi thiên tai cắt điện", 36, "med", GREY, a, "ma")
    else:
        a = fade(t, 0.1, 0.5)
        text(d, (W / 2, 120), "Nguồn và dữ liệu", 52, "bold", WHITE, a, "ma")
        rows = [
            ("Tư liệu VTV", "VTV1 Thời sự toàn cảnh 8/9/2024 · VTV24 “Nỗ lực đảm bảo liên lạc thông suốt sau mưa lũ”, 16/9/2024"),
            ("", "Trích đoạn từ kênh YouTube VTV24, dùng cho mục đích dự thi, có ghi nguồn"),
            ("Dữ liệu", "Copernicus DEM GLO-30 · WorldPop 2020 · 130 trạm tổng hợp (Viettel 60, VNPT 40, MobiFone 30)"),
            ("Mô phỏng", "50 kịch bản mất điện kiểu Yagi, 72 giờ, bước 15 phút · mã nguồn commit 0e1e733"),
            ("Kết quả", "Trung bình 50 kịch bản; hình 3D dùng một kịch bản (seed 26)"),
            ("Dựng hình", "Blender 5.2 (EEVEE) · giọng đọc tổng hợp tiếng Việt"),
        ]
        y = 240
        for h_, s in rows:
            if h_:
                text(d, (260, y), h_, 30, "bold", CYAN, a)
            for i, l_ in enumerate(wrap(s, 28, "med", 1300)):
                text(d, (520, y + i * 40), l_, 28, "med", WHITE, a)
            y += 40 * len(wrap(s, 28, "med", 1300)) + 28
        text(d, (W / 2, H - 120), "Đội TelcoAlive · REV WIC 2026", 34, "demi", GREY, a, "ma")
    return img


def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont(FONT)
    plt.rcParams["font.family"] = "Avenir Next"
    return plt


def fig_to_img(fig):
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())
    return Image.fromarray(buf.copy())


_cache2d = {}


def dashboard_map():
    if "map" in _cache2d:
        return _cache2d["map"]
    plt = _mpl()
    step = 96  # hour 24
    conn = D["v1_conn"]
    base = D["baseline"].astype(bool)
    left = np.zeros(conn.shape[1])
    for c in range(conn.shape[1]):
        run = 0
        for k in range(step, conn.shape[0]):
            if conn[k, c]:
                run += 1
            else:
                break
        left[c] = run * 0.25
    ll = D["cell_lonlat"]
    pop = D["cell_pop"]
    col = np.where(~base, "#2a2f38", np.where(left == 0, "#c0392b", np.where(left < 6, "#ff9f1a", "#22d3ee")))
    fig = plt.figure(figsize=(9.6, 8.4), dpi=100, facecolor="#0b1120")
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_facecolor("#0b1120")
    ax.scatter(ll[:, 0], ll[:, 1], s=8 + 40 * np.sqrt(pop / pop.max()), c=col, linewidths=0)
    sl = D["site_lonlat"]
    on = D["v1_modes"][step] > 0
    for op, c_ in (("Viettel", "#ff3b4a"), ("VNPT", "#2f86ff"), ("MobiFone", "#46ff78")):
        m = (OPS == op)
        ax.scatter(sl[m & on, 0], sl[m & on, 1], marker="^", s=70, c=c_, edgecolors="white", linewidths=0.6)
        ax.scatter(sl[m & ~on, 0], sl[m & ~on, 1], marker="^", s=40, facecolors="none", edgecolors="#596273", linewidths=0.8)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color("#1f2a3d")
    ax.set_aspect(1 / math.cos(math.radians(22.27)))
    img = fig_to_img(fig)
    plt.close(fig)
    # hamlets that go dark within 6 h
    ham_rows = []
    for h_ in np.unique(HAM):
        m = (HAM == h_) & base
        if not m.any():
            continue
        p_ = pop[m].sum()
        soon = pop[m & (left > 0) & (left < 6)].sum()
        dark = pop[m & (left == 0)].sum()
        ham_rows.append((h_, p_, soon, dark, left[m & (left > 0)].min() if (m & (left > 0)).any() else 0))
    soon_rows = sorted([r for r in ham_rows if r[2] > 0], key=lambda r: -r[2])[:5]
    ops = {op: (int((D["v1_modes"][step][OPS == op] == 3).sum()), int(((D["v1_modes"][step][OPS == op] >= 1)
            & (D["v1_modes"][step][OPS == op] < 3)).sum())) for op in ("Viettel", "VNPT", "MobiFone")}
    _cache2d["map"] = (img, soon_rows, ops, (left[base] > 0).dot(pop[base]) / pop[base].sum())
    return _cache2d["map"]


def seg_dashboard(t, dur):
    img = BGI.copy()
    d = ImageDraw.Draw(img)
    mimg, soon, ops, frac = dashboard_map()
    a = fade(t, 0.1, 0.5)
    text(d, (60, 40), "Khối 4 · Bảng điều hành", 40, "bold", WHITE, a)
    text(d, (60, 96), "Giờ thứ 24 của sự cố · dữ liệu từ mô phỏng seed 26", 24, "med", GREY, a)
    m = mimg.resize((int(mimg.width * 0.88), int(mimg.height * 0.88)))
    img.alpha_composite(Image.blend(Image.new("RGBA", m.size, BG + (255,)), m, a), (50, 150))
    x0 = 1030
    # commune panel
    panel(d, (x0, 150, W - 50, 560), 0.85 * a, 14, fill=(14, 20, 34))
    text(d, (x0 + 28, 170), "Ban chỉ huy xã: thôn sắp mất sóng (6 giờ tới)", 28, "bold", ORANGE, a)
    for i, (h_, p_, s_, dk, mn) in enumerate(soon):
        aa = a * fade(t, 0.8 + i * 0.35)
        y = 225 + i * 62
        text(d, (x0 + 28, y), f"Cụm dân cư #{h_:02d}", 28, "demi", WHITE, aa)
        text(d, (x0 + 330, y), f"{vn(s_)} người", 28, "med", WHITE, aa)
        text(d, (x0 + 560, y), f"còn ~{vn(mn, 1)} giờ", 28, "med", ORANGE, aa)
    text(d, (x0 + 28, 530 - 18), "Gợi ý: đưa điện thoại vệ tinh, chỉ điểm sạc pin", 24, "med", GREY, a * fade(t, 2.6))
    # operator panel
    panel(d, (x0, 580, W - 50, 860), 0.85 * a, 14, fill=(14, 20, 34))
    text(d, (x0 + 28, 598), "Kỹ sư nhà mạng: lịch đề xuất 24:00–24:15", 28, "bold", CYAN, a)
    for i, op in enumerate(("Viettel", "VNPT", "MobiFone")):
        aa = a * fade(t, 1.6 + i * 0.35)
        y = 650 + i * 54
        f_, c_ = ops[op]
        text(d, (x0 + 28, y), op, 28, "demi", OPC[op], aa)
        text(d, (x0 + 220, y), f"{f_} trạm đầy đủ · {c_} trạm chỉ giữ phủ", 26, "med", WHITE, aa)
    ab = a * fade(t, 3.0)
    d.rounded_rectangle((x0 + 28, 800, x0 + 228, 846), 10, fill=(30, 160, 90, int(255 * ab)))
    text(d, (x0 + 128, 806), "Duyệt", 28, "bold", WHITE, ab, "ma")
    text(d, (x0 + 250, 810), "kèm lý do cho từng trạm", 24, "med", GREY, ab)
    legend(d, [((34, 211, 238), "Còn sóng từ 6 giờ"), ((255, 159, 26), "Sắp mất sóng (dưới 6 giờ)"), ((192, 57, 43), "Đang mất sóng")],
           70, 165, a * fade(t, 1.0), size=22)
    return img


def seg_results(t, dur):
    plt = _mpl()
    img = BGI.copy()
    d = ImageDraw.Draw(img)
    a = fade(t, 0.1, 0.4)
    text(d, (60, 40), "Kết quả vòng 1 · 50 kịch bản mất điện kiểu Yagi tại Bảo Yên", 38, "bold", WHITE, a)
    text(d, (60, 94), "So với luân phiên bằng tay (B2) · bản sao số, có phân tích độ nhạy 8 trường hợp", 24, "med", GREY, a)
    u = ease(t / 6.5)
    n = len(SCEN["t_h"])
    k = max(2, int(u * n))
    fig = plt.figure(figsize=(10.4, 6.2), dpi=100, facecolor="#0e1424")
    ax = fig.add_axes([0.09, 0.13, 0.88, 0.78])
    ax.set_facecolor("#0e1424")
    ax.plot(SCEN["t_h"][:k], SCEN["b2"][:k] * 100, color="#9aa3b2", lw=2.6, label="Luân phiên bằng tay (B2)")
    ax.plot(SCEN["t_h"][:k], SCEN["v1"][:k] * 100, color="#22d3ee", lw=3.2, label="TelcoAlive v1")
    ax.set_xlim(0, 72)
    ax.set_ylim(0, 102)
    ax.set_xticks(range(0, 73, 12))
    ax.tick_params(colors="#c7cdd8", labelsize=13)
    for sp in ax.spines.values():
        sp.set_color("#2a3550")
    ax.set_xlabel("Giờ kể từ khi mất điện", color="#c7cdd8", fontsize=14)
    ax.set_ylabel("% dân còn liên lạc", color="#c7cdd8", fontsize=14)
    ax.grid(color="#1c2740", lw=0.8)
    lg = ax.legend(loc="lower right", fontsize=13, facecolor="#0e1424", edgecolor="#2a3550", labelcolor="#e6e9ef")
    ax.set_title("Một kịch bản (seed 26)", color="#8b93a3", fontsize=13, loc="left")
    chart = fig_to_img(fig)
    plt.close(fig)
    img.alpha_composite(Image.blend(Image.new("RGBA", chart.size, (14, 20, 36, 255)), chart, a), (50, 160))
    x0 = 1150
    a1 = fade(t, 2.0, 0.5)
    panel(d, (x0, 170, W - 50, 440), 0.8 * a1, 14, fill=(14, 20, 34))
    text(d, (x0 + 30, 190), "Dân-giờ có liên lạc", 30, "demi", GREY, a1)
    text(d, (x0 + 30, 236), "+3,1%", 100, "heavy", CYAN, a1)
    text(d, (x0 + 30, 370), "84,8% so với 82,3% · dương ở 8/8 phép thử độ nhạy", 22, "med", GREY, a1)
    a2 = fade(t, 6.6, 0.5)
    panel(d, (x0, 470, W - 50, 800), 0.8 * a2, 14, fill=(14, 20, 34))
    text(d, (x0 + 30, 490), "Người bị cô lập liên tục > 24 giờ", 30, "demi", GREY, a2)
    cnt = 21012 + (10059 - 21012) * ease((t - 7.2) / 2.5)
    text(d, (x0 + 30, 540), vn(21012), 56, "bold", (190, 196, 206), a2)
    d.line((x0 + 292, 578, x0 + 345, 578), fill=GREY + (int(255 * a2),), width=5)
    d.polygon([(x0 + 345, 566), (x0 + 362, 578), (x0 + 345, 590)], fill=GREY + (int(255 * a2),))
    text(d, (x0 + 385, 540), vn(cnt), 56, "heavy", CYAN, a2)
    text(d, (x0 + 30, 630), "giảm một nửa", 44, "heavy", WHITE, a2 * fade(t, 9.6, 0.4))
    text(d, (x0 + 30, 700), "tốt hơn ở 7/8 phép thử độ nhạy;", 22, "med", GREY, a2)
    text(d, (x0 + 30, 732), "ngoại lệ: ắc quy 19,2 kWh", 22, "med", GREY, a2)
    return img


def seg_fair(t, dur):
    img = BGI.copy()
    d = ImageDraw.Draw(img)
    a = fade(t, 0.1, 0.4)
    text(d, (60, 40), "Người bị cô lập liên tục > 24 giờ (trung bình 50 kịch bản)", 38, "bold", WHITE, a)
    rows = [("Luân phiên bằng tay (B2)", 21012, (150, 158, 170), "82,3% dân-giờ"),
            ("TelcoAlive v1 · nhiều dân-giờ nhất", 10059, CYAN, "84,8% dân-giờ"),
            ("TelcoAlive v2 · ưu tiên công bằng", 816, (60, 255, 140), "79,5% dân-giờ (-3,4%)")]
    x0, maxw = 640, 880
    for i, (lab, v, col, note) in enumerate(rows):
        y = 230 + i * 220
        aa = a * fade(t, 0.3 + i * 0.5)
        text(d, (x0 - 30, y + 18), lab, 32, "demi", WHITE, aa, "ra")
        text(d, (x0 - 30, y + 64), note, 24, "med", GREY, aa, "ra")
        bw = maxw * v / 21012 * ease((t - 0.4 - i * 0.5) / 1.2)
        d.rounded_rectangle((x0, y + 10, x0 + max(bw, 6), y + 100), 10, fill=col + (int(255 * aa),))
        text(d, (x0 + max(bw, 6) + 20, y + 26), vn(v), 52, "heavy", col, aa)
    text(d, (W / 2, H - 230), "Người điều hành chọn mục tiêu: nhiều dân-giờ nhất (v1) hay không để ai bị cô lập lâu (v2)", 28,
         "med", GREY, a * fade(t, 2.0), "ma")
    return img


# ----------------------------------------------------------------------------- main loop
def compose():
    global BGI
    BGI = bg_grad()
    FINAL.mkdir(parents=True, exist_ok=True)
    cache = {}
    gidx = 0
    for seg in SEGMENTS:
        n = seg["frames"]
        subs = seg_subs(seg)
        todo = ONLY is None or seg["id"] in ONLY
        for i in range(n):
            gidx += 1
            if not todo:
                continue
            t = i / FPS
            k = seg["kind"]
            if k == "card":
                img = card(seg, t, seg["dur"])
            elif k == "2d":
                img = {"s7": seg_dashboard, "r1": seg_results, "r2": seg_fair}[seg["id"]](t, seg["dur"])
            else:
                img = base_frame(seg, i, cache).convert("RGBA")
                if k == "3d":  # gentle vignette
                    img.alpha_composite(VIGN)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            hud(seg, d, img, t, seg["dur"])
            for s0, s1, s in subs:
                if s0 <= t < s1:
                    subtitle(d, s, min(1.0, (t - s0) / 0.15, (s1 - t) / 0.15 + 0.3), 250 if k in ("vtv", "vtvvo") else 70)
            img.alpha_composite(lay)
            # dip to black at segment edges (not inside cards that fade themselves)
            edge = min(i, n - 1 - i)
            if edge < 6 and k != "card":
                img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, 0.25 + 0.75 * edge / 6)
            img.convert("RGB").save(FINAL / f"{gidx:05d}.jpg", quality=94)
        print("segment", seg["id"], "frames", n, "->", gidx, flush=True)


def make_vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    a = np.clip((r - 0.75) / 0.7, 0, 1) ** 1.6 * 150
    v = np.zeros((H, W, 4), np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA")


VIGN = make_vignette()


# ----------------------------------------------------------------------------- audio
def music(path, dur):
    """Soft ambient pad generated here (no third-party music): slow minor chords + gentle pulse."""
    sr = 44100
    t = np.arange(int(dur * sr)) / sr
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 196.0, 246.94)]
    y = np.zeros_like(t)
    seg = 8.0
    for i, ch in enumerate(chords * int(dur // (seg * 4) + 2)):
        s0 = i * seg
        if s0 > dur:
            break
        m = (t >= s0 - 1) & (t < s0 + seg + 1.5)
        tt = t[m] - s0
        env = np.clip(tt / 2.0, 0, 1) * np.clip((seg + 1.5 - tt) / 2.5, 0, 1)
        for f_ in ch:
            for det in (-0.6, 0.6):
                y[m] += env * np.sin(2 * np.pi * (f_ / 2) * (1 + det / 1000) * tt) * 0.06
                y[m] += env * np.sin(2 * np.pi * f_ * (1 + det / 1000) * tt) * 0.03
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * t * 0.5) ** 8
    y *= 0.85 + 0.15 * pulse
    y = y / np.abs(y).max() * 0.5
    y *= np.clip(t / 2, 0, 1) * np.clip((dur - t) / 3, 0, 1)
    pcm = (y * 32767).astype(np.int16)
    import wave
    with wave.open(str(path), "wb") as w_:
        w_.setnchannels(1)
        w_.setsampwidth(2)
        w_.setframerate(sr)
        w_.writeframes(pcm.tobytes())


def audio():
    mpath = BUILD / "music.wav"
    music(mpath, TOTAL + 1)
    inputs, filters, mix = ["-i", str(mpath)], [], []
    # music level per segment: low under speech, a bit up on cards/3D-only stretches
    vol = []
    for s in SEGMENTS:
        lv = 0.10 if s["kind"] in ("vtv",) else (0.32 if s["kind"] == "card" else 0.2)
        vol.append(f"between(t,{s['start']},{s['start'] + s['dur']})*{lv}")
    filters.append(f"[0:a]volume='{'+'.join(vol)}':eval=frame[mus]")
    mix.append("[mus]")
    n = 1
    for s in SEGMENTS:
        if s["kind"] in ("vtv", "vtvvo"):
            src, a, b = s.get("audio", (s["video"][0][0], s["video"][0][1], s["video"][0][1] + s["dur"]))
            inputs += ["-ss", f"{a}", "-t", f"{min(b - a, s['dur'])}", "-i", str(VTV_DIR / src)]
            g = 1.0 if s["kind"] == "vtv" else s.get("duck", 0.12)
            dl = int(s["start"] * 1000)
            filters.append(f"[{n}:a]aformat=channel_layouts=mono,loudnorm=I=-18:TP=-2,volume={g},"
                           f"afade=t=in:d=0.25,afade=t=out:st={max(s['dur'] - 0.4, 0)}:d=0.4,adelay={dl}[a{n}]")
            mix.append(f"[a{n}]")
            n += 1
        keys = []
        if s["id"] == "e1":
            keys = [("e1", VO_DELAY), ("e2", VO_DELAY + VO_DUR["e1"] + 0.6)]
        elif "vo" in s:
            keys = [(s["vo"], VO_DELAY)]
        for kk, off in keys:
            inputs += ["-i", str(ROOT / "assets/vo" / f"{kk}.mp3")]
            dl = int((s["start"] + off) * 1000)
            filters.append(f"[{n}:a]aformat=channel_layouts=mono,loudnorm=I=-16:TP=-1.5,adelay={dl}[a{n}]")
            mix.append(f"[a{n}]")
            n += 1
    filters.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.95,"
                   f"atrim=0:{TOTAL},aformat=channel_layouts=stereo[out]")
    out = BUILD / "mix.m4a"
    subprocess.run([FFMPEG, "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)], check=True)
    return out


def encode(aud):
    out = ROOT / "TelcoAlive_REVWIC2026_vong1.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-framerate", str(FPS), "-i", str(FINAL / "%05d.jpg"), "-i", str(aud),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-movflags", "+faststart", "-c:a", "copy", "-shortest", str(out)], check=True)
    return out


if __name__ == "__main__":
    if "--audio-only" not in args:
        compose()
    if "--skip-audio" not in args and ONLY is None:
        print("video:", encode(audio()))
