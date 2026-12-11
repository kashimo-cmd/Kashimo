"""Health check of a Kashimo Pi (design K17). Prints PASS / WARN / FAIL / SKIP; exit code 1 on any FAIL.

Run on the Pi: python3 tools/verify.py      (uses venv/ by itself)
On a PC the Pi-only checks are SKIP.
"""
from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SERVICES = ("kashimo-mediamtx", "kashimo-video", "kashimo-controller", "kashimo-ai")
PORTS = {"controller": 8765, "video RTSP": 8554, "video WebRTC": 8889}
FRAME = "/run/kashimo/frames/latest.jpg"
MIN_FREE = 0.20


def is_pi() -> bool:
    try:
        return "Raspberry Pi" in Path("/proc/device-tree/model").read_text()
    except OSError:
        return False


def run(*cmd: str) -> str:
    """Output of a command, empty when it is missing or fails."""
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip()


def check_python():
    ok = sys.version_info[:2] == (3, 11)
    return "PASS" if ok else "FAIL", f"{sys.version_info[0]}.{sys.version_info[1]} (need 3.11)"


def check_services():
    down = [s for s in SERVICES if run("systemctl", "is-active", s) != "active"]
    return ("FAIL", "not active: " + ", ".join(down)) if down else ("PASS", "all 4 active")


def check_camera():
    found = sorted(Path("/dev/v4l/by-id").glob("*video-index0"))
    return ("PASS", found[0].name) if found else ("FAIL", "no USB camera under /dev/v4l/by-id")


def check_frame(path: str = FRAME):
    try:
        age = time.time() - Path(path).stat().st_mtime
    except OSError:
        return "FAIL", "no frame: is kashimo-video running?"
    return ("PASS" if age < 5 else "FAIL"), f"last frame {age:.1f} s old"


def check_gpiochip():
    try:
        from pi.controller.gpiochip import find_rp1_chip

        chip = find_rp1_chip()
    except Exception as exc:
        return "FAIL", f"cannot look for the GPIO chip ({exc})"
    return ("PASS", f"header GPIO is gpiochip{chip}") if chip is not None else ("FAIL", "no RP1 gpiochip found")


def check_i2c():
    try:
        from smbus2 import SMBus

        with SMBus(1) as bus:
            who = bus.read_byte_data(0x68, 0x75)
    except (ImportError, OSError) as exc:
        return "FAIL", f"MPU6050 not answering at 0x68 ({exc})"
    return "PASS", f"answers at 0x68, WHO_AM_I 0x{who:02x}"


def check_gpio():
    missing = []
    for name in ("gpiozero", "lgpio", "smbus2"):
        try:
            __import__(name)
        except ImportError:
            missing.append(name)
    return ("FAIL", "missing: " + ", ".join(missing)) if missing else ("PASS", "gpiozero, lgpio, smbus2")


def check_disk(path: Path = ROOT):
    use = shutil.disk_usage(path)
    free = use.free / use.total
    return ("PASS" if free >= MIN_FREE else "FAIL"), f"{free:.0%} free, {use.free / 1e9:.1f} GB (need 20%)"


def check_model(config: Path | None = None):
    try:
        import yaml
        from pi.ai.detectors import base

        cfg = yaml.safe_load((config or ROOT / "config" / "config.yaml").read_text(encoding="utf-8"))
        ai = cfg.get("ai") or {}
        folder = Path(ai.get("model_dir", "model"))
        folder = folder if folder.is_absolute() else ROOT / folder
        name = ai.get("detector", "dummy")
        base.make(name, str(folder))
        if name == "dummy" and (folder / "model.onnx").exists():
            base.make("onnx", str(folder))
            return "PASS", "dummy selected; the ONNX model in model/ also loads"
    except Exception as exc:
        return "FAIL", f"detector does not load: {exc}"
    if name == "dummy":
        return "WARN", "dummy selected, no real model installed"
    return "PASS", f"{name} loads"


def check_ports(ports: dict | None = None):
    closed = []
    for label, port in (ports or PORTS).items():
        with socket.socket() as sk:
            sk.settimeout(0.5)
            if sk.connect_ex(("127.0.0.1", port)) != 0:
                closed.append(f"{label} {port}")
    return ("FAIL", "closed: " + ", ".join(closed)) if closed else ("PASS", "8765, 8554, 8889 open")


def check_time():
    synced = run("timedatectl", "show", "-p", "NTPSynchronized", "--value") == "yes"
    return ("PASS", "clock synchronised") if synced else ("FAIL", "clock not synchronised (internet or NTP)")


def check_power():
    """The official 5 A USB-C supply is detected by itself; other supplies need the EEPROM setting."""
    text = run("vcgencmd", "bootloader_config")
    flags = run("vcgencmd", "get_throttled").partition("=")[2]
    if flags and int(flags, 16) & 0x1:
        return "FAIL", f"under-voltage now (throttled={flags})"
    if "PSU_MAX_CURRENT=5000" in text.replace(" ", ""):
        return "PASS", "PSU_MAX_CURRENT=5000"
    return "WARN", "PSU_MAX_CURRENT not set: fine with the official supply, needed with the buck converter"


# name, function, needs a Pi
CHECKS = (
    ("python", check_python, True), ("services", check_services, True), ("camera", check_camera, True),
    ("video frames", check_frame, True), ("GPIO chip", check_gpiochip, True), ("IMU (I2C)", check_i2c, True), ("GPIO libraries", check_gpio, True),
    ("disk space", check_disk, False), ("AI model", check_model, False), ("ports", check_ports, True),
    ("time sync", check_time, True), ("power", check_power, True),
)


def collect(on_pi: bool, checks=CHECKS) -> list[tuple[str, str, str]]:
    rows = []
    for name, func, pi_only in checks:
        if pi_only and not on_pi:
            rows.append((name, "SKIP", "Pi only"))
            continue
        try:
            status, note = func()
        except Exception as exc:  # one broken check must not hide the others
            status, note = "FAIL", f"check crashed: {exc}"
        rows.append((name, status, note))
    return rows


def main(argv=None) -> int:
    argparse.ArgumentParser(description="Kashimo health check").parse_args(argv)
    rows = collect(is_pi())
    for name, status, note in rows:
        print(f"{status:4}  {name:15} {note}")
    count = {s: sum(r[1] == s for r in rows) for s in ("PASS", "WARN", "FAIL", "SKIP")}
    print("  ".join(f"{k} {v}" for k, v in count.items()))
    return 1 if count["FAIL"] else 0


if __name__ == "__main__":
    venv = ROOT / "venv"
    if (venv / "bin" / "python").exists() and Path(sys.prefix) != venv:
        os.execv(str(venv / "bin" / "python"), [str(venv / "bin" / "python"), __file__, *sys.argv[1:]])
    raise SystemExit(main())
