const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { frameAt, presentsTransientBattle } = require("../../tools/nexus-studio/static/a20-timing.js");

const root = path.resolve(__dirname, "../..");
const battleManifest = JSON.parse(fs.readFileSync(path.join(root, "prototype/runemotion-m01/manifest-mvp-a20-v001.json"), "utf8"));
const actionManifest = JSON.parse(fs.readFileSync(path.join(root, "prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json"), "utf8"));

test("Tovan strike follows the atlas-authored anticipation, action and recovery timing", () => {
  const { sequence, frame_durations_ms } = battleManifest.assets.tovanBattleAttack;
  assert.deepEqual([0, 259, 260, 959, 960, 1459, 1460].map(t => frameAt(sequence, frame_durations_ms, t)), [
    { frame: 0, index: 0, done: false, duration: 1460 },
    { frame: 0, index: 0, done: false, duration: 1460 },
    { frame: 1, index: 1, done: false, duration: 1460 },
    { frame: 1, index: 1, done: false, duration: 1460 },
    { frame: 2, index: 2, done: false, duration: 1460 },
    { frame: 2, index: 2, done: false, duration: 1460 },
    { frame: 2, index: 2, done: true, duration: 1460 },
  ]);
});

test("evade and defend use their own complete return-to-support timing", () => {
  for (const action of ["evade", "defend"]) {
    const cue = actionManifest.actions[action];
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms - 1).done, false);
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms).done, true);
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms).frame, cue.sequence.at(-1));
  }
});

test("idempotent readback does not replay transient combat animation", () => {
  const event = { battle_event: { raider_action: "strike" } };
  assert.equal(presentsTransientBattle({ status: "ok", event }), true);
  assert.equal(presentsTransientBattle({ status: "replay", event }), false);
  assert.equal(presentsTransientBattle({ status: "ok", event: {} }), false);
});
