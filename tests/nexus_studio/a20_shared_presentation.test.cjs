/* Regression: execute the actual shared renderer with a recording canvas.
 * Does not claim perceptual validation or modify saved RM09 state. */
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const timing = require("../../tools/nexus-studio/static/a20-timing.js");
const source = fs.readFileSync(path.join(__dirname, "../../tools/nexus-studio/static/a20-combat-presentation.js"), "utf8");

function probe(elapsed, status = "ok", withFront = true) {
  const calls = [];
  const context = (record = false) => ({
    drawImage(image, ...args) { if (record) calls.push([image.key, ...args]); },
    save() {}, restore() {}, beginPath() {}, rect() {}, clip() {}, clearRect() {}, fillRect() {},
    createLinearGradient() { return { addColorStop() {} }; }
  });
  const front = { key: "front-buffer", getContext: () => context() };
  const mask = { key: "mask-buffer", getContext: () => context() };
  const win = { NexusA20Timing: timing };
  Function("window", "document", source)(win, {});
  const keys = ["tovanT01", "hilanderaK0", "g01", ...(withFront ? ["g01Front"] : [])];
  const images = Object.fromEntries(keys.map(key => [key, { key, complete: true, naturalWidth: 1000 }]));
  const manifest = { assets: { tovanT01: { cell: [96,112] }, hilanderaK0: { cell: [224,192] },
      g01: { cell: [160,160], grid: [6,3] } },
    g01_depth: { state: "candidate_verified", binding: { timing: { effect_frame_delays_ms: Array(18).fill(100) } } } };
  const snapshot = { revision: 1 };
  const result = { status, snapshot, trace: ["commit_ok","readback_ok"], event: {
    revision: 1, persisted: true, storage_receipt_valid: true, campaign_write: false,
    battle_event: { raider_action: "defend", guide_intervention: "G01", barrier_applied: true,
      cost_applied: 1, effect_cues: ["VFX_G01"] } } };
  const rendered = win.NexusA20CombatPresentation.render(context(true), {
    result, snapshot, manifest, images, elapsed, effectElapsed: elapsed, now: 1000,
    g01Buffers: { front, mask }
  });
  return { guide: rendered.guide, calls };
}

test("G01 traverses its authored atlas and composites rear, actors, front in order", () => {
  for (const [time, expected] of [[0,0],[100,1],[250,2],[600,6],[1799,17]]) {
    const { guide, calls } = probe(time);
    assert.equal(guide.frame, expected);
    assert.equal(calls[0][1], (expected % 6) * 160);
    assert.equal(calls[0][2], Math.floor(expected / 6) * 160);
    assert.deepEqual(calls.map(x => x[0]), ["g01","hilanderaK0","tovanT01","front-buffer"]);
  }
});

test("G01 rejects pre-start, completed and replay receipts; missing front stays rear-only", () => {
  for (const [time, status] of [[-1,"ok"],[1800,"ok"],[250,"replay"]]) {
    const { guide, calls } = probe(time, status);
    assert.equal(guide.active, false);
    assert.deepEqual(calls.map(x => x[0]), ["hilanderaK0","tovanT01"]);
  }
  const { guide, calls } = probe(250, "ok", false);
  assert.equal(guide.active, true);
  assert.equal(guide.front, false);
  assert.deepEqual(calls.map(x => x[0]), ["g01","hilanderaK0","tovanT01"]);
});
