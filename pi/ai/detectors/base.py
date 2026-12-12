"""Detector contract of design 4.7, and the factory the worker and tools use."""
from __future__ import annotations

import numpy as np

NAMES = ("dummy", "onnx")


class Detector:
    name = "base"
    threshold = 0.5
    last_class = ""  # classifier detectors set this in score()
    last_box = None  # [x, y, w, h] as fractions of the frame, set by explain() when it can

    def load(self, model_dir: str) -> None:
        raise NotImplementedError

    def score(self, frame_bgr: np.ndarray) -> tuple[float, np.ndarray]:
        raise NotImplementedError

    def explain(self, frame_bgr: np.ndarray, heat: np.ndarray) -> np.ndarray:
        """Heatmap to save with an alert. Called only when an alert fires."""
        return heat


def make(name: str, model_dir: str, threads: int = 2) -> Detector:
    """Loaded detector. Raises on an unknown name or a bad model folder; there is no fallback to the dummy."""
    if name == "dummy":
        from pi.ai.detectors.dummy import DummyDetector
        det = DummyDetector()
    elif name == "onnx":
        from pi.ai.detectors.onnx_det import OnnxDetector
        det = OnnxDetector(threads)
    else:
        raise ValueError(f"ai.detector: expected one of {'|'.join(NAMES)}, got {name!r}")
    det.load(model_dir)
    return det
