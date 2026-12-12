#!/usr/bin/env python3
"""RB05: reproduce four static A01 expression candidates; no runtime changes.

Example: python tools/runemotion-m01/build_a01_contextual_portraits.py
         --sources /path/to/design/npcs/a01-portrait-candidates-v001 --out /new/qa
Reference environment: OpenCV 4.13.0, NumPy 2.3.5, Pillow 12.3.0.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

SOURCE_HASHES = {
    "maela": "d7d238edec081b32238f5292b33a1e2851dfcb30e00d4f778738cfc3eef050e1",
    "ivar": "41a1cc6df88c07f61c2ad1450a2d467eaa4ea4dad1d9dabf086b044d99069adc",
}
# Coordinates and displacements in the 444px diagnostic view, not in runtime.
PLANS = {
    "maela": {
        "cordial": [(253,211,25,13,0,-8),(276,219,24,11,0,2),(303,217,12,10,0,-2),(236,165,24,12,0,-2),(236,135,30,11,0,-2)],
        "seria": [(253,211,25,13,0,9),(277,219,25,10,0,-2),(259,140,15,10,0,6),(229,134,18,10,0,-1),(302,136,14,12,0,4),(240,155,20,8,0,2)],
    },
    "ivar": {
        "reconocimiento": [(272,103,26,16,0,-7),(273,128,20,10,0,4),(363,108,12,12,0,-3),(287,172,34,13,0,3)],
        "incertidumbre": [(298,101,16,13,0,-6),(256,102,19,13,0,3),(269,114,25,10,0,2),(277,170,27,12,0,6),(348,164,19,11,0,-2)],
    },
}
EXPECTED = {
    "maela-cordial": ("185fe9f96d3051978ba397a9a8c44ea850a64e99b8ee3002767f55c5c77658af","9938f51ddf50ff439d102c6b4a7e7f5637f9cdcd3b015d3f0a60cf0f4d5b56ba","0ac1422282d7d445bb520cc34496fc835b4b7666f152d8b71966a96b2fd59b38",10664),
    "maela-seria": ("40877299d840c24b005c23a5d4c96a1167870b430d034ca16849b35a8bf8ba42","90a9a9e1572dcbec01679f8cea6eae1e70095041d657ffe392e538c8bad0bb89","69d483f3770a3837dbd2ba4e00a2edab5c24f73eb6e21362d558eacfc544fc9b",10306),
    "ivar-reconocimiento": ("e35903ad63e6ab69b8e7041b973159c4d36f679697ac29f32123e26c229206f1","4bdbfae7e9648bb9a82161e35be48789ec90bdc26214f6b248411d84db59ffb4","668aad63f8fce5298a0f8ee9e57504b9fbbd24ba9374419cc9c76807ae1309f0",11302),
    "ivar-incertidumbre": ("4d0a02391b07cf13c1f554cd18d4b9020d4308ed94390d455992c4a03ffa7e23","2432bc862ccaec596e17d862bd985d5bd20a98253ba7cddc88b8b62b7b09fb53","2e7890ee5084e3bcc9a695cf7f61a238f2eaad10831a30742ca81b708e146bb7",10853),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encode_png(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()

def build(original, controls):
    # Smooth inverse remapping in bounded facial ellipses; keep all outside pixels.
    h, w = original.shape[:2]
    s = w / 444
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    dx = np.zeros((h,w), np.float32)
    dy = dx.copy()
    mask = np.zeros((h,w), bool)
    for cx, cy, rx, ry, tx, ty in controls:
        radius = ((xx-cx*s)/(rx*s))**2 + ((yy-cy*s)/(ry*s))**2
        weight = np.maximum(1-radius, 0)**2
        dx += tx*s*weight
        dy += ty*s*weight
        mask |= radius < 1
    result = cv2.remap(original, xx-dx, yy-dy, cv2.INTER_NEAREST,
                       borderMode=cv2.BORDER_REPLICATE)
    result[~mask] = original[~mask]
    changed = np.any(result != original, axis=2)
    if np.any(changed & ~mask):
        raise RuntimeError("Unapproved edit outside the local facial support")
    return result, changed

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    # Do not modify source files. All hashes must pass before any new files are written.
    pending = []
    summary = []
    for name, variants in PLANS.items():
        source = args.sources / f"{name}-portrait-neutral-master-candidate-v001.png"
        data = source.read_bytes()
        if sha(data) != SOURCE_HASHES[name]:
            raise RuntimeError(f"Source hash mismatch: {name}")
        original = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        if original.shape != (887,887,3):
            raise RuntimeError(f"Source dimensions mismatch: {name}")
        for variant, controls in variants.items():
            result, changed = build(original, controls)
            image = Image.fromarray(result)
            encoded = [encode_png(image),
                       encode_png(image.resize((128,128), Image.Resampling.LANCZOS)),
                       encode_png(Image.fromarray(changed.astype("uint8")*255))]
            expected = EXPECTED[f"{name}-{variant}"]
            observed = tuple(sha(x) for x in encoded)
            if observed != expected[:3] or int(changed.sum()) != expected[3]:
                raise RuntimeError(f"Candidate mismatch: {name}-{variant}; check versions")
            stem = f"{name}-portrait-{variant}-v001"
            for suffix, binary in zip(("-master.png","-128.png","-diff-mask.png"),encoded):
                pending.append((args.out / (stem+suffix),binary))
            summary.append({"actor":name,"variant":variant,"changed_pixels":int(changed.sum()),"sha256":list(observed),"outside_mask_exact":True})
    for path, binary in pending:
        if path.exists() and path.read_bytes() != binary:
            raise RuntimeError(f"Refusing overwrite of differing output: {path.name}")
    args.out.mkdir(parents=True, exist_ok=True)
    for path, binary in pending:
        if not path.exists():
            path.write_bytes(binary)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
