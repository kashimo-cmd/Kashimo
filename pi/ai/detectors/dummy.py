"""TEST detector: the score is the brightness change between two frames. It finds no defects."""
from __future__ import annotations

import cv2
import numpy as np

from pi.ai.detectors.base import Detector

GAIN = 4.0


class DummyDetector(Detector):
    name = "dummy"
    threshold = 0.2

    def __init__(self):
        self._prev = None

    def load(self, model_dir: str) -> None:
        self._prev = None

    def score(self, frame_bgr: np.ndarray) -> tuple[float, np.ndarray]:
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(gray, (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        diff = np.zeros_like(small) if self._prev is None else np.abs(small - self._prev)
        self._prev = small
        return min(float(diff.mean()) * GAIN, 1.0), np.clip(diff * GAIN, 0.0, 1.0)
