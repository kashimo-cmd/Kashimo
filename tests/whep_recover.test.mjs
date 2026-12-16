import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const { afterMjpegError } = createRequire(import.meta.url)("../pc/web/js/whep.js");

test("K25: an MJPEG fallback error goes back to WebRTC", () => {
  assert.equal(afterMjpegError(true), "webrtc");
});

test("K25: the chosen MJPEG mode keeps retrying MJPEG", () => {
  assert.equal(afterMjpegError(false), "mjpeg");
});
