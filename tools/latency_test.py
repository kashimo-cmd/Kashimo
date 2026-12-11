"""Command round trip and watchdog time against the controller or fake_pi (design T3). Prints one JSON line.

Sends CONTROL with all keys at zero, so nothing is driven. Close the dashboard first: its heartbeat
would keep the watchdog fed. Run: python tools/latency_test.py [--url ws://<pi ip>:8765/ws]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import aiohttp  # noqa: E402  (on both the Pi and the PC)
import numpy as np  # noqa: E402

from common import protocol as P  # noqa: E402

WAIT_S = 2.0


def control(seq: int) -> str:
    return P.encode(P.Control(seq=seq, ts=time.time(), drive=P.DriveCmd(fwd=0, turn=0),
                              head=P.HeadCmd(pan=0, tilt=0)))


async def telemetry(ws, ok) -> P.Telemetry:
    """First TELEMETRY for which ok() is true."""
    async with asyncio.timeout(WAIT_S):
        while True:
            frame = await ws.receive()
            if frame.type != aiohttp.WSMsgType.TEXT:
                raise ConnectionError("connection closed")
            msg = P.decode(frame.data)
            if isinstance(msg, P.Telemetry) and ok(msg):
                return msg


async def run(url: str, count: int) -> dict:
    times = []
    async with aiohttp.ClientSession() as session, session.ws_connect(url) as ws:
        for seq in range(1, count + 1):
            t0 = time.perf_counter()
            await ws.send_str(control(seq))
            await telemetry(ws, lambda m, s=seq: m.hb_seq == s)
            times.append((time.perf_counter() - t0) * 1000)
            await asyncio.sleep(0.1)
        await ws.send_str(control(count + 1))  # last heartbeat, then silence
        t0 = time.perf_counter()
        try:
            await telemetry(ws, lambda m: m.state == "LINK_LOST")
            watchdog = round((time.perf_counter() - t0) * 1000)
        except TimeoutError:
            watchdog = None
    return {"count": count, "rtt_ms_avg": round(float(np.mean(times)), 1),
            "rtt_ms_p95": round(float(np.percentile(times, 95)), 1), "rtt_ms_max": round(max(times), 1),
            "link_lost_after_ms": watchdog}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Round trip and watchdog time")
    ap.add_argument("--url", default="ws://127.0.0.1:8765/ws")
    ap.add_argument("--count", type=int, default=50)
    a = ap.parse_args(argv)
    try:
        out = asyncio.run(run(a.url, max(a.count, 1)))
    except (OSError, TimeoutError, aiohttp.ClientError) as exc:
        print(f"no answer from {a.url}: {exc or type(exc).__name__}", file=sys.stderr)
        return 1
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
