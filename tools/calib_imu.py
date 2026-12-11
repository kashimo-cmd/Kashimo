"""Keeps the robot still (default 10 min) and reports the heading drift (design T20). Prints one JSON line.

Run on the Pi, controller service stopped: HW_MODE=pi python tools/calib_imu.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np  # noqa: E402

from pi.controller.hw import HW  # noqa: E402
from tools import pitools  # noqa: E402

CAL_S = 3.0
TARGET_DPM = 5.0


def collect(hw, seconds: float, rate: float = 100.0, sleep=time.sleep, clock=time.monotonic):
    """Samples and their times. Read errors are counted, not fatal."""
    times, samples, errors = [], [], 0
    start = nxt = clock()
    while (now := clock()) - start < seconds:
        try:
            samples.append(hw.imu_read())
            times.append(now - start)
        except OSError:
            errors += 1
        nxt += 1.0 / rate
        sleep(max(nxt - clock(), 0))
    return np.array(times), np.array(samples, float), errors


def report(times: np.ndarray, samples: np.ndarray, errors: int = 0) -> dict:
    """Bias from the first 3 s (as at boot), then the heading drift with that fixed bias."""
    cal = times <= CAL_S
    if cal.sum() < 2 or (~cal).sum() < 2:
        raise ValueError(f"need more than {CAL_S:.0f} s of samples")
    bias = float(samples[cal, 5].mean())
    t, gz = times[~cal], samples[~cal, 5] - bias
    drift = float(np.sum((gz[1:] + gz[:-1]) / 2 * np.diff(t)))
    minutes = (t[-1] - t[0]) / 60
    accel = samples[:, :3].mean(axis=0)
    return {"seconds": round(float(times[-1]), 1), "samples": len(times), "read_errors": errors,
            "bias_dps": round(bias, 4), "gyro_noise_dps": round(float(gz.std()), 4),
            "drift_deg": round(drift, 2), "drift_deg_per_min": round(drift / minutes, 2),
            "accel_g": [round(float(v), 3) for v in accel],
            "z_axis_up": bool(accel[2] > 0.9), "within_target": bool(abs(drift / minutes) < TARGET_DPM)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="IMU drift report")
    ap.add_argument("--seconds", type=float, default=600)
    a = ap.parse_args(argv)
    if a.seconds < CAL_S + 1:
        raise SystemExit(f"--seconds must be at least {CAL_S + 1:.0f}")
    cfg = pitools.load_config()
    mode = os.environ.get("HW_MODE") or cfg.get("hw_mode")
    if mode == "pi":
        pitools.need_pins_free(cfg)
    else:
        print("MOCK mode: fake still sensor, the numbers mean nothing", file=sys.stderr)
    print(f"keep the robot still for {a.seconds:.0f} s", file=sys.stderr)
    with HW(mode) as hw:
        data = collect(hw, a.seconds)
    print(json.dumps({"mode": mode, **report(*data)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
