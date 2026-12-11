"""K17: verify.py on a PC and with forced results; deploy_check.sh syntax."""
import shutil
import socket
import subprocess
from pathlib import Path

import pytest

from tools import verify

ROOT = Path(__file__).resolve().parent.parent


def test_on_a_pc_pi_checks_are_skipped():
    rows = {name: status for name, status, _ in verify.collect(False)}
    assert rows["services"] == rows["camera"] == rows["IMU (I2C)"] == "SKIP"
    assert rows["disk space"] in ("PASS", "FAIL") and len(rows) == len(verify.CHECKS)


def test_exit_code_follows_fail(monkeypatch, capsys):
    monkeypatch.setattr(verify, "collect", lambda _pi: [("a", "PASS", ""), ("b", "WARN", "")])
    assert verify.main([]) == 0
    monkeypatch.setattr(verify, "collect", lambda _pi: [("a", "FAIL", "why")])
    assert verify.main([]) == 1
    assert "why" in capsys.readouterr().out


def test_a_crashing_check_becomes_fail():
    def boom():
        raise RuntimeError("broken")

    assert verify.collect(True, (("x", boom, True),))[0][1] == "FAIL"


def test_open_and_closed_ports():
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0))
        sk.listen()
        port = sk.getsockname()[1]
        assert verify.check_ports({"a": port})[0] == "PASS"
    assert verify.check_ports({"a": port})[0] == "FAIL"


def test_frame_check(tmp_path):
    frame = tmp_path / "latest.jpg"
    assert verify.check_frame(str(frame))[0] == "FAIL"
    frame.write_bytes(b"x")
    assert verify.check_frame(str(frame))[0] == "PASS"


def test_model_check(tmp_path):
    pytest.importorskip("cv2")
    config = tmp_path / "config.yaml"
    config.write_text(f"ai:\n  detector: dummy\n  model_dir: '{(tmp_path / 'm').as_posix()}'\n", encoding="utf-8")
    assert verify.check_model(config)[0] == "WARN"
    config.write_text(f"ai:\n  detector: onnx\n  model_dir: '{(tmp_path / 'm').as_posix()}'\n", encoding="utf-8")
    assert verify.check_model(config)[0] == "FAIL"


@pytest.mark.parametrize("output,status", [("PSU_MAX_CURRENT=5000", "PASS"), ("", "WARN"), ("throttled=0x1", "FAIL")])
def test_power_check(monkeypatch, output, status):
    monkeypatch.setattr(verify, "run", lambda *cmd: output if "throttled" in output or "config" in cmd[1] else "")
    assert verify.check_power()[0] == status


def test_deploy_check_syntax_and_line_endings():
    script = ROOT / "tools" / "deploy_check.sh"
    assert b"\r\n" not in script.read_bytes()
    if not shutil.which("bash") or subprocess.run(["bash", "-c", "true"], capture_output=True).returncode:
        pytest.skip("no working bash")
    assert subprocess.run(["bash", "-n", "tools/deploy_check.sh"], cwd=ROOT).returncode == 0
