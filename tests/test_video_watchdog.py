"""K25: pipeline.sh kills an ffmpeg that stops writing frames (camera unplugged) and starts a new one."""
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash")

FAKE_FFMPEG = """#!/usr/bin/env bash
# fake ffmpeg: log the start, write one frame to the last argument, then hang like ffmpeg on a dead camera
echo start >> "$FAKE_LOG"
for a in "$@"; do last="$a"; done
echo jpg > "$last"
sleep 1000
"""


@pytest.mark.skipif(BASH is None or sys.platform == "win32", reason="needs bash and POSIX signals (Linux CI, the Pi)")
def test_hung_ffmpeg_is_killed_and_restarted(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    ff = bin_dir / "ffmpeg"
    ff.write_text(FAKE_FFMPEG)
    ff.chmod(0o755)
    log = tmp_path / "starts.log"
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "FAKE_LOG": str(log),
           "FRAMES_DIR": str(tmp_path / "frames"), "STALE_S": "2"}
    proc = subprocess.Popen([BASH, "pi/video/pipeline.sh", "--test-source"], cwd=ROOT, env=env,
                            stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and (not log.exists() or log.read_text().count("start") < 2):
            time.sleep(0.2)
        assert log.exists() and log.read_text().count("start") >= 2, "ffmpeg was not restarted"
    finally:
        os.killpg(proc.pid, signal.SIGKILL)
        err = proc.communicate(timeout=10)[1]
    assert "no frame for 2 s" in err and "ffmpeg exited (killed)" in err
