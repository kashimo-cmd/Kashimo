# Task map

This table maps the implementation tasks to their main code and evidence. Task IDs follow the design/build sequence; they are not the order of folders in the repository.

**How to read the table:** "DONE" means the task's implementation is present on this branch. The "Real robot" column is separate and describes the recorded hardware evidence. A task can be implemented and tested on a PC while still lacking a physical validation. Read the linked task card before relying on a specific result.

| ID | Task | Implementation | Main code / record | Real robot evidence |
|---|---|---|---|---|
| K00 | Pi first boot and probe | DONE | `docs/PI_FIRST_BOOT.md`, `tools/pi_probe.sh` | Probe output not recorded |
| K01 | Repo skeleton, config, setup and services | DONE | Repository structure, CI, `setup.sh` | See K01 card |
| K02 | Protocol and constants | DONE | `common/`, `tests/test_protocol.py` | Not applicable |
| K03 | Fake Pi | DONE | `tools/fake_pi.py`, `tests/test_fake_pi.py` | Not applicable |
| K10 | Video pipeline | DONE | `pi/video/`, `tools/check_video.sh` | See K10 card; do not infer Pi validation from PC tests |
| K12 | PC server | DONE | `pc/server/`, `tests/test_server.py` | PC component |
| K13 | Dashboard shell | DONE | `pc/web/index.html`, `pc/web/css/` | Browser UI |
| K14 | Dashboard logic | DONE | `pc/web/js/`, [K14 card](tasks/K14.md) | PC browser tests recorded; real Pi, H.264 and keyboard-layout checks not recorded |
| K15 | Map and log panel | DONE | `pc/web/js/map.js`, `log.js`, [K15 card](tasks/K15.md) | See K15 card |
| K04 | Hardware layer | DONE | `pi/controller/hw.py`, `tests/test_hw.py` | See K04 card |
| K05 | Sensors | DONE | `pi/controller/sensors.py`, `tests/test_sensors.py` | See K05 card |
| K06 | Drive | DONE | `pi/controller/drive.py`, `tests/test_drive.py` | See K06 card |
| K07 | Head and rod | DONE | `pi/controller/head.py`, `rod.py`, tests | See K07 card |
| K08 | IMU and position | DONE | `pi/controller/imu.py`, `position.py`, tests | See K08 card |
| K09 | Controller main loop | DONE | `pi/controller/main.py`, `ws_server.py`, `telemetry.py`, `events.py` | See K09 card |
| K11 | AI plug-in | DONE | `pi/ai/`, `tests/test_ai.py`, [AI guide](../ai/README.md) | See K11 card; distinguish dummy/model and PC/Pi evidence |
| K16 | Pi tools | DONE | `tools/`, `tests/test_tools.py` | See K16 card |
| K17 | Deploy and verify | DONE | `tools/verify.py`, `tools/deploy_check.sh`, [migration](MIGRATION.md) | See K17 card |
| K18 | Pi 5 GPIO chip discovery | DONE | `pi/controller/gpiochip.py`, [K18 card](tasks/K18.md) | Initial chip discovery was observed on Pi; check card for fix validation |
| K19 | gpiozero chip selection | DONE | `pi/controller/gpiochip.py`, [K19 card](tasks/K19.md) | Check card for exact hardware evidence |
| K20 | Dashboard video stall handling | DONE | `pc/web/js/whep.js`, [K20 card](tasks/K20.md) | Check card for exact hardware/browser evidence |
| K21 | AI box on video | DONE | `pc/web/js/aibox.js`, [K21 card](tasks/K21.md) | See K21 card |
| K22 | Hardware PWM for pan and tilt | DONE | `pi/controller/hwpwm.py`, `pi/controller/hw.py`, [K22 card](tasks/K22.md) | A manual GPIO 12 check is recorded; controller-level validation is separate |
| K23 | Hardware PWM for rod servo | DONE | `pi/controller/hwpwm.py`, `pi/controller/hw.py`, [K23 card](tasks/K23.md) | See K23 card |

## Suggested reading paths

- **Run the demo:** [Getting started](GETTING_STARTED.md) → [operator manual](USER_MANUAL.md).
- **Understand the software:** [Architecture](ARCHITECTURE.md) → [task card](tasks/) for the component.
- **Change code:** read the relevant task card, its tests and the matching design contract before editing.
- **Check a claim:** use [Testing and validation](TESTING.md), then inspect the linked task card and any report in [results/](../results/).

The task cards contain task-specific details. This table is an index, not a replacement for their test records.
