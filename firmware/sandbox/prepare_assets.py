"""Pack existing approved/pilot PNGs into fixed-size RGB565 LE sandbox files.
No source edits, no network access, no formatting, no deletion.
Install Pillow in ordinary Python: python -m pip install Pillow
"""
from pathlib import Path
import argparse
import struct
from PIL import Image

W, H = 410, 502
SOURCES = {
    "posada_day.rgb565": "posada-dia-410x502.png",
    "posada_night.rgb565": "posada-noche-410x502.png",
    "tovan.rgb565": "base-v014.png",
    "g01.rgb565": "G01_posada_dia.png",
}

def convert(path):
    # Preserve the original scene framing; never resize full scenes silently.
    with Image.open(path) as original:
        if path.name == "base-v014.png":
            if original.size != (96, 112):
                raise ValueError("Unexpected Tovan base dimensions")
            actor = original.convert("RGBA").resize((192, 224), Image.Resampling.NEAREST)
            im = Image.new("RGBA", (W, H), (16, 26, 20, 255))
            im.alpha_composite(actor, ((W - 192) // 2, 100))
        else:
            if original.size != (W, H):
                raise ValueError(f"Unexpected dimensions for {path.name}: {original.size}")
            im = original
        rgb = im.convert("RGB")
        return b"".join(struct.pack("<H", ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3))
                        for r, g, b in rgb.getdata())

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--sd", required=True, type=Path)
    args = p.parse_args()
    if not args.source.is_dir() or not args.sd.is_dir():
        p.error("Source and destination root must exist")
    out = args.sd / "runeboy" / "sandbox"
    # Validate all available sources before writing anything.
    converted = {}
    for name, src in SOURCES.items():
        candidates = list(args.source.rglob(src))
        if not candidates:
            print(f"OPTIONAL MISSING: {src}")
            continue
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous source: {src}; use a clean input folder")
        data = convert(candidates[0])
        if len(data) != W * H * 2:
            raise ValueError("Invalid output size")
        converted[name] = data
    if not converted:
        p.error("No matching source PNGs found")
    out.mkdir(parents=True, exist_ok=True)
    for name, data in converted.items():
        target = out / name
        temp = out / (name + ".tmp")
        temp.write_bytes(data)
        temp.replace(target)
        print(f"OK {target} ({len(data)} bytes)")
    print(f"{len(converted)}/{len(SOURCES)} assets prepared; absent files are optional.")

if __name__ == "__main__":
    main()
