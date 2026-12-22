"""Single source of truth for the video's cut list (v4, 22/12/2026; v3 13/12, v2 09/12 in git history). Every builder reads times from here.

kind:
  card   2D card (HTML motion graphic, captured)
  vtv    VTV footage; `video` = list of (file, in, out) pieces; `audio` = (file, in, out) original sound
  vtvvo  VTV footage under our voice-over (original sound ducked)
  3d     Blender shot from blender_scene_v2.py; `shot` names the camera/state block
  dash   the web dashboard (dashboard/index.html) captured frame by frame; `plan` = list of (t0, view, site, h0, h1)
  html   HTML motion graphic (video/motion/<id>.html) captured frame by frame
"""
import json
import sys
from pathlib import Path

FPS = 24
W, H = 1920, 1080
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from narration import VO  # noqa: E402

_dur_file = ROOT / "assets/vo/durations.json"
VO_DUR = json.loads(_dur_file.read_text()) if _dur_file.exists() else {}
VO_TEXT = dict(VO)
PAD = 0.45  # breath after each voice-over line


def vo(key):
    if key in VO_DUR:
        return round(VO_DUR[key] + PAD, 2)
    return round(len(VO_TEXT[key].split()) / 3.4 + PAD, 2)  # estimate until the mp3 exists


VTV_TELECOM = "yagi_0809_telecom.mp4"  # VTV1 Thời sự toàn cảnh 8/9/2024, 23:36–25:22 (YouTube VTV24 LQ9hENqRX20)
VTV_THAINGUYEN = "mobJ5Xw_pOM.mp4"  # VTV24 16/9/2024 "Nỗ lực đảm bảo liên lạc thông suốt sau mưa lũ"

SEGMENTS = [
    dict(id="title", kind="html", dur=2.2),
    dict(id="c1", kind="vtv", dur=17.0,
         audio=(VTV_TELECOM, 2.7, 19.7),
         video=[(VTV_TELECOM, 2.7, 7.7), (VTV_TELECOM, 20.5, 32.5)],
         source="VTV1 · Thời sự toàn cảnh 8/9/2024",
         subs=[(0.3, 9.0, "Cơn bão số 3 đã khiến 7 tuyến cáp quang liên tỉnh bị đứt, 27 cột phát sóng bị gãy đổ,"),
               (9.0, 17.0, "hơn 6.200 trạm phát sóng bị mất điện, gây mất liên lạc di động tại nhiều tỉnh thành Bắc Bộ.")]),
    dict(id="p1", kind="vtvvo", vo="p1", dur=vo("p1"),
         video=[(VTV_THAINGUYEN, 4.5, 4.5 + vo("p1"))], duck=0.12,
         source="VTV24 · Thái Nguyên, 16/9/2024"),
    dict(id="c4", kind="vtv", dur=10.5, cache_from=4.8,  # frames cached from the full clip; cut at the 0.5 s pause
         audio=(VTV_TELECOM, 83.6 + 4.8, 83.6 + 15.3),
         video=[(VTV_TELECOM, 83.6 + 4.8, 83.6 + 15.3)],
         source="VTV1 · Thời sự toàn cảnh 8/9/2024",
         subs=[(0.1, 5.6, "Chúng tôi cho phép các doanh nghiệp roaming trong thời gian một doanh nghiệp chưa khắc phục được sự cố,"),
               (5.6, 10.5, "nhưng doanh nghiệp khác đã khắc phục được, để đảm bảo thông tin liên lạc cho người dân.")]),
    dict(id="p2", kind="3d", shot="A", vo="p2", dur=vo("p2")),
    dict(id="w1", kind="html", vo="w1", dur=vo("w1")),
    dict(id="w2", kind="html", vo="w2", dur=vo("w2")),
    dict(id="s1", kind="3d", shot="B", vo="s1", dur=vo("s1")),
    dict(id="s2", kind="3d", shot="C", vo="s2", dur=vo("s2") + 0.3),
    dict(id="k1", kind="3d", shot="D", vo="k1", dur=vo("k1") + 0.2),
    dict(id="k2", kind="3d", shot="E", vo="k2", dur=vo("k2") + 0.2),
    dict(id="k2b", kind="html", vo="k2b", dur=vo("k2b") + 0.3),  # power chart for the whole segment (v4: tower shot dropped)
    dict(id="k3", kind="dash", vo="k3", dur=vo("k3") + 0.2),
    dict(id="k4", kind="dash", vo="k4", dur=vo("k4") + 0.2),
    dict(id="k5", kind="dash", vo="k5", dur=vo("k5") + 0.3),  # dashboard "Dự phòng" view, results/k5 held-out
    dict(id="r2", kind="html", vo="r2", dur=vo("r2") + 0.3),
    dict(id="e1", kind="3d", shot="H", vo="e1", dur=vo("e1") + vo("e2") + 0.55),
    dict(id="credits", kind="html", dur=3.2),
]

# 3D shots are rendered against these lengths (09/12); a voice line that grows past its shot is an error.
LOCK3D = {"p2": 10.51, "s1": 9.83, "s2": 5.38, "e1": 13.9}  # k1, k2 re-rendered after the 09/12 rewrite
for s in SEGMENTS:
    if s["id"] in LOCK3D:
        need = s["dur"]
        s["dur"] = LOCK3D[s["id"]]
        assert need <= s["dur"] + 0.25, f"voice for {s['id']} now needs {need:.2f}s > locked {s['dur']}s: re-render the shot"

_f = 0  # starts come from whole frames so video and audio never drift or leave gaps
for s in SEGMENTS:
    s["dur"] = round(s["dur"], 2)
    s["frames"] = int(round(s["dur"] * FPS))
    s["start"] = _f / FPS
    _f += s["frames"]
TOTAL = _f / FPS

if __name__ == "__main__":
    for s in SEGMENTS:
        est = "" if s.get("vo") is None or s["vo"] in VO_DUR else "  (ước lượng)"
        print(f'{s["start"]:7.2f}  {s["dur"]:5.2f}  {s["id"]:8s} {s["kind"]:6s} {s.get("shot", "")}{est}')
    print("TOTAL", TOTAL, "s;  3D frames:", sum(s["frames"] for s in SEGMENTS if s["kind"] == "3d"))
