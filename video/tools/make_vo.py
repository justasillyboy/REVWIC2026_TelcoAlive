"""Generate voice-over mp3s with edge-tts. Skips lines whose TTS text is unchanged (cache by hash), so a
rate-limited run can simply be repeated. Usage: <venv with edge-tts>/bin/python make_vo.py"""
import asyncio
import hashlib
import json
import subprocess
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent))
from narration import RATE, VO, VOICE, say  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "assets/vo"
OUT.mkdir(parents=True, exist_ok=True)
HASHES = OUT / "hashes.json"


async def one(key: str, text: str) -> bool:
    """edge-tts CLI with a hard timeout; the service often drops the first request, so retry."""
    cli = str(Path(sys.executable).parent / "edge-tts")
    f = OUT / f"{key}.mp3"
    for attempt in range(10):
        f.unlink(missing_ok=True)
        try:
            subprocess.run([cli, "--voice", VOICE, f"--rate={RATE}", "--text", text, "--write-media", str(f)],
                           capture_output=True, timeout=45)
        except subprocess.TimeoutExpired:
            pass
        if f.exists() and f.stat().st_size > 1000:
            return True
        print(key, "retry", attempt, flush=True)
        await asyncio.sleep(3 + 2 * attempt)
    return False


async def main():
    done = json.loads(HASHES.read_text()) if HASHES.exists() else {}
    failed = []
    for key, sub in VO:
        text = say(sub)
        h = hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()
        if done.get(key) == h and (OUT / f"{key}.mp3").exists():
            continue
        if await one(key, text):
            done[key] = h
            HASHES.write_text(json.dumps(done, indent=1))
            print("ok", key, flush=True)
        else:
            failed.append(key)
        await asyncio.sleep(2)
    return failed


failed = asyncio.run(main())
dur = {}
for key, _ in VO:
    f = OUT / f"{key}.mp3"
    if f.exists() and f.stat().st_size > 1000:
        d = subprocess.run(["/opt/homebrew/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(f)], capture_output=True, text=True).stdout
        dur[key] = round(float(d), 2)
(OUT / "durations.json").write_text(json.dumps(dur, indent=1))
print(dur, "total", round(sum(dur.values()), 1), "failed", failed)
sys.exit(1 if failed else 0)
