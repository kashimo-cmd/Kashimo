"""Finds the gpiochip of the Pi 5 pin header (the RP1 chip). Its number depends on the kernel: 0, 4 or 15."""
from __future__ import annotations

import os

RP1_LINES = 54  # GPIO0-GPIO53 of the RP1


def find_rp1_chip(lgpio=None, limit: int = 32) -> int | None:
    """Chip number of the header GPIO, or None when nothing looks like it (then gpiozero picks its default).

    KASHIMO_GPIOCHIP overrides the search. Needs lgpio (Pi only), passed in so a PC can test it.
    """
    forced = os.environ.get("KASHIMO_GPIOCHIP", "").strip()
    if forced:
        return int(forced)
    if lgpio is None:
        import lgpio  # CHECK ON PI
    for number in range(limit):
        try:
            handle = lgpio.gpiochip_open(number)
        except Exception:  # chip not present
            continue
        try:
            info = lgpio.gpio_get_chip_info(handle)  # [status, lines, name, label]
            if isinstance(info, (list, tuple)) and len(info) >= 4 and info[0] >= 0:
                if "rp1" in str(info[3]).lower() or int(info[1]) == RP1_LINES:
                    return number
        except Exception:
            pass
        finally:
            try:
                lgpio.gpiochip_close(handle)
            except Exception:
                pass
    return None
