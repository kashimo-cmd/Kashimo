# Getting started

This guide gets the **PC demo** running without a Raspberry Pi. It is the easiest way to explore the repository before reading the implementation.

## 1. What you need

- Python 3.11 or newer.
- Git.
- A terminal (Windows CMD/PowerShell, Linux shell or macOS Terminal).
- Node.js is optional; it enables the JavaScript tests.

## 2. Get the repository

```bash
git clone https://github.com/kashimo-cmd/Kashimo.git
cd Kashimo
```

If you already have a local checkout, open a terminal in that repository folder.

## 3. Create a Python environment

Run these commands from the repository root.

**Windows CMD:**

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements-pc.txt
```

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-pc.txt
```

**Linux or macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-pc.txt
```

If activation is blocked by the PowerShell execution policy, use Windows CMD or follow your organisation's policy; do not change system-wide security settings just for this project.

## 4. Run the automated tests

```bash
python -m pytest
```

The tests use mock hardware and local test services. They do not require the physical robot. Install Node.js if you want the JavaScript tests that are conditionally run by the test suite.

## 5. Start the dashboard demo

Keep the virtual environment active. Open **two terminals**, and in each terminal change to the repository root and activate the same virtual environment.

Terminal 1 — start the fake Pi:

```bash
python tools/fake_pi.py --no-webcam
```

Terminal 2 — start the PC server:

```bash
python -m pc.server.app --video mjpeg
```

Open http://127.0.0.1:8080 in your browser.

The fake Pi simulates the robot's WebSocket messages. The server hosts the dashboard and relays messages between the browser and fake Pi. The MJPEG option gives the demo a local video source. This setup is for software exploration; it does not test real motors, sensors, camera hardware or Pi deployment.

To stop the demo, press Ctrl+C in each terminal.

## 6. Explore the dashboard

You can inspect fixed UI states by adding a demo query to the URL, for example:

- `http://127.0.0.1:8080/?demo=connected`
- `http://127.0.0.1:8080/?demo=disconnected`
- `http://127.0.0.1:8080/?demo=link-lost`

These are fixtures for viewing the interface, not live robot readings. The operator controls and screen meanings are described in the [operator manual](USER_MANUAL.md).

## 7. Find the code

| If you want to understand... | Start here |
|---|---|
| Message types shared by PC and Pi | `common/protocol.py`, `common/constants.py` |
| Fake robot used by the demo | `tools/fake_pi.py` |
| PC server and WebSocket relay | `pc/server/app.py` |
| Dashboard page and styling | `pc/web/index.html`, `pc/web/css/` |
| Dashboard keyboard and buttons | `pc/web/js/keys.js` |
| Dashboard connection and heartbeat | `pc/web/js/link.js` |
| Dashboard video handling | `pc/web/js/whep.js` |
| Dashboard integration and telemetry | `pc/web/js/app.js` |
| Robot control loop | `pi/controller/main.py` |
| Motor, sensor and servo logic | `pi/controller/` |
| Camera pipeline | `pi/video/` |
| AI detector and worker | `pi/ai/` |
| Runtime settings | `config/config.yaml` |
| Tests | `tests/` |

For the complete system picture, read [Architecture](ARCHITECTURE.md). For the dashboard-specific flow, see its K14 section and [the K14 task card](tasks/K14.md).

## 8. Before working on the Raspberry Pi

The PC demo is not a deployment procedure. Start with [Pi first boot](PI_FIRST_BOOT.md), review [migration and deployment](MIGRATION.md), and check the task cards for hardware-specific limitations. Do not assume a task is physically validated just because its code exists or its mock tests pass.
