"""When to score a frame and when to alert (design 6.4)."""
from __future__ import annotations

SETTLE_S = 0.4  # T_SETTLE
POSE_KEYS = ("pan", "tilt", "s")


class Gate:
    """Skips frames while the LED is off or anything moves, and for SETTLE_S after a movement."""

    def __init__(self):
        self._pose, self.still_from = None, 0.0

    def check(self, state: dict, now: float) -> str | None:
        """None = score. Frames taken before still_from must not be used."""
        pose = tuple(state.get(k) for k in POSE_KEYS)
        moved = (state.get("moving") or state.get("head_moving") or state.get("rod") != "UPRIGHT"
                 or (self._pose is not None and pose != self._pose))
        self._pose = pose
        if moved:
            self.still_from = now + SETTLE_S
        if not state.get("led"):
            return "PAUSED_LED"
        return "PAUSED_MOTION" if moved or now < self.still_from else None


class Alerter:
    """`consecutive` frames above the threshold give one alert, then silence for cooldown_s."""

    def __init__(self, consecutive: int = 3, cooldown_s: float = 5.0):
        self.consecutive, self.cooldown_s = max(int(consecutive), 1), float(cooldown_s)
        self.count, self.quiet_until = 0, 0.0

    def reset(self) -> None:
        self.count = 0

    def update(self, score: float, threshold: float, now: float) -> bool:
        if now < self.quiet_until or score <= threshold:
            self.count = 0
            return False
        self.count += 1
        if self.count < self.consecutive:
            return False
        self.count, self.quiet_until = 0, now + self.cooldown_s
        return True
