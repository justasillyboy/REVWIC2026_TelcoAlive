#!/usr/bin/env python3
"""Energy per inference on Raspberry Pi 5 + Hailo-8L, measured with the Pi 5 PMIC.

Runs on the Pi (stdlib only):
    python3 pi_power_bench.py --hef yolov8n_seg.hef --idle-s 60 --active-s 120 --out results/pi5-hailo8l.json

Board power = sum of V*I over PMIC rails that report both (`vcgencmd pmic_read_adc`),
sampled at 5 Hz. The PMIC does not see the AI HAT+'s 5 V current, so also pass readings
from an inline USB-C power meter (--external-idle-w/--external-active-w). J/inference = (mean active W - mean idle W) / FPS, so it is the energy
the inference adds on top of an idle board, not the board's total draw.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import subprocess
import threading
import time
from pathlib import Path

_LINE = re.compile(r"^\s*(\S+?)_([AV])\s+(current|volt)\(\d+\)=([0-9.]+)[AV]\s*$")


def parse_pmic(text: str) -> dict[str, tuple[float, float]]:
    volts, amps = {}, {}
    for line in text.splitlines():
        m = _LINE.match(line)
        if not m:
            continue
        name, _, kind, val = m.groups()
        (volts if kind == "volt" else amps)[name] = float(val)
    return {k: (volts[k], amps[k]) for k in volts.keys() & amps.keys()}


def total_power_w(rails: dict[str, tuple[float, float]]) -> float:
    return sum(v * a for v, a in rails.values())


def fps_from_hailortcli(output: str) -> float:
    vals = re.findall(r"FPS\s+\(streaming\)\s*=\s*([0-9.]+)", output) or re.findall(r"FPS\D*([0-9.]+)", output)
    if not vals:
        raise ValueError("no FPS in hailortcli output")
    return float(vals[-1])


def summarize_bench(idle_w: list[float], active_w: list[float], fps: float,
                    external_idle_w: float | None = None, external_active_w: float | None = None) -> dict:
    idle, active = statistics.fmean(idle_w), statistics.fmean(active_w)
    res = {"idle_w_mean": idle, "active_w_mean": active, "fps": fps,
           "j_per_inference": (active - idle) / fps, "n_idle": len(idle_w), "n_active": len(active_w),
           "note": ("PMIC rails cover the SoC side only; the AI HAT+ draws 5 V straight from the header, "
                    "whose current the PMIC does not report. Use the external USB-C meter for the total.")}
    if external_idle_w is not None and external_active_w is not None:
        res["external_idle_w"], res["external_active_w"] = external_idle_w, external_active_w
        res["j_per_inference_external"] = (external_active_w - external_idle_w) / fps
    return res


def _sample(stop: threading.Event, out: list[float], hz: float = 5.0) -> None:
    while not stop.is_set():
        txt = subprocess.run(["vcgencmd", "pmic_read_adc"], capture_output=True, text=True).stdout
        out.append(total_power_w(parse_pmic(txt)))
        time.sleep(1.0 / hz)


def _measure(seconds: float, cmd: list[str] | None) -> tuple[list[float], str]:
    samples: list[float] = []
    stop = threading.Event()
    th = threading.Thread(target=_sample, args=(stop, samples), daemon=True)
    th.start()
    out = ""
    if cmd:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    else:
        time.sleep(seconds)
    stop.set()
    th.join()
    return samples, out


def _cmd(args: list[str]) -> str:
    return subprocess.run(args, capture_output=True, text=True).stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hef", required=True)
    ap.add_argument("--idle-s", type=float, default=60)
    ap.add_argument("--active-s", type=int, default=120)
    ap.add_argument("--out", required=True)
    ap.add_argument("--external-idle-w", type=float, help="USB-C inline meter reading while idle")
    ap.add_argument("--external-active-w", type=float, help="USB-C inline meter reading during the benchmark")
    a = ap.parse_args()
    idle, _ = _measure(a.idle_s, None)
    active, out = _measure(a.active_s, ["hailortcli", "benchmark", a.hef, "-t", str(a.active_s)])
    res = summarize_bench(idle, active, fps_from_hailortcli(out), a.external_idle_w, a.external_active_w)
    res.update({
        "hef": Path(a.hef).name,
        "hef_sha256": hashlib.sha256(Path(a.hef).read_bytes()).hexdigest(),
        "hailort_version": _cmd(["hailortcli", "--version"]),
        "device": _cmd(["hailortcli", "fw-control", "identify"]),
        "soc_temp": _cmd(["vcgencmd", "measure_temp"]),
        "throttled": _cmd(["vcgencmd", "get_throttled"]),
        "date": time.strftime("%Y-%m-%dT%H:%M:%S"),
    })
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
