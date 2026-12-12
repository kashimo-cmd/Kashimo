"""AI worker (design 6.4): newest frame -> detector -> ALERT_DEFECT to the controller.

Run: python -m pi.ai.worker            (service mode, needs the controller on this machine)
     python -m pi.ai.worker --image X  (score one picture, or "blank", and print one JSON line)
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import yaml

from common import constants as C
from pi.ai.detectors import base
from pi.ai.rules import Alerter, Gate

log = logging.getLogger("kashimo.ai")
ROOT = Path(__file__).resolve().parents[2]
FRAMES = "/run/kashimo/frames/latest.jpg"  # CHECK ON PI (K10 writes it)
STALE_S = 2.0  # an older frame is not scored
NAME = re.compile(r"^(\d{6})(_heat)?\.jpg$")


def http_json(url: str, body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=2.0) as res:
        return json.loads(res.read() or b"{}")


def save_alert(folder: Path, frame: np.ndarray, heat: np.ndarray) -> tuple[str, str]:
    """Writes NNNNNN.jpg and NNNNNN_heat.jpg (never over an old one); returns their /alerts/ paths."""
    folder.mkdir(parents=True, exist_ok=True)
    used = [int(m.group(1)) for p in folder.iterdir() if (m := NAME.match(p.name))]
    stem = f"{max(used, default=0) + 1:06d}"
    heat = cv2.resize(heat.astype(np.float32), (frame.shape[1], frame.shape[0]))
    color = cv2.applyColorMap((np.clip(heat, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_JET)
    alpha = np.clip(heat, 0, 1)[:, :, None] * 0.5
    overlay = (frame * (1 - alpha) + color * alpha).astype(np.uint8)
    for name, img in ((f"{stem}.jpg", frame), (f"{stem}_heat.jpg", overlay)):
        if not cv2.imwrite(str(folder / name), img):
            raise OSError(f"cannot write {folder / name}")
    return f"/alerts/{stem}.jpg", f"/alerts/{stem}_heat.jpg"


class Worker:
    def __init__(self, detector, ai_cfg: dict, url: str, frames: Path, alerts: Path,
                 call=http_json, clock=time.time):
        self.det, self.url, self.frames, self.alerts = detector, url, Path(frames), Path(alerts)
        self.call, self.clock = call, clock
        self.gate = Gate()
        self.alerter = Alerter(ai_cfg.get("consecutive", 3), ai_cfg.get("cooldown_s", 5))
        self.ai_ms, self._seen = 0.0, None

    def step(self) -> None:
        """One 0.5 s tick. Raises OSError when the controller does not answer."""
        state = self.call(f"{self.url}/internal/state")
        now = self.clock()
        if self.det is None:
            status = "NO_MODEL"
        else:
            status = self.gate.check(state, now)
            if status:
                self.alerter.reset()
            else:
                status = "DUMMY" if self.det.name == "dummy" else "RUNNING"
                self._score(now)
        self.call(f"{self.url}/internal/ai_status", {"ai": status, "ai_ms": self.ai_ms})

    def _score(self, now: float) -> None:
        try:
            stamp = self.frames.stat().st_mtime
        except OSError:
            return
        if stamp == self._seen or now - stamp > STALE_S or stamp < self.gate.still_from:
            return
        self._seen = stamp
        frame = cv2.imread(str(self.frames))
        if frame is None:
            return
        t0 = time.perf_counter()
        score, heat = self.det.score(frame)
        self.ai_ms = round((time.perf_counter() - t0) * 1000, 1)
        if not self.alerter.update(score, self.det.threshold, now):
            return
        frame_url, heat_url = save_alert(self.alerts, frame, self.det.explain(frame, heat))
        data = {"score": round(score, 4), "frame": frame_url, "heat": heat_url, "detector": self.det.name}
        if self.det.last_class:
            data["class"] = self.det.last_class
        if self.det.last_box:
            data["box"] = self.det.last_box
        self.call(f"{self.url}/internal/event", {"data": data})
        log.info("ALERT %s", data)


def check_image(det, path: str) -> dict:
    """Score one picture. The first run is a warm-up and is not timed."""
    frame = np.zeros((720, 1280, 3), np.uint8) if path == "blank" else cv2.imread(path)
    if frame is None:
        raise SystemExit(f"cannot read {path}")
    det.score(frame)
    t0 = time.perf_counter()
    score, _ = det.score(frame)
    ms = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    det.explain(frame, np.zeros(frame.shape[:2], np.float32))
    explain_ms = (time.perf_counter() - t0) * 1000
    return {"box": det.last_box, "explain_ms": round(explain_ms, 1), "detector": det.name, "class": det.last_class, "score": round(score, 4), "threshold": det.threshold,
            "above_threshold": score > det.threshold, "ms": round(ms, 1)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Kashimo AI worker")
    ap.add_argument("--config", help="config.yaml (default: KASHIMO_CONFIG or config/config.yaml)")
    ap.add_argument("--detector", choices=base.NAMES, help="override ai.detector")
    ap.add_argument("--model-dir", help="override ai.model_dir")
    ap.add_argument("--image", help='score one picture (or "blank") and exit')
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    path = Path(a.config or os.environ.get("KASHIMO_CONFIG") or ROOT / "config" / "config.yaml")
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    ai = cfg.get("ai") or {}
    model_dir = Path(a.model_dir or ai.get("model_dir", "model"))
    model_dir = model_dir if model_dir.is_absolute() else ROOT / model_dir
    try:
        det = base.make(a.detector or ai.get("detector", "dummy"), str(model_dir), int(ai.get("threads", 2)))
    except Exception as exc:  # any load failure means NO_MODEL, never the dummy
        log.error("detector not loaded: %s", exc)
        det = None
    if a.image:
        if det is None:
            return 1
        print(json.dumps(check_image(det, a.image)))
        return 0
    if ai.get("pose_gate_deg") is not None:
        log.warning("ai.pose_gate_deg is not implemented and is ignored")
    if hasattr(os, "nice"):
        os.nice(max(int(ai.get("nice", 10)) - os.nice(0), 0))
    worker = Worker(det, ai, f"http://127.0.0.1:{cfg.get('ws_port') or C.WS_PORT}",
                    Path(os.environ.get("KASHIMO_FRAMES", FRAMES)),
                    Path(os.environ.get("KASHIMO_ALERTS_DIR") or ROOT / "runs" / "alerts"))
    period, down = 1.0 / float(ai.get("fps", 2)), False
    try:
        while True:
            t0 = time.monotonic()
            try:
                worker.step()
                down = False
            except OSError as exc:
                if not down:
                    log.warning("controller or disk not available: %s", exc)
                down = True
            except Exception:
                log.exception("step failed")
            time.sleep(max(period - (time.monotonic() - t0), 0.05))
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
