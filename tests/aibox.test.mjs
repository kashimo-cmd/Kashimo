import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const A = createRequire(import.meta.url)("../pc/web/js/aibox.js");

test("box follows the letterboxed picture", () => {
  assert.deepEqual(A.place([0.5, 0.5, 0.25, 0.25], 1280, 720, 640, 480), { left: 320, top: 240, width: 160, height: 90 });
  assert.equal(A.place(undefined, 1280, 720, 640, 480), null);
  assert.equal(A.place([0, 0, 1, 1], 0, 0, 640, 480), null);
});

test("old, delayed or moved alerts are not drawn", () => {
  const ev = { ts: 100, pan: 90, tilt: 90, s: 0, data: {} };
  const t = { ts: 101, pan: 90, tilt: 90, s: 0 };
  assert.equal(A.fresh(ev, t), true);
  assert.equal(A.fresh(ev, { ...t, ts: 100 + A.HOLD_S + 1 }), false);
  assert.equal(A.fresh(ev, { ...t, pan: 95 }), false);
  assert.equal(A.fresh({ ...ev, data: { delayed: true } }, t), false);
  assert.equal(A.label({ class: "Scratch", score: 0.912 }), "Scratch 0.91");
});
