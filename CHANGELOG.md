# Changelog

Format: [Keep a Changelog](https://keepachangelog.com). Versions are Git tags.

## [Unreleased]

### Changed
- Reworked the README and documentation index to give newcomers a clear starting point.
- Added a guided PC demo setup and repository navigation guide.
- Expanded the architecture guide with the control-message path and K14 dashboard internals.
- Clarified the operator manual's PC-demo scope and corrected the description of software STOP.
- Reframed the task map around implementation versus physical validation.
- Clarified what PC automated tests and K14 browser checks do and do not prove.

### Fixed
- Removed stale operator-manual statements that said the controller was not written and described Space as an emergency stop.
- Removed outdated task-map date and status wording that no longer matched the task list.

## [0.1.0] - 2026-11-25
First tagged state: PC-side software complete up to K14.
### Added
- K01 repo skeleton, config, setup.sh, systemd units, CI (pytest in mock mode).
- K02 protocol messages, constants, key map. K03 fake Pi and WebSocket smoke test.
- K00 Pi first-boot guide and probe. K10 video pipeline and MediaMTX config.
- K12 PC server: relay, photo, screenshot, CSV.
- K13 dashboard shell. K14 dashboard logic (keys, link banners, readouts, WHEP/MJPEG video).
- Phase 1 poster in `docs/phase1/`.
