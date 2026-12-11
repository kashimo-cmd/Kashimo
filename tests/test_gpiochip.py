"""K18: finding the header gpiochip on a Pi 5, with a fake lgpio."""
from pi.controller import gpiochip


class FakeLgpio:
    """Chips: 11, 13 = other (32 and 4 lines), 15 = RP1 (54 lines)."""

    chips = {11: (15, "gpio-brcmstb@107d517c00"), 13: (32, "gpio-brcmstb@107d508500"), 15: (54, "pinctrl-rp1")}

    def __init__(self):
        self.opened, self.closed = [], []

    def gpiochip_open(self, n):
        if n not in self.chips:
            raise OSError("can not open gpiochip")
        self.opened.append(n)
        return 100 + n

    def gpio_get_chip_info(self, handle):
        lines, label = self.chips[handle - 100]
        return [0, lines, f"gpiochip{handle - 100}", label]

    def gpiochip_close(self, handle):
        self.closed.append(handle)


def test_finds_the_rp1_chip_by_label(monkeypatch):
    monkeypatch.delenv("KASHIMO_GPIOCHIP", raising=False)
    lg = FakeLgpio()
    assert gpiochip.find_rp1_chip(lg) == 15
    assert sorted(lg.closed) == [111, 113, 115]  # every opened chip is closed again


def test_finds_the_chip_by_line_count_when_the_label_is_unknown(monkeypatch):
    monkeypatch.delenv("KASHIMO_GPIOCHIP", raising=False)
    lg = FakeLgpio()
    lg.chips = {4: (54, "something")}
    assert gpiochip.find_rp1_chip(lg) == 4


def test_none_when_nothing_matches(monkeypatch):
    monkeypatch.delenv("KASHIMO_GPIOCHIP", raising=False)
    lg = FakeLgpio()
    lg.chips = {11: (15, "gpio-brcmstb")}
    assert gpiochip.find_rp1_chip(lg) is None


def test_environment_overrides_the_search(monkeypatch):
    monkeypatch.setenv("KASHIMO_GPIOCHIP", "7")
    assert gpiochip.find_rp1_chip(FakeLgpio()) == 7


def test_a_broken_info_call_is_skipped(monkeypatch):
    monkeypatch.delenv("KASHIMO_GPIOCHIP", raising=False)
    lg = FakeLgpio()
    lg.gpio_get_chip_info = lambda h: -1  # lgpio error code instead of a list
    assert gpiochip.find_rp1_chip(lg) is None
