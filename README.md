# Kashimo

[![CI](https://github.com/kashimo-cmd/Kashimo/actions/workflows/ci.yml/badge.svg)](https://github.com/kashimo-cmd/Kashimo/actions/workflows/ci.yml)

Kashimo is a tracked inspection-robot project for the ACTIA cable-gallery challenge (IEEE IAS Challenge TSYP14). The Raspberry Pi 5 is the intended robot-side computer; an operator uses a browser dashboard on a PC.

The project has two parts: **robot software** (Pi controller, sensors, video and AI) and **operator software** (PC server and browser dashboard). You can explore and test the PC side without a robot by using the fake Pi.

**Repository status:** K00–K23 are present on `main`. Most software validation is on a PC with mock hardware or the fake Pi. A few Pi-side investigations have been performed, but do not treat the whole robot as validated. See [the task map](docs/TASKS.md) and [testing rules](docs/TESTING.md) for exact evidence.

## Start here

- New to the repository? Follow [Getting started](docs/GETTING_STARTED.md).
- Want to understand how the robot and dashboard fit together? Read [Architecture](docs/ARCHITECTURE.md).
- Want to operate the dashboard? Read the [operator manual](docs/USER_MANUAL.md).
- Want exact implementation and test status? Read [the task map](docs/TASKS.md).

## Run the PC demo (no robot)

Python 3.11 or newer is required. From the repository root:

```bash
python -m venv .venv
# Windows CMD:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate
python -m pip install -r requirements-pc.txt
python -m pytest
```

Start the fake robot and the PC server in two separate terminals:

```bash
python tools/fake_pi.py --no-webcam
python -m pc.server.app --video mjpeg
```

Open http://127.0.0.1:8080. The fake Pi supplies simulated telemetry and control responses; it is not a physical robot test.

## Repository map

| Path | What belongs here |
|---|---|
| `common/` | Shared protocol messages and constants |
| `pi/controller/` | Robot control, sensors, drive, head, rod and position |
| `pi/video/`, `pi/ai/` | Camera pipeline and on-Pi AI worker |
| `pc/server/`, `pc/web/` | PC API/WebSocket server and browser dashboard |
| `tools/`, `tests/` | Developer utilities, fake Pi and automated tests |
| `config/`, `systemd/` | Runtime configuration and Linux services |
| `hardware/`, `simulation/` | Hardware documentation and simulation files |
| `docs/`, `results/`, `ai/`, `media/` | Guides, evidence, AI notes and project media |

## Raspberry Pi setup and safety

Pi setup is separate from the PC demo. Start with [Pi first boot](docs/PI_FIRST_BOOT.md), then read [the deployment guide](docs/MIGRATION.md) before running setup. Do not assume a feature is validated on hardware just because its PC tests pass.

This is a prototype, not a certified safety system. Read the safety section in [the design document](docs/design.md#85-safety) before any physical test. Never treat the software STOP latch as a safety-rated emergency stop.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Changelog](CHANGELOG.md) · [Citation](CITATION.cff)
