"""Saves 2 frames per second plus pan, tilt and LED to a CSV (training data of healthy cables).

Run on the Pi (video service running): python tools/record_normal.py --seconds 120
On a PC without a camera: python tools/record_normal.py --test --seconds 3
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from tools import pitools  # noqa: E402

FRAMES = "/run/kashimo/frames/latest.jpg"  # CHECK ON PI
FPS = 2.0


def pose(url: str) -> dict:
    """pan, tilt, led from the controller; empty values when it is not running."""
    try:
        with urllib.request.urlopen(url, timeout=0.3) as res:
            state = json.loads(res.read())
        return {k: state.get(k, "") for k in ("pan", "tilt", "led")}
    except (OSError, ValueError):
        return {"pan": "", "tilt": "", "led": ""}


def record(out: Path, source: Path | None, seconds: float, url: str, sleep=time.sleep) -> int:
    """Returns the number of saved frames. source None = synthetic test frames."""
    out.mkdir(parents=True, exist_ok=True)
    saved, seen = 0, None
    with (out / "frames.csv").open("w", newline="", encoding="utf-8") as f:
        log = csv.DictWriter(f, ["file", "time", "pan", "tilt", "led"])
        log.writeheader()
        for i in range(int(seconds * FPS)):
            t0 = time.monotonic()
            frame = None
            if source is None:
                frame = np.full((720, 1280, 3), (i * 20) % 255, np.uint8)
            elif source.exists() and source.stat().st_mtime != seen:
                seen = source.stat().st_mtime
                if time.time() - seen < 2.0:
                    frame = cv2.imread(str(source))
            if frame is not None:
                name = f"{saved + 1:06d}.jpg"
                if not cv2.imwrite(str(out / name), frame, [cv2.IMWRITE_JPEG_QUALITY, 95]):
                    raise OSError(f"cannot write {out / name}")
                log.writerow({"file": name, "time": datetime.now().isoformat(timespec="milliseconds"), **pose(url)})
                f.flush()
                saved += 1
            sleep(max(1.0 / FPS - (time.monotonic() - t0), 0))
    return saved


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Record healthy footage")
    ap.add_argument("--seconds", type=float, default=60)
    ap.add_argument("--out", help="folder (default runs/normal_<date_time>)")
    ap.add_argument("--test", action="store_true", help="synthetic frames, no camera")
    a = ap.parse_args(argv)
    cfg = pitools.load_config()
    source = None if a.test else Path(os.environ.get("KASHIMO_FRAMES", FRAMES))
    if source is not None and not source.exists():
        print(f"no camera frame at {source}: start the video service, or use --test", file=sys.stderr)
        return 1
    out = Path(a.out) if a.out else pitools.ROOT / "runs" / f"normal_{datetime.now():%Y%m%d_%H%M%S}"
    url = f"http://127.0.0.1:{cfg.get('ws_port') or 8765}/internal/state"
    try:
        saved = record(out, source, a.seconds, url)
    except KeyboardInterrupt:
        saved = len(list(out.glob("*.jpg")))
    print(f"{saved} frames in {out}")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main())
