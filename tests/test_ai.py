"""K11: rules, dummy, ONNX loader and worker. ONNX tests need onnx and onnxruntime."""
import json
import os

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from common import protocol as P  # noqa: E402
from pi.ai import worker as W  # noqa: E402
from pi.ai.detectors import base  # noqa: E402
from pi.ai.rules import Alerter, Gate  # noqa: E402

STILL = {"pan": 90, "tilt": 90, "led": True, "rod": "UPRIGHT", "moving": False, "head_moving": False,
         "s": 1.0, "slab": 2}


def picture(value):
    return np.full((720, 1280, 3), value, np.uint8)


@pytest.mark.parametrize("change,status", [
    ({"led": False}, "PAUSED_LED"), ({"moving": True}, "PAUSED_MOTION"), ({"head_moving": True}, "PAUSED_MOTION"),
    ({"rod": "FOLDED"}, "PAUSED_MOTION"), ({"rod": "LIFTING"}, "PAUSED_MOTION")])
def test_gate_pauses(change, status):
    assert Gate().check({**STILL, **change}, 10.0) == status


def test_gate_waits_to_settle_after_a_movement():
    gate = Gate()
    assert gate.check(STILL, 10.0) is None
    assert gate.check({**STILL, "pan": 95}, 11.0) == "PAUSED_MOTION"
    assert gate.check({**STILL, "pan": 95}, 11.3) == "PAUSED_MOTION"
    assert gate.check({**STILL, "pan": 95}, 11.5) is None


def test_alert_needs_three_in_a_row_then_cools_down():
    a = Alerter(3, 5)
    assert [a.update(s, 0.5, t) for t, s in enumerate([0.9, 0.9, 0.1, 0.9, 0.9, 0.9])] == [False] * 5 + [True]
    assert not any(a.update(0.9, 0.5, t) for t in (6, 7, 8, 9))
    assert [a.update(0.9, 0.5, t) for t in (11, 12, 13)] == [False, False, True]


def test_score_equal_to_threshold_does_not_alert():
    assert not Alerter(1, 0).update(0.5, 0.5, 0)


def test_dummy_scores_brightness_change():
    det = base.make("dummy", "unused")
    assert det.score(picture(0))[0] == 0.0
    score, heat = det.score(picture(200))
    assert score > det.threshold and heat.dtype == np.float32 and 0 <= heat.min() and heat.max() <= 1
    assert det.score(picture(200))[0] == 0.0


def test_unknown_detector_and_missing_model_raise(tmp_path):
    with pytest.raises(ValueError):
        base.make("yolo", str(tmp_path))
    pytest.importorskip("onnxruntime")
    with pytest.raises(OSError):
        base.make("onnx", str(tmp_path))


class Controller:
    """Stands in for the HTTP calls to the controller."""

    def __init__(self):
        self.state, self.statuses, self.events = dict(STILL), [], []

    def __call__(self, url, body=None):
        if url.endswith("/internal/state"):
            return self.state
        (self.statuses if url.endswith("ai_status") else self.events).append(body)
        return {}


def run(tmp_path, det, values):
    ctl, clock = Controller(), [1000.0]
    frames = tmp_path / "latest.jpg"
    worker = W.Worker(det, {"consecutive": 3, "cooldown_s": 5}, "http://x", frames, tmp_path / "alerts",
                      call=ctl, clock=lambda: clock[0])
    for value in values:
        clock[0] += 0.5
        cv2.imwrite(str(frames), picture(value))
        os.utime(frames, (clock[0], clock[0]))
        worker.step()
    return worker, ctl


def test_worker_saves_files_and_posts_a_valid_alert(tmp_path):
    _, ctl = run(tmp_path, base.make("dummy", "x"), [0, 200, 0, 200])
    assert [s["ai"] for s in ctl.statuses] == ["DUMMY"] * 4
    assert len(ctl.events) == 1
    data = ctl.events[0]["data"]
    assert data["frame"] == "/alerts/000001.jpg" and data["heat"] == "/alerts/000001_heat.jpg"
    assert (tmp_path / "alerts" / "000001.jpg").stat().st_size > 0
    P.encode(P.Event(seq=1, ts=0.0, id=1, kind="ALERT_DEFECT", s=0, x=0, y=0, slab=0, pan=0, tilt=0, data=data))


def test_old_alert_files_are_not_overwritten(tmp_path):
    first = W.save_alert(tmp_path, picture(0), np.zeros((4, 4), np.float32))
    second = W.save_alert(tmp_path, picture(0), np.zeros((4, 4), np.float32))
    assert first != second and len(list(tmp_path.iterdir())) == 4


def test_worker_without_model_reports_no_model_and_never_alerts(tmp_path):
    _, ctl = run(tmp_path, None, [0, 200, 0, 200])
    assert [s["ai"] for s in ctl.statuses] == ["NO_MODEL"] * 4 and ctl.events == []


def test_worker_skips_stale_and_repeated_frames(tmp_path):
    worker, ctl = run(tmp_path, base.make("dummy", "x"), [10])
    seen = worker._seen
    worker.clock = lambda: seen + 10
    worker.step()
    assert worker._seen == seen and len(ctl.statuses) == 2


def test_onnx_anomaly_model(tmp_path):
    pytest.importorskip("onnx")
    pytest.importorskip("onnxruntime")
    from tools.make_dummy_onnx import build

    det = base.make("onnx", str(build(tmp_path / "m")))
    low, heat = det.score(picture(0))
    high, _ = det.score(picture(255))
    assert low == 0.0 and high == pytest.approx(1.0, abs=1e-3)
    assert heat.shape == (720, 1280) and heat.dtype == np.float32
    assert det.name == "dummy-onnx" and det.threshold == 0.5


def test_onnx_classifier(tmp_path):
    pytest.importorskip("onnxruntime")
    onnx = pytest.importorskip("onnx")
    h, t = onnx.helper, onnx.TensorProto.FLOAT
    graph = h.make_graph(  # logits = channel means (R, G, B)
        [h.make_node("ReduceMean", ["x"], ["y"], axes=[2, 3], keepdims=0)], "c",
        [h.make_tensor_value_info("x", t, [1, 3, 32, 32])], [h.make_tensor_value_info("y", t, [1, 3])])
    onnx.save(h.make_model(graph, opset_imports=[h.make_opsetid("", 13)], ir_version=8), str(tmp_path / "model.onnx"))
    cfg = {"name": "toy", "input_size": [32, 32], "mean": [0, 0, 0], "std": [0.1, 0.1, 0.1],
           "roi": [0, 0, 1280, 720], "threshold": 0.7, "score_scale": 1.0, "classes": ["red", "green", "blue"]}
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    det = base.make("onnx", str(tmp_path))
    frame = picture(0)
    frame[:, :640, 2] = 255  # red left half (BGR)
    score, heat = det.score(frame)
    assert det.last_class == "red" and score > 0.9
    hot = det.explain(frame, heat)
    assert hot.shape == (720, 1280) and hot[:, :300].mean() > hot[:, 980:].mean()
    cfg["classes"] = ["a", "b"]
    (tmp_path / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(ValueError):
        base.make("onnx", str(tmp_path))


def test_image_check_prints_a_result(capsys):
    assert W.main(["--detector", "dummy", "--image", "blank"]) == 0
    assert json.loads(capsys.readouterr().out)["detector"] == "dummy"
