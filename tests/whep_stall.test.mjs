import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const { progress, sampleStats } = createRequire(import.meta.url)("../pc/web/js/whep.js");
const start = { value: -1, at: 0 };

test("a growing counter is never a stall", () => {
  let t = start;
  for (let i = 1; i <= 10; i++) {
    t = progress(t, i, i * 1000, 3000);
    assert.equal(t.stalled, false);
  }
});

test("a counter that does not move for over 3 s is a stall", () => {
  let t = progress(start, 5, 0, 3000);
  t = progress(t, 5, 3000, 3000);
  assert.equal(t.stalled, false);
  t = progress(t, 5, 3001, 3000);
  assert.equal(t.stalled, true);
});

test("no counter from the browser is never a stall", () => {
  let t = start;
  for (let i = 1; i <= 10; i++) t = progress(t, null, i * 1000, 3000);
  assert.equal(t.stalled, false);
});

test("sampleStats reads framesDecoded, else bytesReceived, else null", async () => {
  const conn = (reports) => ({ getStats: async () => new Map(reports.map((r, i) => [i, r])) });
  assert.equal(await sampleStats(conn([{ type: "inbound-rtp", kind: "video", framesDecoded: 42, bytesReceived: 9 }])), 42);
  assert.equal(await sampleStats(conn([{ type: "inbound-rtp", kind: "video", bytesReceived: 9 }])), 9);
  assert.equal(await sampleStats(conn([{ type: "inbound-rtp", kind: "audio", framesDecoded: 1 }])), null);
  assert.equal(await sampleStats({ getStats: async () => { throw new Error("x"); } }), null);
});
