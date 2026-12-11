"""K19: make_factory opens the requested chip even when the gpiozero factory ignores it. Fake lgpio and gpiozero."""
import sys
import types

import pytest

from pi.controller import gpiochip


class FakeLgpio:
    def __init__(self, present):
        self.present, self.opened, self.closed = present, [], []

    def gpiochip_open(self, n):
        if n not in self.present:
            raise OSError("can not open gpiochip")
        self.opened.append(n)
        return 100 + n

    def gpiochip_close(self, handle):
        self.closed.append(handle)


class Root:
    """Plays gpiozero's PiFactory."""

    def __init__(self):
        self.root_init = True


@pytest.fixture
def fake_module(monkeypatch):
    mod = types.ModuleType("fake_gz_lgpio")
    mod.LGPIOPin = type("LGPIOPin", (), {})
    monkeypatch.setitem(sys.modules, "fake_gz_lgpio", mod)
    return mod


def buggy(lg, default, mod):
    """Like gpiozero 2.0.1: ignores chip and opens `default`."""
    class Buggy(Root):
        def __init__(self, chip=None):
            super().__init__()
            self._handle = lg.gpiochip_open(default)
            self._chip = default
            self.pin_class = mod.LGPIOPin

        def close(self):
            lg.gpiochip_close(self._handle)

    Buggy.__module__ = "fake_gz_lgpio"
    return Buggy


def test_buggy_factory_chip_missing(fake_module):
    lg = FakeLgpio({15})
    f = gpiochip.make_factory(buggy(lg, 0, fake_module), 15, lg)
    assert f._chip == 15 and f._handle == 115
    assert f.root_init and f.pin_class is fake_module.LGPIOPin


def test_buggy_factory_opens_another_chip(fake_module):
    lg = FakeLgpio({4, 15})  # the temporary /dev/gpiochip4 link exists
    f = gpiochip.make_factory(buggy(lg, 4, fake_module), 15, lg)
    assert f._chip == 15 and f._handle == 115
    assert 104 in lg.closed  # the wrong handle is released


def test_working_factory_is_used_as_is(fake_module):
    class Good(Root):
        def __init__(self, chip=None):
            super().__init__()
            self._chip = chip

    Good.__module__ = "fake_gz_lgpio"
    f = gpiochip.make_factory(Good, 15, FakeLgpio(set()))
    assert type(f) is Good and f._chip == 15
