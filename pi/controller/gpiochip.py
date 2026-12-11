"""Finds the gpiochip of the Pi 5 pin header (the RP1 chip). Its number depends on the kernel: 0, 4 or 15."""
from __future__ import annotations

import os
import sys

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


def make_factory(base, chip: int, lgpio=None):
    """K19: a gpiozero LGPIOFactory that really opens `chip`.

    gpiozero 2.0.1 accepts chip=... but overwrites it (0, or 4 on a Pi 5 that has /dev/gpiochip4).
    First try the normal call. If it fails, or opens another chip, build a subclass that opens the right one.
    """
    try:
        f = base(chip=chip)
    except Exception:
        pass
    else:
        if getattr(f, "_chip", chip) == chip:
            return f
        try:
            f.close()
        except Exception:
            pass
    if lgpio is None:
        import lgpio  # CHECK ON PI
    module = sys.modules[base.__module__]

    class ChipFactory(base):
        def __init__(self):
            super(base, self).__init__()  # skip the broken base __init__, keep its parents
            self._handle = lgpio.gpiochip_open(chip)
            self._chip = chip
            self.pin_class = module.LGPIOPin

    return ChipFactory()
