# Testing and validation

This document explains what a test result means. A PC test and a physical robot test are different kinds of evidence.

## 1. Evidence levels

| Level | Meaning |
|---|---|
| **Target** | A desired number from the poster or design. It is not evidence |
| **Assumption** | A design value marked [EST] or [CALC] |
| **Simulated** | Produced on a PC with mock hardware or the fake Pi |
| **Measured** | Recorded from real hardware and saved as a report in [results/](../results/) |
| **Verified** | Measured, meets the target and has been reviewed by a teammate |

Do not describe a target or assumption as a measured result. A result without a report in `results/` is not a formal measured result for the project.

## 2. Run the automated PC tests

From the repository root, activate the project's virtual environment and install `requirements-pc.txt`. Then run:

```bash
python -m pytest
```

The suite covers shared protocol behaviour, fake Pi, PC server, dashboard JavaScript and repository checks. If Node.js is installed, the dashboard JavaScript tests can run through Node. Some shell- or platform-specific checks may be skipped on Windows.

A passing run proves only the code paths exercised in that environment. It does not prove physical GPIO, motor, servo, camera, Wi-Fi or AI behaviour on a Raspberry Pi.

For a reproducible result, record the command, date, operating system, Python version, commit SHA, pass/fail/skip counts and any relevant hardware or mock mode.

## 3. K14 dashboard test record

The K14 task card records a Windows PC pytest run with Node tests included, plus headless Chromium checks against the fake Pi and PC server. The browser checks covered keyboard and on-screen controls, rod hold ring, STOP latch, photo saving, link banners, reconnect, demo fixtures and multiple screen widths.

The same task card explicitly lists unvalidated environments and cases, including a real Pi, H.264 camera path, Edge, Firefox and AZERTY/Arabic keyboard layouts. The K14b notes also call out display scaling and multi-monitor screenshot behaviour. See [tasks/K14.md](tasks/K14.md) for the exact record.

## 4. Hardware and system tests

Definitions and targets are in [design.md section 9](design.md#9-tests-t1-t25). Current report files and status are listed in [results/RESULTS.md](../results/RESULTS.md).

Use [the test report template](../results/TEMPLATE_TEST_REPORT.md). Save each run as `results/T<id>_<YYYY-MM-DD>.md`; put small raw data files and photos beside the report.

A hardware report should state where and when the test ran, the hardware used, software commit, configuration, number of samples, measured values and failures. Record failures as well as successes.

## 5. Project targets (not proof of achievement)

| Target | Related test | Evidence status |
|---|---|---|
| Position within ±1 slab (design's first expectation is ±2) | T5, T19 | No measured report linked here |
| Packet loss below 1% at 30 m | T4, T15 | No measured report linked here |
| Full inspection in about 0.5 h | T7 | No measured report linked here |
| No person enters during fault search | T7 | Requires an approved and validated operating procedure |
| Prototype budget 750 TND | [hardware/BOM.md](../hardware/BOM.md) | Check current BOM and open questions |

## 6. Rules

- Never write "passed" for a test that was not run.
- Do not infer hardware validation from mock-mode tests.
- Keep the evidence tied to a commit and configuration.
- Record failures and limitations, not only successful runs.
- Update the task card and results index when new evidence is produced.
