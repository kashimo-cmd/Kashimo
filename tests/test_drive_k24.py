"""Tests for K24 drive: start kick and minimum PWM for ungeared motors. Off by default (K06 behaviour)."""
import pytest

from pi.controller.drive import Drive
from tests.test_drive import DT, FakeHW, run


def make(**kw):
    hw = FakeHW()
    kw.setdefault("pwm_at_speed", 0.2)
    return Drive(hw, **kw), hw


def approx(a, b):
    return abs(a - b) < 1e-9


def test_defaults_keep_the_k06_ramp():
    d, hw = make()
    run(d, 1, fwd=1)
    assert 0 < hw.out[0] < 0.2  # still ramping, no kick


def test_kick_then_cruise():
    d, hw = make(kick_pwm=0.5, kick_s=0.2)
    run(d, 1, fwd=1)
    assert hw.out == (0.5, 0.5)  # first tick: kick
    run(d, 3, fwd=1)
    assert hw.out == (0.5, 0.5)  # 4 ticks = 0.2 s of kick
    run(d, 1, fwd=1)
    assert hw.out == (0.2, 0.2)  # then the cruise PWM at once, no ramp from zero


def test_kick_backward_is_negative():
    d, hw = make(kick_pwm=0.5)
    run(d, 1, fwd=-1)
    assert hw.out == (-0.5, -0.5)


def test_kick_never_lowers_a_higher_target():
    d, hw = make(pwm_at_speed=0.8, kick_pwm=0.5)
    run(d, 1, fwd=1)
    assert hw.out == (0.8, 0.8)


def test_release_still_ramps_down_and_a_new_press_kicks_again():
    d, hw = make(kick_pwm=0.5, kick_s=0.1)
    run(d, 10, fwd=1)
    run(d, 1)
    assert 0 < hw.out[0] < 0.2  # ramp down
    run(d, 10)
    assert hw.out == (0.0, 0.0)
    run(d, 1, fwd=1)
    assert hw.out == (0.5, 0.5)


def test_reverse_ramps_to_zero_before_kicking_the_other_way():
    d, hw = make(kick_pwm=0.5, kick_s=0.1)
    run(d, 10, fwd=1)
    run(d, 1, fwd=-1)
    assert 0 < hw.out[0] < 0.2  # slowing down, still forward
    run(d, 10, fwd=-1)
    assert hw.out == (-0.2, -0.2)


def test_stop_cuts_the_kick():
    d, hw = make(kick_pwm=0.5)
    run(d, 1, fwd=1)
    d.stop()
    assert hw.out == (0.0, 0.0) and d.applied == (0.0, 0.0)
    d.release()
    run(d, 1, fwd=1)
    assert hw.out == (0.5, 0.5)  # a fresh start kicks again


def test_pwm_min_lifts_the_inner_track_of_a_curve():
    d, hw = make(pwm_min=0.15, inner_ratio=0.4, ramp_s=0)
    run(d, 1, fwd=1, turn=1)
    assert approx(hw.out[0], 0.2) and approx(hw.out[1], 0.15)  # 0.4 x 0.2 = 0.08 would only hum


def test_pwm_min_does_not_touch_zero():
    d, hw = make(pwm_min=0.15, ramp_s=0)
    run(d, 1)
    assert hw.out == (0.0, 0.0)


def test_curve_with_kick_kicks_both_tracks():
    d, hw = make(pwm_min=0.15, kick_pwm=0.5)
    run(d, 1, fwd=1, turn=-1)
    assert hw.out == (0.5, 0.5)
    run(d, 4, fwd=1, turn=-1)
    assert approx(hw.out[0], 0.15) and approx(hw.out[1], 0.2)


def test_from_config_reads_the_new_keys():
    cfg = {"drive": {"pwm_at_speed": 0.2, "pwm_min": 0.12, "kick_pwm": 0.45, "kick_s": 0.25}}
    d = Drive.from_config(FakeHW(), cfg)
    assert (d.pwm_min, d.kick_pwm, d.kick_s) == (0.12, 0.45, 0.25)


@pytest.mark.parametrize("bad", [{"pwm_min": 0.3}, {"pwm_min": -0.1}, {"kick_pwm": 1.5}, {"kick_s": -1},
                                 {"trim_right": 0}, {"trim_left": 1.2}])
def test_bad_values_are_refused(bad):
    with pytest.raises(ValueError):
        make(**bad)


def test_trim_scales_one_motor_in_cruise_kick_and_reverse():
    d, hw = make(kick_pwm=0.5, kick_s=0.1, trim_right=0.5)
    run(d, 1, fwd=1)
    assert hw.out == (0.5, 0.25)  # kick, right at half
    run(d, 5, fwd=1)
    assert approx(hw.out[0], 0.2) and approx(hw.out[1], 0.1)
    run(d, 20, fwd=-1)
    assert approx(hw.out[0], -0.2) and approx(hw.out[1], -0.1)


def test_trim_defaults_to_full_and_is_read_from_config():
    assert make()[0].trim == (1.0, 1.0)
    d = Drive.from_config(FakeHW(), {"drive": {"pwm_at_speed": 0.2, "trim_right": 0.5}})
    assert d.trim == (1.0, 0.5)


def test_env_override_sets_the_cruise(monkeypatch):
    from pi.controller.main import load_config
    monkeypatch.setenv("KASHIMO_DRIVE_PWM", "0.5")
    d = Drive.from_config(FakeHW(), load_config())
    assert d.pwm == 0.5
    monkeypatch.delenv("KASHIMO_DRIVE_PWM")
    assert load_config()["drive"]["pwm_at_speed"] == 0.2


def test_env_override_out_of_range_is_refused(monkeypatch):
    from pi.controller.main import load_config
    monkeypatch.setenv("KASHIMO_DRIVE_PWM", "1.5")
    with pytest.raises(ValueError):
        Drive.from_config(FakeHW(), load_config())


def test_drive_speed_script_offers_20_and_50():
    from pathlib import Path
    s = (Path(__file__).resolve().parent.parent / "tools" / "drive_speed.sh").read_text()
    assert "20) PWM=0.2" in s and "50) PWM=0.5" in s and "KASHIMO_DRIVE_PWM" in s
