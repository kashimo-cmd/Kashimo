/* K21: box and class name over the live video after an ALERT_DEFECT. The region is approximate (classifier occlusion test).
   The video element is not touched. The box goes away after HOLD_S, or at once when the robot or head moves. */
(function (root) {
  "use strict";
  const HOLD_S = 8, MOVED = { pan: 1, tilt: 1, s: 0.02 };
  const num = (v) => typeof v === "number" && Number.isFinite(v);

  /* Box fractions -> pixels in a view that shows the picture with object-fit: contain. null = no usable box. */
  function place(box, mediaW, mediaH, viewW, viewH) {
    if (!Array.isArray(box) || box.length !== 4 || !box.every(num) || !(mediaW > 0 && mediaH > 0)) return null;
    const k = Math.min(viewW / mediaW, viewH / mediaH), w = mediaW * k, h = mediaH * k;
    return { left: (viewW - w) / 2 + box[0] * w, top: (viewH - h) / 2 + box[1] * h, width: box[2] * w, height: box[3] * h };
  }

  const label = (d) => (d.class || "Defect") + (num(d.score) ? " " + d.score.toFixed(2) : "");

  /* ev = the alert, t = newest telemetry. Both ts are Pi time, so old alerts replayed after a reload are not drawn. */
  function fresh(ev, t) {
    if (!ev || !t || (ev.data && ev.data.delayed) || t.ts - ev.ts > HOLD_S) return false;
    return Object.keys(MOVED).every((k) => !num(ev[k]) || !num(t[k]) || Math.abs(t[k] - ev[k]) <= MOVED[k]);
  }

  function init(doc) {
    const el = doc.getElementById("ai-box");
    if (!el) return;
    let ev = null;
    const hide = () => el.setAttribute("hidden", "");
    doc.addEventListener("kashimo-event", (e) => { if (e.detail.kind === "ALERT_DEFECT") ev = e.detail; });
    doc.addEventListener("kashimo-telemetry", (e) => {
      const cur = e.detail, video = doc.getElementById("video");
      if (!ev || !cur.t || cur.conn !== "connected" || video.getAttribute("data-state") !== "live") { hide(); return; }
      if (!fresh(ev, cur.t)) { if (cur.t.ts >= ev.ts) ev = null; hide(); return; }
      const cam = doc.getElementById("cam"), img = doc.getElementById("cam-img");
      const m = cam.hidden ? img : cam, d = ev.data || {};
      const p = place(d.box, m.videoWidth || m.naturalWidth, m.videoHeight || m.naturalHeight, video.clientWidth, video.clientHeight);
      Object.assign(el.style, p ? { left: p.left + "px", top: p.top + "px", width: p.width + "px", height: p.height + "px" }
        : { left: "8px", top: "40px", width: "0", height: "0" });
      el.toggleAttribute("data-nobox", !p);
      el.firstElementChild.textContent = label(d) + (p ? " (approx. area)" : "");
      el.removeAttribute("hidden");
    });
  }

  const api = { HOLD_S, place, label, fresh };
  root.KashimoAiBox = api;
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root.document) init(root.document);
})(typeof window !== "undefined" ? window : globalThis);
