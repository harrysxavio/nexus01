// RB08: read-only binding preflight. No runtime or manifest writes.
// Usage: node .agents/skills/rune-boy-studio-playtest/scripts/check_sanctuary_binding.cjs [REPO_ROOT] [ASSET_ROOT]
// With ASSET_ROOT, verify actual mirrored files too; without it, only manifest references are verified.
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const expected = {
  "walk": {
    "path": "design/characters/ursak/bambu/tovan/qa/walk-clean-v015/walk-clean-v015-atlas.png",
    "sha256": "ea1b2d3a521f6e21c1f0bc41913abd07322993fb50540a3930a735a390472b10",
    "dimensions": [
      1152,
      112
    ],
    "cell": [
      96,
      112
    ],
    "pivot": [
      48,
      108
    ],
    "scale": 2,
    "frames": 12,
    "sequence": [
      0,
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8,
      9,
      10,
      11
    ],
    "delays_ms": [
      90,
      90,
      90,
      90,
      90,
      90,
      90,
      90,
      90,
      90,
      90,
      90
    ]
  },
  "rest": {
    "path": "design/characters/ursak/bambu/tovan/qa/rest-fixed-support-v017/rest-fixed-support-v017-atlas.png",
    "sha256": "8d3056785e3c69c6174ddbb49a32874eff80c0807ea2b4465d01f95bd5826e8c",
    "dimensions": [
      384,
      112
    ],
    "cell": [
      96,
      112
    ],
    "pivot": [
      48,
      108
    ],
    "scale": 2,
    "frames": 4,
    "sequence": [
      0,
      1,
      2,
      3
    ],
    "delays_ms": [
      1200,
      220,
      200,
      1300
    ]
  }
};
function audit(sanctuary,a20,expected){
  // Match full revision tuples and timing, not filenames or approval labels.
  const errors=[];
  for(const [name, spec] of Object.entries(expected)){
    const clip=sanctuary.assets?.[name]||{};
    for(const [field,value] of Object.entries(spec))if(JSON.stringify(clip[field])!==JSON.stringify(value))errors.push(`sanctuary.${name}.${field}: expected ${JSON.stringify(value)}, got ${JSON.stringify(clip[field])}`);
  }
  const shared=a20.assets?.tovanWalk||{};
  for(const key of ["path","sha256","dimensions","cell","pivot","scale","frames"])if(JSON.stringify(shared[key])!==JSON.stringify(expected.walk[key]))errors.push(`a20.tovanWalk.${key}: revision/geometry mismatch`);
  if(shared.frame_ms!==90)errors.push("a20.tovanWalk.frame_ms: must be 90");
  return errors;
}
if (require.main === module) {
  const root = path.resolve(process.argv[2] || ".");
  const read = p => JSON.parse(fs.readFileSync(path.join(root,p),"utf8"));
  const errors = audit(read("prototype/runemotion-m01/manifest-sanctuary-v001.json"),read("prototype/runemotion-m01/manifest-mvp-a20-v001.json"),expected);
  if(process.argv[3]) {
    const assets = path.resolve(process.argv[3]);
    for(const [name,spec] of Object.entries(expected)) {
      try { const bytes=fs.readFileSync(path.join(assets,spec.path));
        if(crypto.createHash("sha256").update(bytes).digest("hex")!==spec.sha256) errors.push(name+": asset bytes mismatch");
      } catch(e) { errors.push(name+": asset unavailable: "+e.code); }
    }
  }
  console.log(JSON.stringify({status:errors.length?"FAIL":"PASS",scope:process.argv[3]?"manifest and binary SHA":"manifest only; binary NOT_VERIFIED",errors},null,2));
  process.exitCode = errors.length?1:0;
}
module.exports = {audit,expected};
