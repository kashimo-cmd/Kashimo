# Kashimo

[![CI](https://github.com/kashimo-cmd/Kashimo/actions/workflows/ci.yml/badge.svg)](https://github.com/kashimo-cmd/Kashimo/actions/workflows/ci.yml)

Tracked inspection-robot prototype for the ACTIA cable-gallery challenge (IEEE IAS Challenge TSYP14). The Raspberry Pi 5 is intended to control the robot; an operator uses a browser dashboard on a PC.

The repository contains robot software, a PC server and dashboard, a fake Pi for development, tests, hardware notes and project documentation.

**Start here:** [Getting started](docs/GETTING_STARTED.md) · [Architecture](docs/ARCHITECTURE.md) · [Operator manual](docs/USER_MANUAL.md) · [Task map](docs/TASKS.md) · [Documentation index](docs/README.md)

## Status

K00–K23 are present on `main`. Most software validation is on a PC with mock hardware or the fake Pi. Pi-side investigations are recorded in individual task cards; do not treat the whole robot as validated. See [testing rules](docs/TESTING.md).

## Quick start: PC demo

Python 3.11 or newer. From the repository root, create a virtual environment and install the PC requirements:

```bash
python -m venv .venv
# Windows CMD: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-pc.txt
python -m pytest
```

In two terminals (with the environment active), run `python tools/fake_pi.py --no-webcam` and `python -m pc.server.app --video mjpeg`. Open http://127.0.0.1:8080. This is a simulated demo, not a physical robot test.

## Repository map

| Path | Purpose |
|---|---|
| `common/` | Shared protocol and constants |
| `pi/controller/` | Robot control and hardware interface |
| `pi/video/`, `pi/ai/` | Camera pipeline and AI worker |
| `pc/server/`, `pc/web/` | PC server and browser dashboard |
| `tools/`, `tests/` | Utilities, fake Pi and tests |
| `config/`, `systemd/`, `hardware/` | Configuration, services and hardware notes |
| `docs/`, `results/`, `ai/`, `media/` | Guides, evidence, AI notes and media |

## Safety

Read [design.md section 8.5](docs/design.md#85-safety) before any physical test. This prototype is not certified; its software STOP latch is not a safety-rated emergency stop.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Changelog](CHANGELOG.md) · [Citation](CITATION.cff)
