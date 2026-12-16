# Task map

Master list of tasks K00-K26. Details of each task: section 1 of [design.md](design.md). Per-task cards: `docs/tasks/`.
Status on 16 Dec 2026. K24, K25 and K26 are on their branches, not merged into `main` yet. IN PROGRESS = done by the team in a branch or chat but not pushed or merged: files on `main` are still one-line stubs. Change the row to DONE only after the merge. "Real robot" means run on the physical Pi or robot.

| ID | Task | Status | Evidence in repo | Real robot |
|---|---|---|---|---|
| K00 | Pi first boot and probe | DONE | `docs/PI_FIRST_BOOT.md`, `tools/pi_probe.sh` | Pi set up (Bookworm, Python 3.11); probe output not recorded |
| K01 | Skeleton, config, setup.sh, systemd | DONE | whole tree, CI | `setup.sh` ran on the Pi; services start at boot |
| K02 | Protocol and constants | DONE | `common/`, `tests/test_protocol.py` | n/a |
| K03 | Fake Pi | DONE | `tools/fake_pi.py`, `tests/test_fake_pi.py` | n/a |
| K10 | Video pipeline | DONE (PC) | `pi/video/`, `tools/check_video.sh` | runs on the Pi, 640x480 test camera, plays on the dashboard |
| K12 | PC server | DONE | `pc/server/`, `tests/test_server.py` | n/a |
| K13 | Dashboard shell | DONE | `pc/web/` | n/a |
| K14 | Dashboard logic | DONE | `pc/web/js/`, `docs/tasks/K14.md`, `tests/*.mjs` | no real Pi, no AZERTY test (T13) |
| K15 | Map and log panel | DONE | `pc/web/js/map.js`, `log.js`, `docs/tasks/K15.md`, `tests/map.test.mjs`, `tests/log.test.mjs` | no real Pi, no gallery turn, no Edge or Firefox |
| K04 | Hardware layer | DONE (PC, fake HW) | `pi/controller/hw.py`, `tests/test_hw.py`, `docs/tasks/K04.md` | runs on the Pi (motors, servos, IMU) |
| K05 | Sensors | DONE (PC, fake HW) | `sensors.py`, `tests/test_sensors.py`, `docs/tasks/K05.md` | **NOT RUN** |
| K06 | Drive | DONE (PC, fake HW) | `drive.py`, `tests/test_drive.py`, `docs/tasks/K06.md` | drives temporary motors on the Pi; speed not measured |
| K07 | Head and rod | DONE (PC, fake HW) | `head.py`, `rod.py`, tests, `docs/tasks/K07.md` | **NOT RUN** |
| K08 | IMU and position | DONE (PC, fake HW) | `imu.py`, `position.py`, tests, `docs/tasks/K08.md` | IMU read on the Pi (bump events seen); position not measured, no encoders yet |
| K09 | Controller main loop | DONE (PC, mock HW) | `main.py`, `ws_server.py`, `telemetry.py`, `events.py`, tests, `docs/tasks/K09.md` | runs on the Pi, starts at boot, dashboard connected |
| K11 | AI plug-in | DONE (PC, mock HW) | `pi/ai/`, `tests/test_ai.py`, `docs/tasks/K11.md` | **NOT RUN** |
| K16 | Pi tools | DONE (PC, mock HW) | `tools/`, `tests/test_tools.py`, `docs/tasks/K16.md` | **NOT RUN** |
| K17 | Deploy and verify | DONE (PC) | `tools/verify.py`, `tools/deploy_check.sh`, `docs/MIGRATION.md`, `docs/tasks/K17.md` | `verify.py` ran on the Pi; WARN for the AI model and `PSU_MAX_CURRENT` |
| K18 | GPIO chip of the Pi 5 | DONE (PC) | `pi/controller/gpiochip.py`, `docs/tasks/K18.md` | found on the Pi; the controller now opens gpiochip15 there |
| K19 | gpiozero ignores the chip number | DONE (PC) | `pi/controller/gpiochip.py`, `docs/tasks/K19.md` | found on the Pi; the controller now drives pins there |
| K20 | Dashboard video stall | DONE (PC) | `pc/web/js/whep.js`, `docs/tasks/K20.md` | video plays from the Pi; the stall rule was not tested on its own |
| K21 | AI box on the video | DONE (PC) | `pc/web/js/aibox.js`, `pi/ai/detectors/onnx_det.py`, `docs/tasks/K21.md` | **NOT RUN** |
| K22 | Hardware PWM for pan and tilt | DONE (PC) | `pi/controller/hwpwm.py`, `pi/controller/hw.py`, `docs/tasks/K22.md` | a manual test on GPIO 12 held still; the controller change is **NOT RUN** |
| K23 | Hardware PWM for the rod servo | DONE (PC) | `pi/controller/hwpwm.py`, `pi/controller/hw.py`, `docs/tasks/K23.md` | **NOT RUN** |
| K24 | Slow drive for the temporary motors (no gearbox) | DONE | `pi/controller/drive.py`, `tools/drive_speed.sh`, `docs/tasks/K24.md` | run on the Pi at 20 % and 50 %; speed not measured |
| K25 | Video comes back after a camera replug | DONE | `pi/video/pipeline.sh`, `pc/web/js/whep.js`, `docs/tasks/K25.md` | run on the Pi: a real replug recovered in about 9 s |
| K26 | Repo facts match the final design, team names | DONE | `hardware/BOM.md`, `docs/design.md` 8, `README.md`, `docs/tasks/K26.md` | n/a |

Order (design v4.2): done A and V, then C (K12-K15), then B (K04-K09), then D (K11, K16, K17).
Update this table in the same pull request that finishes a task.
