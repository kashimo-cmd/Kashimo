"""Drives about 5 m straight, asks for the tape-measured distance and writes odo.cal_factor.

THE ROBOT MOVES. Clear floor, a person next to the power switch, controller service stopped.
Run on the Pi: HW_MODE=pi python tools/calib_encoders.py      (Ctrl+C stops the motors)
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pi.controller.hw import HW  # noqa: E402
from tools import pitools  # noqa: E402

TICK_S = 0.05
STOP_CM = 30
NO_COUNT_S = 2.0
MAX_S = 60.0


def drive(hw, target_m: float, m_per_count: float, pwm: float, sleep=time.sleep) -> dict:
    """Drives until the mean of both encoders reaches target_m. Motors are off on every way out."""
    start = hw.encoder_counts()
    ticks, why = 0, "target reached"
    done = [0.0, 0.0]
    try:
        hw.motors_enable(True)
        while True:
            front = hw.pulse("front")
            if front is not None and front < STOP_CM:
                why = f"obstacle at {front:.0f} cm"
                break
            hw.motors(pwm, pwm)
            sleep(TICK_S)
            ticks += 1
            if hw.mode == "mock":  # the mock tracks turn with the PWM, about 0.2 m/s at full command
                hw.sim_encoders(*([max(round(0.2 * TICK_S / m_per_count), 1)] * 2))
            done = [(now - was) * m_per_count for now, was in zip(hw.encoder_counts(), start)]
            if sum(done) / 2 >= target_m:
                break
            if ticks * TICK_S >= NO_COUNT_S and min(done) <= 0:
                why = "an encoder does not count (check wiring)"
                break
            if ticks * TICK_S >= MAX_S:
                why = "time limit"
                break
    finally:
        hw.motors(0.0, 0.0)
        hw.motors_enable(False)
    return {"why": why, "left_m": done[0], "right_m": done[1], "seconds": ticks * TICK_S}


def new_factor(old: float, counted_m: float, measured_m: float) -> float:
    if counted_m <= 0 or measured_m <= 0:
        raise ValueError("distances must be above 0")
    return round(old * measured_m / counted_m, 4)


def write_factor(path: Path, value: float) -> None:
    """Changes only the cal_factor line, so comments and layout stay."""
    text, n = re.subn(r"(?m)^(\s*cal_factor:\s*)[^\s#]+", rf"\g<1>{value}", path.read_text(encoding="utf-8"))
    if n != 1:
        raise ValueError(f"{path}: expected one cal_factor line, found {n}")
    path.write_text(text, encoding="utf-8")


def main(argv=None, ask=input, sleep=time.sleep) -> int:
    ap = argparse.ArgumentParser(description="Encoder calibration")
    ap.add_argument("--config", default=str(pitools.ROOT / "config" / "config.yaml"))
    ap.add_argument("--distance", type=float, default=5.0)
    ap.add_argument("--pwm", type=float, help="default drive.pwm_at_speed")
    a = ap.parse_args(argv)
    cfg = pitools.load_config(a.config)
    odo = cfg["odo"]
    pwm = a.pwm if a.pwm is not None else float(cfg["drive"]["pwm_at_speed"])
    if not 0 < pwm <= 1:
        raise SystemExit("--pwm must be above 0 and at most 1")
    mode = os.environ.get("HW_MODE") or cfg.get("hw_mode")
    if mode == "pi":
        pitools.need_pins_free(cfg)
        if ask(f"The robot will drive {a.distance} m forward. Type GO: ").strip() != "GO":
            print("cancelled")
            return 1
    else:
        print("MOCK mode: nothing moves and config is not changed")
    m_per_count = odo["track_circumference_m"] / odo["counts_per_rev"] * odo["cal_factor"]
    with HW(mode) as hw:
        result = drive(hw, a.distance, m_per_count, pwm, sleep)
    counted = (result["left_m"] + result["right_m"]) / 2
    print(f"{result['why']}: left {result['left_m']:.2f} m, right {result['right_m']:.2f} m, "
          f"{result['seconds']:.1f} s at pwm {pwm}")
    if result["why"] != "target reached":
        return 1
    if mode != "pi":
        return 0
    measured = float(ask("Distance measured with a tape, in metres: ").strip().replace(",", "."))
    factor = new_factor(odo["cal_factor"], counted, measured)
    print(f"speed {measured / result['seconds']:.2f} m/s (includes the start). New cal_factor {factor}")
    if ask("Write it to the config? [y/N] ").strip().lower() == "y":
        write_factor(Path(a.config), factor)
        print(f"written to {a.config}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit("stopped")
