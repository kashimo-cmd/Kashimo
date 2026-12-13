"""K22 checks: hardware PWM servo against a fake sysfs folder (no real pins)."""
import os

import pytest

from pi.controller import hwpwm as W


class Runner:
    def __init__(self):
        self.calls = []

    def __call__(self, cmd, **kw):
        self.calls.append(cmd)


@pytest.fixture
def sysfs(tmp_path):
    real = tmp_path / "devices" / "platform" / "axi" / "1f00098000.pwm" / "pwm" / "pwmchip0"
    real.mkdir(parents=True)
    root = tmp_path / "class" / "pwm"
    root.mkdir(parents=True)
    os.symlink(real, root / "pwmchip0")
    (real / "export").write_text("")
    for ch in (0, 1, 3):  # the kernel makes pwmN after the export; the test makes it at once
        d = real / f"pwm{ch}"
        d.mkdir()
        for f in ("period", "duty_cycle", "enable"):
            (d / f).write_text("0")
    return root, real


def read(real, ch, name):
    return (real / f"pwm{ch}" / name).read_text()


def test_finds_rp1_chip_and_ignores_others(sysfs, tmp_path):
    root, _ = sysfs
    assert W.find_chip(str(root)).endswith("pwmchip0")
    assert W.find_chip(str(tmp_path / "nothing")) is None


def test_angle_to_duty():
    assert W.HwServo.duty_ns(0) == 500_000
    assert W.HwServo.duty_ns(90) == 1_500_000
    assert W.HwServo.duty_ns(180) == 2_500_000
    assert W.HwServo.duty_ns(-30) == 500_000 and W.HwServo.duty_ns(999) == 2_500_000


def test_sets_period_mux_and_waits_for_first_angle(sysfs):
    root, real = sysfs
    run = Runner()
    s = W.HwServo(12, str(root), run)
    assert read(real, 0, "period") == "20000000" and read(real, 0, "enable") == "0"
    assert run.calls == [["pinctrl", "set", "12", "a0"]] and s.angle is None
    s.angle = 90
    assert read(real, 0, "duty_cycle") == "1500000" and read(real, 0, "enable") == "1" and s.angle == 90.0
    s.angle = 0
    assert read(real, 0, "duty_cycle") == "500000"


def test_tilt_uses_channel_1(sysfs):
    root, real = sysfs
    s = W.HwServo(13, str(root), Runner())
    s.angle = 180
    assert read(real, 1, "duty_cycle") == "2500000" and read(real, 0, "enable") == "0"


def test_close_disables_and_releases_pin(sysfs):
    root, real = sysfs
    run = Runner()
    s = W.HwServo(12, str(root), run)
    s.angle = 90
    s.close()
    assert read(real, 0, "enable") == "0" and run.calls[-1] == ["pinctrl", "set", "12", "op", "dl"]


def test_bad_pin_and_missing_chip(sysfs, tmp_path):
    root, _ = sysfs
    with pytest.raises(ValueError):
        W.HwServo(18, str(root), Runner())
    with pytest.raises(OSError):
        W.HwServo(12, str(tmp_path / "nothing"), Runner())


def test_rod_servo_gpio19_uses_channel_3_and_alt_a3(sysfs):
    root, real = sysfs
    run = Runner()
    s = W.HwServo(19, str(root), run)
    s.angle = 90
    assert run.calls == [["pinctrl", "set", "19", "a3"]]
    assert read(real, 3, "duty_cycle") == "1500000" and read(real, 3, "enable") == "1"
    assert read(real, 0, "enable") == "0"
