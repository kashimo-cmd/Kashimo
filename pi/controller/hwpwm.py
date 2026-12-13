"""K22/K23: hardware PWM servo on Pi 5 GPIO 12 (channel 0), 13 (channel 1) and 19 (channel 3), through sysfs.
No extra package.

Software PWM (gpiozero on lgpio) jitters when the CPU is busy. The RP1 PWM block makes the pulses in hardware.
Same interface as gpiozero AngularServo for what hw.py uses: `.angle = deg` and `.close()`.
"""
from __future__ import annotations

import os
import subprocess
import time

ROOT = "/sys/class/pwm"
RP1_PWM = "1f00098000"  # the RP1 PWM block, see /sys/class/pwm/pwmchipN -> ...1f00098000.pwm
CHANNEL = {12: 0, 13: 1, 19: 3}  # BCM pin -> PWM channel
ALT = {12: "a0", 13: "a0", 19: "a3"}  # pinctrl function: PWM0_CHAN0 / PWM0_CHAN1 / PWM0_CHAN3 (19: CHECK ON PI)
PERIOD_NS = 20_000_000  # 50 Hz
MIN_NS, MAX_NS = 500_000, 2_500_000  # 0.5-2.5 ms for 0-180 deg, as the gpiozero setup in hw.py


def find_chip(root: str = ROOT) -> str | None:
    """Folder of the RP1 PWM chip (KASHIMO_PWMCHIP=<number> overrides), or None."""
    forced = os.environ.get("KASHIMO_PWMCHIP", "").strip()
    if forced:
        return os.path.join(root, f"pwmchip{int(forced)}")
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return None
    for name in names:
        if name.startswith("pwmchip") and RP1_PWM in os.path.realpath(os.path.join(root, name)):
            return os.path.join(root, name)
    return None


def _write(path: str, value) -> None:
    with open(path, "w", encoding="ascii") as f:
        f.write(str(value))


class HwServo:
    """One servo on a hardware PWM pin. Nothing is sent until the first angle (like initial_angle=None)."""

    def __init__(self, pin: int, root: str = ROOT, run=subprocess.run, wait_s: float = 1.0):
        if pin not in CHANNEL:
            raise ValueError(f"no hardware PWM on GPIO {pin}")
        chip = find_chip(root)
        if chip is None:
            raise OSError("RP1 PWM chip not found")
        self.pin, self._run, self._on = pin, run, False
        self._dir = os.path.join(chip, f"pwm{CHANNEL[pin]}")
        if not os.path.isdir(self._dir):
            _write(os.path.join(chip, "export"), CHANNEL[pin])
        end = time.monotonic() + wait_s
        while not os.access(os.path.join(self._dir, "enable"), os.W_OK):  # udev sets the rights a moment later
            if time.monotonic() > end:
                raise OSError(f"{self._dir} is not writable")
            time.sleep(0.02)
        _write(os.path.join(self._dir, "period"), PERIOD_NS)
        _write(os.path.join(self._dir, "duty_cycle"), MIN_NS)
        run(["pinctrl", "set", str(pin), ALT[pin]], check=True, capture_output=True)  # pin to PWM function

    @staticmethod
    def duty_ns(angle: float) -> int:
        a = max(0.0, min(180.0, float(angle)))
        return int(MIN_NS + a / 180.0 * (MAX_NS - MIN_NS))

    @property
    def angle(self):
        return getattr(self, "_angle", None)

    @angle.setter
    def angle(self, value: float) -> None:
        _write(os.path.join(self._dir, "duty_cycle"), self.duty_ns(value))
        self._angle = float(value)
        if not self._on:
            _write(os.path.join(self._dir, "enable"), 1)
            self._on = True

    def close(self) -> None:
        if self._on:
            _write(os.path.join(self._dir, "enable"), 0)
            self._on = False
        try:
            self._run(["pinctrl", "set", str(self.pin), "op", "dl"], check=False, capture_output=True)
        except Exception:
            pass
