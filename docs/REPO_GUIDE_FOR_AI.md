# Repository guide for coding assistants

This guide gives an assistant the current repository map and rules for making a change. It is not a substitute for reading the relevant source code, tests and task card.

## 1. Project overview

Kashimo is a tracked inspection-robot prototype for the ACTIA cable-gallery challenge. The repository contains:

- Raspberry Pi software for robot control, video and AI.
- A PC server and browser dashboard for the operator.
- A fake Pi and mock hardware so much of the software can be developed and tested without the physical robot.
- Hardware documentation, design contracts, task records and test evidence.

The source code is the authority for current implementation. The design document describes intended contracts and assumptions; task cards describe task-specific work and reported tests. Do not assume every design item has been implemented or physically validated.

## 2. Read before changing code

1. [Getting started](GETTING_STARTED.md) to understand the repository and local demo.
2. [Architecture](ARCHITECTURE.md) to understand the system and message paths.
3. [Task map](TASKS.md) to locate the task and implementation files.
4. The relevant task card in `tasks/`.
5. The relevant source files and tests.
6. [design.md](design.md) for the protocol, configuration and hardware contracts relevant to the change.
7. [Testing](TESTING.md) before describing validation.

Do not read unrelated task cards as a substitute for reading the actual implementation being changed.

## 3. Repository paths

| Area | Path |
|---|---|
| Shared protocol and constants | `common/` |
| Robot controller, sensors and actuators | `pi/controller/` |
| Robot video pipeline | `pi/video/` |
| Robot AI worker and detectors | `pi/ai/` |
| PC server | `pc/server/` |
| Browser dashboard | `pc/web/` |
| Fake Pi and developer utilities | `tools/` |
| Automated tests | `tests/` |
| Runtime configuration | `config/` |
| Linux service definitions | `systemd/` |
| Hardware documentation | `hardware/` |
| AI notes and model card | `ai/` |
| Task cards and user documentation | `docs/` |
| Measured test reports | `results/` |
| Project photos and diagrams | `media/` |

Do not add a new top-level folder or rename established top-level code folders without a clear project-level reason. Keep model weights, credentials, private datasets, recordings and confidential partner material out of Git.

## 4. Implementation facts to preserve

- The PC server is FastAPI/Uvicorn.
- The Pi controller uses Python asyncio and aiohttp.
- The dashboard is plain HTML, CSS and JavaScript; there is no frontend framework build step.
- The fake Pi and mock hardware are for development and simulated tests, not physical validation.
- The browser sends control/heartbeat messages; the PC server relays them. Do not make the server generate heartbeats for a disconnected browser.
- The Pi controller applies movement interlocks and watchdog behaviour. Do not move safety decisions into the browser.
- AI detector selection is configuration-driven. Check the current configuration and model card before claiming the real model is the default or that model inference has been validated on the Pi.
- The STOP latch is software behaviour, not a safety-rated emergency stop.

## 5. How to make a change

- Make the smallest coherent change that solves the requested problem.
- Read the complete relevant source and tests before editing.
- Preserve protocol fields, config keys, pin assignments and other frozen contracts unless the task explicitly authorises a change.
- Add or update tests for changed behaviour. Do not weaken or delete tests to make a change pass.
- Keep docs aligned with actual code. Distinguish implementation, simulated tests, physical measurements and verified targets.
- Update the relevant task card and changelog when the change warrants it.
- Use relative links between repository documents.
- Do not claim a command or test succeeded unless it was actually run and its result is available.

## 6. Validation and reporting

Run the relevant tests, then the full PC suite when practical:

```bash
python -m pytest
```

If Node.js is available, confirm that dashboard JavaScript tests are included. Record platform-specific skips.

Use the evidence vocabulary in [TESTING.md](TESTING.md): Target, Assumption, Simulated, Measured and Verified. A passing mock test is not a Pi test. Hardware claims require the actual hardware run and an appropriate record under `results/`.

In the final summary, state:
- What changed and why.
- Which files changed.
- Exact tests/commands run and their results.
- What was not tested.
- Remaining limitations or follow-up work.

## 7. Git workflow

Check the current branch and working tree before editing. Do not assume the user's local checkout is clean or that its branch matches GitHub. Do not overwrite unrelated work.

Prefer a focused branch and a pull request for repository changes. Use explicit paths when staging files. Review the diff before committing. Never force-push or rewrite shared history without explicit authorisation.

The repository owner uses Windows as well as Linux/Pi environments; provide commands for the environment requested and avoid shell-specific commands when a portable alternative exists.
