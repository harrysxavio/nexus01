"""Offline K0 QA for T01; no sprites or animation are created."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image
import numpy as np

EXPECTED = "c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def canonical(im):
    # Ignore hidden RGB of fully transparent pixels.
    a = np.array(im.convert("RGBA"))
    a[a[:, :, 3] == 0] = 0
    return a

def spans(row):
    # Inclusive runs of non-zero alpha, in local pixel coordinates.
    xs = np.flatnonzero(row)
    return [[int(g[0]), int(g[-1])] for g in np.split(xs, np.where(np.diff(xs)>1)[0]+1) if len(g)]

def compare(base, frame):
    d = np.any(base != frame, axis=2)
    return {
        "lower_y66_111_changed_px": int(d[66:].sum()),
        "head_y0_33_changed_px": int(d[:34].sum()),
        "sole_alpha_changed_px": int(np.count_nonzero(base[107,:,3] != frame[107,:,3])),
        "sole_runs_y107_inclusive": spans(frame[107,:,3]),
        "lower_exact_match": bool(not d[66:].any()),
        "head_exact_match": bool(not d[:34].any())
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("--idle")
    parser.add_argument("--candidate", nargs="*", default=[])
    args = parser.parse_args()
    base = Image.open(args.base)
    assert sha(args.base) == EXPECTED and base.size == (96,112) and base.mode == "RGBA"
    a = canonical(base)
    assert base.getchannel("A").getbbox() == (16,4,74,108)
    assert spans(a[107,:,3]) == [[34,44],[60,68]]
    result = {"base_sha256":sha(args.base),"cell":[96,112],
              "bbox_exclusive":list(base.getchannel("A").getbbox()),
              "base_support_rows":{str(y):spans(a[y,:,3]) for y in [104,105,106,107]},
              "reference_self_check":compare(a,a),"historical_diagnostics":{},"candidate_checks":{}}
    if args.idle:
        idle = Image.open(args.idle)
        assert idle.size == (768,112)
        result["idle_sha256"] = sha(args.idle)
        for i in (0,3):
            result["historical_diagnostics"][f"F{i}"] = compare(a,canonical(idle.crop((i*96,0,(i+1)*96,112))))
    for path in args.candidate:
        im = Image.open(path)
        assert im.size == (96,112) and im.mode == "RGBA"
        result["candidate_checks"][str(path)] = compare(a,canonical(im))
    print(json.dumps(result,indent=2))
