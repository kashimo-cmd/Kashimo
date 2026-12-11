"""Helpers shared by the K16 tools: config, Pi readings, and the check that the controller is stopped."""
from __future__ import annotations

import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import constants as C  # noqa: E402
from pi.controller.main import load_config  # noqa: E402,F401


def port_open(port: int) -> bool:
    with socket.socket() as sk:
        sk.settimeout(0.5)
        return sk.connect_ex(("127.0.0.1", port)) == 0


def need_pins_free(cfg: dict) -> None:
    """The controller owns the GPIO and I2C. Two programs must never drive the motors."""
    port = cfg.get("ws_port") or C.WS_PORT
    if port_open(port):
        raise SystemExit(f"something answers on port {port} (the controller?). "
                         "Stop it first: sudo systemctl stop kashimo-controller")


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text()
    except OSError:
        return None


def cpu_temp() -> float | None:
    raw = read_text("/sys/class/thermal/thermal_zone0/temp")
    return int(raw) / 1000.0 if raw else None


def rss_mb() -> float | None:
    """Memory of this process. Linux only."""
    for line in (read_text("/proc/self/status") or "").splitlines():
        if line.startswith("VmRSS:"):
            return round(int(line.split()[1]) / 1024.0, 1)
    return None


def throttled() -> str | None:
    """`vcgencmd get_throttled` value such as 0x0, None off the Pi."""
    try:
        out = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return out.strip().partition("=")[2] or None
