# Operator manual

**Scope:** this guide explains the browser dashboard and the PC demo. It is not an instruction to operate the physical robot in a live cable gallery. Hardware deployment and safety approval require separate checks.

## 1. Start the dashboard on a PC

1. Install Python 3.11 or newer.
2. From the repository root, create and activate a virtual environment and install the PC requirements:

   ```bash
   python -m venv .venv
   # Windows CMD:
   .venv\Scripts\activate
   # Linux/macOS:
   # source .venv/bin/activate
   python -m pip install -r requirements-pc.txt
   ```

3. Open two terminals in the same repository folder.
4. In terminal 1, start the fake robot:

   ```bash
   python tools/fake_pi.py --no-webcam
   ```

5. In terminal 2, start the PC server:

   ```bash
   python -m pc.server.app --video mjpeg
   ```

6. Open http://127.0.0.1:8080 in a browser.

The fake Pi supplies simulated messages. It lets you explore the dashboard without a Raspberry Pi, camera or motors. It is not a physical robot test.

## 2. Try demo states

Add a query string to the dashboard URL to inspect a predefined state. For example:

- `http://127.0.0.1:8080/?demo=connected`
- `http://127.0.0.1:8080/?demo=disconnected`
- `http://127.0.0.1:8080/?demo=link-lost`

Demo states are fixed display fixtures. They are not live telemetry and do not mean the robot has entered that state.

## 3. Dashboard controls

| Action | Keyboard | Behaviour |
|---|---|---|
| Forward / backward | Z / S | Hold to move; release to stop |
| Left / right | Q / D | Hold to turn; turning alone pivots |
| Move head | Arrow keys | Hold to move; release to stop moving the head |
| Centre head | H | One-shot command |
| LED on/off | L | Toggle command |
| Take photo | Enter | Requests a photo; file is saved on the PC |
| Take screenshot | P | Requests a screenshot; file is saved on the PC |
| Raise / fold rod | R | Hold for the rod action; only accepted when stopped |
| Stop / release latch | Space | First press latches STOP; a later press releases the latch |

Every keyboard action has an equivalent on-screen control. The actual keyboard-layout behaviour should be checked on the target computer; AZERTY and Arabic keyboard validation is not recorded as complete.

**STOP is a software latch, not a safety-rated emergency stop.** Do not rely on it as the only protection around moving hardware or live electrical equipment.

## 4. Read the dashboard

| Display | Meaning | What to do in the PC demo |
|---|---|---|
| Red LINK LOST banner | No valid message has arrived within the link timeout | Wait for the simulated link to return; the stop latch may still need to be released |
| Orange link warning | The connection is becoming stale | Treat the connection as unreliable |
| Front obstacle warning | Forward movement is being refused by the controller | Try a different command in the demo |
| LED OFF / AI paused | The configured AI gate is not active while the LED is off | Turn the LED on in the demo |
| AI TEST DETECTOR | The dummy detector is selected | Treat its output as test data, not a real defect |
| AI no model loaded | No usable model was loaded | Check model deployment/configuration; model weights are not stored in Git |
| Grey or crossed-out values | The displayed values are stale because telemetry is unavailable | Check the fake Pi and server terminals |
| `--` without a stale marker | No value has been received yet | Wait for the next telemetry update |

## 5. Photos, screenshots and the log

Photo and screenshot actions are handled by the PC server and saved under the current run folder. K14b adds a Show file action to reveal the newest saved item in the operating system's file manager. The screenshot can target the dashboard window region supplied by the browser; the recorded task notes that display scaling and multi-monitor cases need further checking.

The map and event log are dashboard views. Selecting a photo pin or log entry opens its associated image when one is available.

## 6. Troubleshooting the PC demo

| Problem | Check |
|---|---|
| Page does not open | Confirm the PC server is running and open the exact local URL above |
| Values are blank or stale | Confirm the fake Pi and server are both running from the same checkout |
| Keys do nothing | Click the page first; check that the browser has focus and the STOP latch is released |
| No demo video | Confirm the server was started with `--video mjpeg` |
| Show file does not open | Check that a photo or screenshot has been saved in the current run folder |

## 7. Physical robot use

Do not use this PC demo guide as a field procedure. Before a physical test, follow the Pi setup and deployment documents, inspect the hardware, confirm the current software and configuration, and obtain the required site safety approval. Read [design.md section 8.5](design.md#85-safety). The prototype is not certified, and software STOP is not a substitute for an independent emergency-stop system.
