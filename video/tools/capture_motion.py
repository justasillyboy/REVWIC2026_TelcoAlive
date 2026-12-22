"""Capture HTML motion graphics (video/motion/index.html) and dashboard segments frame by frame.

Usage: <venv with playwright>/bin/python capture_motion.py [segment ids...] [--still]
Writes build/web/<id>/f_00001.jpg ... at 1920x1080, FPS from timeline.py.
Serves only dashboard/ and video/motion/ (each on its own port, bound to 127.0.0.1).
"""
import asyncio
import subprocess
import sys
import time
from pathlib import Path

from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).parent))
from timeline import FPS, SEGMENTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUT = ROOT / "build/web"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
STILL = "--still" in sys.argv
DASH_URL, MOTION_URL = "http://127.0.0.1:8766/index.html", "http://127.0.0.1:8767/index.html"

# dashboard plans: parts = (start fraction of the segment, view, site picker, sim hour at part start, at part end)
DASH = {
    "k3": dict(parts=[(0.0, "site", "kit", 8.0, 8.4), (0.6, "site", "estimate", 8.4, 8.8)],
               callout=(0.76, "<div class='c-k'>Không biết ắc quy thật</div><div class='c-v'>+8.155 người</div>"
                              "<div class='c-s'>bị cô lập quá 24 giờ · tệ hơn ở 50/50 kịch bản</div>"),
               # opaque and exactly over the two lower cards, so no dashboard text shows under it
               css="#callout{left:906px!important;top:444px!important;width:992px!important;height:259px!important;"
                   "background:#0d1626!important;padding:44px 36px!important}"),
    "k4": dict(parts=[(0.0, "ops", None, 5.0, 7.0), (0.47, "commune", None, 19.5, 22.0)], callout=None),
    # static view; the compose camera moves. The KPI row is one outage replay, not the K5 result, so it is left out here
    "k5": dict(parts=[(0.0, "backup", None, 30.0, 30.0)], callout=None, css=".kpis{display:none!important}"),
}


def serve(directory: Path, port: int):
    return subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "-d", str(directory)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def main():
    servers = [serve(REPO / "dashboard", 8766), serve(ROOT / "motion", 8767)]
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(channel="chrome")
            pg = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            pg2 = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)  # dashboard: 4K, zoomed in compose
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for seg in SEGMENTS:
                if seg["kind"] not in ("html", "dash") or (args and seg["id"] not in args):
                    continue
                d = OUT / seg["id"]
                d.mkdir(parents=True, exist_ok=True)
                n = seg["frames"]
                frames = [int(n * u) for u in (0.3, 0.97)] if STILL else list(range(n))
                t0 = time.time()
                if seg["kind"] == "html":
                    await pg.goto(MOTION_URL)
                    await pg.evaluate(f"MOTION.load('{seg['id']}', {seg['dur']})")
                    for i in frames:
                        await pg.evaluate(f"MOTION.frame({i / FPS})")
                        await pg.screenshot(path=str(d / f"f_{i + 1:05d}.jpg"), type="jpeg", quality=92)
                else:
                    plan = DASH[seg["id"]]
                    await pg2.goto(DASH_URL)
                    await pg2.evaluate("window.TA.ready")
                    if plan.get("css"):
                        await pg2.add_style_tag(content=plan["css"])
                    parts = plan["parts"]
                    for i in frames:
                        u = i / max(n - 1, 1)
                        k = max(j for j, pt in enumerate(parts) if pt[0] <= u)
                        a, view, site, h0, h1 = parts[k]
                        b_ = parts[k + 1][0] if k + 1 < len(parts) else 1.0
                        hour = h0 + (h1 - h0) * (u - a) / (b_ - a)
                        await pg2.evaluate(f"TA.setView('{view}')")
                        if site:
                            await pg2.evaluate(f"TA.pickSite('{site}', {h0}, {h1})")
                        await pg2.evaluate(f"TA.setT({hour})")
                        c = plan["callout"]
                        await pg2.evaluate(f"TA.callout({repr(c[1]) if c and u >= c[0] else 'null'})")
                        await pg2.screenshot(path=str(d / f"f_{i + 1:05d}.jpg"), type="jpeg", quality=92)
                print(seg["id"], len(frames), f"{time.time() - t0:.0f}s", flush=True)
            if errs:
                print("PAGE ERRORS", errs[:5])
            await b.close()
    finally:
        for s in servers:
            s.terminate()


asyncio.run(main())
