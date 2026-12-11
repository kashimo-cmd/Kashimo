"""Times a detector over 100 frames and prints ONE JSON line (design T1, 6.2).

Run: python tools/bench_detector.py --detector onnx --model-dir model [--with-video] [--image photo.jpg]
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from pi.ai.detectors import base  # noqa: E402
from tools import pitools  # noqa: E402


class StreamCounter(threading.Thread):
    """Counts the frames of the video stream while the benchmark runs."""

    def __init__(self, url: str):
        super().__init__(daemon=True)
        self.url, self.frames, self.first, self.last = url, 0, None, None
        self.stop = threading.Event()

    def run(self):
        cap = cv2.VideoCapture(self.url)
        while not self.stop.is_set():
            if not cap.grab():
                break
            self.last = time.monotonic()
            self.first = self.first or self.last
            self.frames += 1
        cap.release()

    def fps(self) -> float | None:
        if self.frames < 2 or self.last == self.first:
            return None
        return round((self.frames - 1) / (self.last - self.first), 1)


def bench(det, frames: list[np.ndarray], runs: int) -> dict:
    det.score(frames[0])  # warm-up, not timed
    times, cpu0, wall0 = [], time.process_time(), time.perf_counter()
    for i in range(runs):
        t0 = time.perf_counter()
        det.score(frames[i % len(frames)])
        times.append((time.perf_counter() - t0) * 1000)
    wall = time.perf_counter() - wall0
    out = {"detector": det.name, "runs": runs, "ms_avg": round(float(np.mean(times)), 1),
           "ms_p95": round(float(np.percentile(times, 95)), 1), "rss_mb": pitools.rss_mb(),
           "cpu_percent": round(100 * (time.process_time() - cpu0) / wall, 1) if wall > 0 else None,
           "temp_c": pitools.cpu_temp(), "throttled": pitools.throttled()}
    t0 = time.perf_counter()
    det.explain(frames[0], det.score(frames[0])[1])
    out["alert_heatmap_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Detector benchmark")
    ap.add_argument("--config")
    ap.add_argument("--detector", choices=base.NAMES)
    ap.add_argument("--model-dir")
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--image", help="use this picture instead of random noise")
    ap.add_argument("--with-video", action="store_true", help="also measure the stream fps (video service running)")
    a = ap.parse_args(argv)
    cfg = pitools.load_config(a.config)
    ai = cfg.get("ai") or {}
    folder = Path(a.model_dir or ai.get("model_dir", "model"))
    folder = folder if folder.is_absolute() else pitools.ROOT / folder
    try:
        det = base.make(a.detector or ai.get("detector", "dummy"), str(folder), int(ai.get("threads", 2)))
    except Exception as exc:
        print(f"detector not loaded: {exc}", file=sys.stderr)
        return 1
    if a.image:
        frames = [cv2.imread(a.image)]
        if frames[0] is None:
            print(f"cannot read {a.image}", file=sys.stderr)
            return 1
    else:
        rng = np.random.default_rng(0)
        frames = [rng.integers(0, 256, (720, 1280, 3), np.uint8) for _ in range(2)]
    counter = None
    if a.with_video:
        counter = StreamCounter(cfg["video"]["rtsp_url"].format(pi_ip="127.0.0.1"))
        counter.start()
    out = bench(det, frames, max(a.runs, 1))
    if counter:
        counter.stop.set()
        counter.join(timeout=5)
        out["video_fps"] = counter.fps()
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
