# Changelog

Format: [Keep a Changelog](https://keepachangelog.com). Versions are Git tags.

## [Unreleased]
### Changed
- K26: docs match the final design: JGB37-520 geared motors with Hall encoders, 12 V white LED module on an IRLZ44N, XL4015 and two LM2596 bucks, DC-rated switch. New `hardware/BOM.md` from the team parts list. The Pi does not count against the budget. README status and the task table say what ran on the Pi. Team names in README and CITATION.cff.

### Fixed
- K25: after a camera replug ffmpeg could hang and the dashboard stayed on the MJPEG fallback. `pipeline.sh` kills ffmpeg when no frame came for 10 s; the dashboard goes back to WebRTC. Run on the Pi: a real replug recovered in about 9 s.
- K18: the controller looked for the header GPIO on gpiochip 0 or 4. On the first real Pi it is gpiochip15, so no pin opened. `pi/controller/gpiochip.py` finds the RP1 chip; `verify.py` checks it; `setup.sh` unmasks the units before installing them.
- K19: gpiozero 2.0.1 ignores `chip=` and opens chip 0 (or 4). `make_factory` in `pi/controller/gpiochip.py` opens the chip we ask for. Not run on a Pi.
- K20: the dashboard read `totalVideoFrames`, which is always 0 in Firefox for a live stream, and closed a healthy video every ~6 s with "Video stalled". The stall rule now reads `framesDecoded` from `getStats()`. Not run in a browser against the Pi.

### Added
- K24: drive settings `pwm_min`, `kick_pwm`, `kick_s`, `trim_left`, `trim_right` for the ungeared RS-895 motors: low cruise duty with a short start kick. Off unless set. `tools/drive_speed.sh 20|50` picks the cruise on the Pi. Run on the Pi with temporary motors; speed not measured.
- K22: pan and tilt servos use the RP1 hardware PWM (`pi/controller/hwpwm.py`) with a fallback to gpiozero software PWM. Not run on a Pi.
- K23: the rod servo (GPIO 19) uses the RP1 hardware PWM too (channel 3), with the same software fallback. Not run on a Pi.
- K21: after a defect alert the dashboard draws an approximate defect area and the class name over the live video. The area comes from an occlusion test of the classifier (6 x 6 tiles), not from a detection model. Not run on a Pi or in a browser.
- K17 deploy: `tools/verify.py` health check, `tools/deploy_check.sh`, `docs/MIGRATION.md`. Not run on a Pi.
- K16 Pi tools: detector benchmark, healthy-footage recorder, encoder and IMU calibration, round-trip and watchdog test. Run on a PC with mock hardware only.
- K11 AI plug-in: dummy and ONNX detectors, skip gates, 3-in-a-row and cooldown rules, worker that posts ALERT_DEFECT, `--image` check, model card for the 5-class prototype classifier. Run on a PC only.
- K09 controller: 50 ms loop, 100 Hz IMU loop, watchdog 500 ms, WebSocket server (aiohttp), TELEMETRY 10 Hz, EVENTs in SQLite with SYNC replay, `/alerts/` and internal endpoints for the AI worker, simulated robot in mock mode.
- K15 dashboard map (path, slab ticks, pins, distance to the hole) and alert log with picture viewer.
- K14b dashboard: Show file button (opens the folder of the newest photo or screenshot) and a screenshot of the dashboard page only, not the whole screen. Needs browser zoom at 100 %.
- Documentation set: ARCHITECTURE, USER_MANUAL, TASKS, TESTING, IMPACT, phase 2 notes, REPO_GUIDE_FOR_AI.
- `hardware/` (BOM, pin map, power), `results/` (empty result log and test report template), `ai/`, `media/`.
- CHANGELOG.md, CITATION.cff.

### Fixed
- `tools/ws_smoke.py`: the heartbeat is now sent on a deadline. It waited for a quiet gap in the 10 Hz telemetry, so on a slow machine it stopped sending CONTROL and the controller (correctly) declared LINK_LOST.
- `docs/tasks/K14.md`: test count corrected to 178 passed, 2 skipped.

## [0.2.0-pre] K04-K08 (merged, untagged)
- K04 hardware layer (mock and Pi modes), K05 sensors, K06 drive and interlocks, K07 head and rod, K08 IMU and position. Tested on a PC with fake hardware only. Not run on the Pi.

## [0.1.0] - 2026-11-25
First tagged state: PC-side software complete up to K14.
### Added
- K01 repo skeleton, config, setup.sh, systemd units, CI (pytest in mock mode).
- K02 protocol messages, constants, key map. K03 fake Pi and WebSocket smoke test.
- K00 Pi first-boot guide and probe. K10 video pipeline and MediaMTX config (not run on the real Pi).
- K12 PC server: relay, photo, screenshot, CSV.
- K13 dashboard shell. K14 dashboard logic (keys, link banners, readouts, WHEP/MJPEG video).
- Phase 1 poster in `docs/phase1/`.
### Not done
- K09, K11, K15, K16, K17 were stubs at this tag.
