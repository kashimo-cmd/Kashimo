"""K16 tools on a PC: mock hardware, synthetic data, a real mock controller for the latency test."""
import csv
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("cv2")

from pi.controller.hw import HW  # noqa: E402
from tools import bench_detector, calib_encoders, calib_imu, latency_test, pitools, record_normal  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NO_SLEEP = lambda _s: None  # noqa: E731


def test_bench_prints_one_json_line(capsys):
    assert bench_detector.main(["--detector", "dummy", "--runs", "5"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    out = json.loads(lines[0])
    assert len(lines) == 1 and out["runs"] == 5 and out["ms_p95"] >= 0 and "throttled" in out


def test_bench_says_why_without_a_model(tmp_path, capsys):
    assert bench_detector.main(["--detector", "onnx", "--model-dir", str(tmp_path)]) == 1
    assert "detector not loaded" in capsys.readouterr().err


def test_record_writes_frames_and_csv(tmp_path):
    n = record_normal.record(tmp_path, None, 2, "http://127.0.0.1:1/internal/state", sleep=NO_SLEEP)
    rows = list(csv.DictReader((tmp_path / "frames.csv").open()))
    assert n == 4 and len(rows) == 4 and rows[0]["file"] == "000001.jpg" and rows[0]["pan"] == ""
    assert (tmp_path / "000004.jpg").stat().st_size > 0


def test_record_says_why_without_a_camera(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("KASHIMO_FRAMES", str(tmp_path / "none.jpg"))
    assert record_normal.main(["--seconds", "1"]) == 1
    assert "no camera frame" in capsys.readouterr().err


def test_encoder_drive_stops_the_motors_at_the_target():
    hw = HW("mock")
    out = calib_encoders.drive(hw, 1.0, 0.0075, 0.5, sleep=NO_SLEEP)
    assert out["why"] == "target reached" and out["left_m"] >= 1.0
    assert hw.motor_out == (0.0, 0.0) and not hw.enabled


def test_encoder_drive_stops_for_an_obstacle():
    hw = HW("mock")
    hw.sim["pulse"]["front"] = 10.0
    out = calib_encoders.drive(hw, 1.0, 0.0075, 0.5, sleep=NO_SLEEP)
    assert out["why"].startswith("obstacle") and out["left_m"] == 0 and not hw.enabled


def test_encoder_drive_stops_when_nothing_counts():
    hw = HW("mock")
    hw.sim_encoders = lambda *a: None
    out = calib_encoders.drive(hw, 1.0, 0.0075, 0.5, sleep=NO_SLEEP)
    assert "does not count" in out["why"] and out["seconds"] == pytest.approx(2.0) and not hw.enabled


def test_cal_factor_is_computed_and_only_that_line_changes(tmp_path):
    assert calib_encoders.new_factor(1.0, 5.0, 4.5) == 0.9
    path = tmp_path / "config.yaml"
    path.write_text("odo:\n  counts_per_rev: 20\n  cal_factor: 1.0  # note\n", encoding="utf-8")
    calib_encoders.write_factor(path, 0.9)
    assert path.read_text(encoding="utf-8") == "odo:\n  counts_per_rev: 20\n  cal_factor: 0.9  # note\n"


def test_mock_calibration_leaves_the_config_alone(monkeypatch):
    monkeypatch.setenv("HW_MODE", "mock")
    before = (ROOT / "config" / "config.yaml").read_bytes()
    assert calib_encoders.main(["--distance", "0.5"], sleep=NO_SLEEP) == 0
    assert (ROOT / "config" / "config.yaml").read_bytes() == before


def test_imu_report_finds_a_known_drift():
    times = np.arange(0, 63.01, 0.01)
    samples = np.zeros((len(times), 6))
    samples[:, 2] = 1.0
    samples[:, 5] = np.where(times <= 3.0, 0.5, 0.6)  # 0.1 deg/s more than the boot bias = 6 deg/min
    out = calib_imu.report(times, samples)
    assert out["bias_dps"] == 0.5 and out["drift_deg_per_min"] == pytest.approx(6.0, abs=0.01)
    assert out["z_axis_up"] and not out["within_target"]


def test_tools_refuse_while_the_controller_port_is_busy():
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0))
        sk.listen()
        with pytest.raises(SystemExit, match="Stop it first"):
            pitools.need_pins_free({"ws_port": sk.getsockname()[1]})


@pytest.mark.parametrize("name", ["bench_detector", "record_normal", "calib_encoders", "calib_imu", "latency_test"])
def test_every_tool_starts_as_a_script(name):
    done = subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), "--help"],
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr


def test_latency_against_a_mock_controller(tmp_path, capsys):
    pytest.importorskip("aiohttp")
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0))
        port = sk.getsockname()[1]
    env = {**os.environ, "HW_MODE": "mock", "KASHIMO_ALERTS_DIR": str(tmp_path / "a")}
    proc = subprocess.Popen([sys.executable, "-m", "pi.controller.main", "--port", str(port),
                             "--db", str(tmp_path / "r.db")], cwd=ROOT, env=env)
    try:
        end = time.monotonic() + 20
        while not pitools.port_open(port) and time.monotonic() < end:
            time.sleep(0.1)
        assert latency_test.main(["--url", f"ws://127.0.0.1:{port}/ws", "--count", "5"]) == 0
    finally:
        proc.terminate()
        proc.wait(timeout=10)
    out = json.loads(capsys.readouterr().out)
    assert out["count"] == 5 and 0 < out["rtt_ms_avg"] < 1000 and 300 < out["link_lost_after_ms"] < 1500
