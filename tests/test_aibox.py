"""K21: the alert box from the occlusion test, and its browser maths under Node."""
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from common import protocol as P
from pi.ai.detectors.onnx_det import OnnxDetector

ROOT = Path(__file__).resolve().parent.parent


def _detector(spot):
    """Classifier stub: class 0 is sure only while the pixels at `spot` (in the 60x60 input) are visible."""
    det = OnnxDetector()
    det.classes, det.roi, det.size = ["a", "b"], (0, 0, 120, 60), (60, 60)
    det.mean, det.std = np.zeros(3, np.float32), np.ones(3, np.float32)
    det._run = lambda x: np.array([8.0 * float(x[0, 0][spot].mean()), 0.0], np.float32)
    return det


def test_box_covers_the_part_the_model_needs():
    det = _detector((slice(10, 20), slice(40, 50)))  # tile row 1, column 4 of 6
    det.explain(np.full((60, 120, 3), 255, np.uint8), np.zeros((60, 120), np.float32))
    assert det.last_box == pytest.approx([4 / 6, 1 / 6, 1 / 6, 1 / 6], abs=1e-3)


def test_no_box_when_nothing_matters():
    det = _detector((slice(0, 60), slice(0, 60)))
    det._run = lambda x: np.array([3.0, 0.0], np.float32)
    det.last_box = [0, 0, 1, 1]
    det.explain(np.zeros((60, 120, 3), np.uint8), np.zeros((60, 120), np.float32))
    assert det.last_box is None


def test_alert_with_a_box_is_a_valid_message():
    data = {"score": 0.9, "frame": "/a.jpg", "heat": "/b.jpg", "detector": "x", "box": [0.1, 0.2, 0.3, 0.4]}
    ev = P.Event(seq=1, ts=1.0, id=1, kind="ALERT_DEFECT", s=0, x=0, y=0, slab=0, pan=90, tilt=90, data=data)
    assert P.decode(P.encode(ev)).data["box"] == [0.1, 0.2, 0.3, 0.4]


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_js():
    run = subprocess.run(["node", "--test", "tests/aibox.test.mjs"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stdout + run.stderr
