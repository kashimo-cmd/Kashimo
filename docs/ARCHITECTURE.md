# Architecture

This document explains how the main parts of Kashimo work together and where to find them. For exact message fields, configuration keys, pins and constants, see [design.md](design.md), especially section 4.

## 1. Big picture

Kashimo has two computers with different jobs:

- **Raspberry Pi 5 (robot):** reads sensors, controls motors and servos, runs the camera pipeline and hosts the AI worker.
- **PC (operator):** runs a small web server and serves the dashboard page to the operator's browser.

The browser is the operator interface. The PC server connects the browser to the Pi; it is not the robot controller.

```mermaid
flowchart LR
  subgraph PC[Operator PC]
    B[Browser dashboard<br/>pc/web] <--> S[PC server FastAPI<br/>pc/server]
  end
  subgraph PI[Robot: Raspberry Pi 5]
    C[Controller<br/>pi/controller]
    V[Video: ffmpeg + MediaMTX<br/>pi/video]
    A[AI worker<br/>pi/ai]
    HW[GPIO, sensors, servos, motors]
  end
  S <-->|WebSocket JSON<br/>CONTROL and telemetry| C
  V -->|WebRTC WHEP or MJPEG| B
  V -->|latest JPEG frames| A
  A -->|local HTTP alerts| C
  C --> HW
```

## 2. What each component does

| Component | Responsibility | Main location |
|---|---|---|
| Shared protocol | Defines and validates messages shared by the PC and Pi | `common/protocol.py`, `common/constants.py` |
| Pi controller | Reads hardware, applies drive interlocks, controls the head and rod, estimates position, sends telemetry | `pi/controller/` |
| Pi video | Reads the camera, encodes video and makes it available to the browser; also writes JPEG frames for AI | `pi/video/` |
| Pi AI | Loads the selected detector, evaluates frames and sends defect alerts to the controller | `pi/ai/` |
| PC server | Serves the web page, relays WebSocket messages, and handles photo, screenshot and log endpoints | `pc/server/` |
| Browser dashboard | Sends operator input and displays telemetry, link state, video, map, events and saved evidence | `pc/web/` |
| Fake Pi | Simulates the robot-side WebSocket so PC development can happen without hardware | `tools/fake_pi.py` |

The PC server uses FastAPI/Uvicorn. The Pi controller uses Python asyncio and aiohttp. The dashboard is plain HTML, CSS and JavaScript; it does not need a frontend framework or build step.

## 3. How a control command travels

1. The operator holds a key or an on-screen control in the browser.
2. The dashboard converts that input into a CONTROL message and sends it over the browser-to-server WebSocket.
3. The PC server relays the message to the Pi controller.
4. The controller checks its state and safety interlocks before applying a motor, head or rod command.
5. The Pi sends telemetry and events back. The server forwards them to the browser, which updates the readouts and status banners.

The browser sends CONTROL at 100 ms intervals while controls are active. CONTROL also acts as the heartbeat. If the Pi does not receive a valid heartbeat for 500 ms, its watchdog stops the motors and latches the stopped state. The PC server does not invent heartbeats on behalf of the browser.

## 4. K14: how the dashboard becomes interactive

K13 provides the page structure and visual states. K14 connects that page to real-time messages and browser input.

| K14 module | Responsibility |
|---|---|
| `pc/web/js/keys.js` | Keyboard and on-screen controls; hold-to-move behaviour and one-shot commands |
| `pc/web/js/link.js` | WebSocket connection, heartbeat/control messages and link-state handling |
| `pc/web/js/whep.js` | WebRTC WHEP playback, stall/retry handling and MJPEG fallback |
| `pc/web/js/app.js` | Connects UI elements, telemetry, commands, readouts, banners, photo and screenshot actions |
| `pc/web/js/demo.js` | Loads fixed demo states for reviewing the interface without live telemetry |

**The important distinction:** K14 runs in the browser. It does not directly control GPIO or motors. It sends messages; the Pi controller is responsible for deciding whether a movement is allowed.

### Video path

The browser normally tries WebRTC through the WHEP endpoint. If WebRTC has not successfully started and an MJPEG URL is configured, the dashboard can use MJPEG as a fallback and labels that state. The K14 test record used a VP8 test stream with MediaMTX; it does not establish that the Pi's H.264 camera path was validated.

### Saved evidence

The dashboard can request a photo or screenshot from the PC server. K14b added a Show file action that reveals the newest saved photo or screenshot in the file manager. The screenshot endpoint can crop to the browser window region supplied by the client; display scaling and multi-monitor cases were not fully recorded in the task card.

### Trying the interface without hardware

Run the fake Pi and PC server as described in [Getting started](GETTING_STARTED.md). Add a demo query to the dashboard URL, for example `?demo=disconnected`, to inspect a fixed UI state. Demo states are fixtures, not live robot conditions.

K14's recorded PC test covered keyboard and on-screen controls, rod hold ring, STOP latch, photo saving, link banners, reconnect behaviour, demo fixtures and several screen widths. The task card also lists what was not run; see [tasks/K14.md](tasks/K14.md).

## 5. Message and data flows

- **Control:** browser sends CONTROL while an input is held. One-shot actions use CMD.
- **Telemetry:** the Pi publishes TELEMETRY at 10 Hz. The browser renders current values and state.
- **Events:** the Pi publishes EVENT messages. Events are stored in SQLite and can be replayed after reconnect using SYNC.
- **Video:** camera to FFmpeg to MediaMTX; browser receives WebRTC or MJPEG. The AI consumes JPEG frames, not the H.264 stream.
- **AI:** the worker scores frames only under its configured gates. Three consecutive flagged frames trigger an alert. The operator must judge the alert; it is not an automatic safety decision.
- **Evidence:** photo and screenshot requests are handled by the PC server. Saved files and CSV logs are on the PC.

## 6. Repository map

| Folder | What you will find |
|---|---|
| `common/` | Shared protocol and constants |
| `pi/controller/` | Hardware interface and robot control logic |
| `pi/video/` | FFmpeg and MediaMTX configuration/scripts |
| `pi/ai/` | Detector adapters, rules and worker |
| `pc/server/` | FastAPI app and PC-side services |
| `pc/web/` | Dashboard HTML, CSS and JavaScript |
| `tools/` | Fake Pi, smoke tests, calibration and deployment utilities |
| `tests/` | Pytest and Node.js tests |
| `config/` | Runtime configuration |
| `systemd/` | Linux service definitions |
| `hardware/` | Bill of materials, pin map and power notes |
| `ai/` | Model card and AI development notes; model weights are not committed |
| `docs/` | Design, guides and per-task records |
| `results/` | Measured test reports and supporting evidence |

## 7. Validation boundary

A passing PC test shows that the tested software path behaves as expected in that environment. It does not prove that the Pi's GPIO, camera, motors, servos, Wi-Fi, AI model or physical robot behaves the same way.

Use the evidence levels in [TESTING.md](TESTING.md). For K14, the recorded browser tests were against the fake Pi; real Pi, H.264, Edge, Firefox and AZERTY/Arabic keyboard validation were not recorded in the task card. Do not turn those limitations into claims of hardware validation.
