"""RB08 Sprite-First assembly: exact inputs, shared scale, explicit anchors.

Build QA atlas + receipt, never approve art or change a runtime manifest.
Usage: python assemble_sprite_keys.py SPEC.json SOURCE_ROOT OUTPUT_DIR
"""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from PIL import Image


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair(value, label, positive=False):
    if not isinstance(value, list) or len(value) != 2 or any(type(n) is not int for n in value):
        raise ValueError(f'{label}: expected two integers')
    if positive and min(value) <= 0:
        raise ValueError(f'{label}: dimensions must be positive')
    return tuple(value)


def round_half_up(n):
    # One common rational scale; round coordinates consistently, including negatives.
    return (2 * n.numerator + n.denominator) // (2 * n.denominator)


def assemble(spec, root):
    root = Path(root).resolve()
    w, h = pair(spec['cell'], 'cell', True)
    tx, ty = pair(spec['pivot'], 'pivot')
    if not (0 <= tx <= w and 0 <= ty <= h):
        raise ValueError('pivot outside output cell')
    num, den = pair(spec['uniform_scale'], 'uniform_scale', True)
    scale = Fraction(num, den)
    policy = spec['alpha_policy']
    if policy not in ('binary', 'preserve'):
        raise ValueError('unsupported alpha_policy')
    frames = spec['frames']
    if not isinstance(frames, list) or not frames or len(frames) > 128:
        raise ValueError('expected 1..128 complete source poses')
    sequence, delays = spec['sequence'], spec['delays_ms']
    if not sequence or len(sequence) != len(delays) or any(type(i) is not int or not 0 <= i < len(frames) for i in sequence):
        raise ValueError('sequence references invalid frames or timing length mismatch')
    if any(type(ms) is not int or ms <= 0 for ms in delays):
        raise ValueError('delays_ms must be positive integers')
    atlas = Image.new('RGBA', (w * len(frames), h))
    receipts, cache = [], {}
    for i, frame in enumerate(frames):
        path = (root / frame['path']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('source outside authorized root')
        if path not in cache:
            got = sha(path)
            with Image.open(path) as im:
                if im.mode != 'RGBA':
                    raise ValueError('source must be RGBA, not inferred transparency')
                cache[path] = (got, im.copy())
        got, source = cache[path]
        if got != frame['sha256']:
            raise ValueError(f'frame {i}: source SHA mismatch')
        rect = frame['rect']
        if len(rect) != 4 or any(type(n) is not int for n in rect):
            raise ValueError('rect must contain four integers')
        x0, y0, x1, y1 = rect
        if not (0 <= x0 < x1 <= source.width and 0 <= y0 < y1 <= source.height):
            raise ValueError(f'frame {i}: rect outside source')
        pose = source.crop(tuple(rect))
        px, py = pair(frame['source_pivot'], 'source_pivot')
        if not (0 <= px <= pose.width and 0 <= py <= pose.height):
            raise ValueError('source_pivot outside complete pose rectangle')
        alpha = pose.getchannel('A')
        if policy == 'binary' and any(alpha.histogram()[1:255]):
            raise ValueError(f'frame {i}: non-binary source alpha')
        if alpha.getbbox() is None:
            raise ValueError(f'frame {i}: empty pose')
        # NEVER use each pose's visible bounding box to choose its scale.
        # A crouch must stay lower than standing. Resize the full authored cell.
        sw, sh = (round_half_up(Fraction(n) * scale) for n in pose.size)
        if min(sw, sh) <= 0:
            raise ValueError('scaled cell is empty')
        scaled = pose if scale == 1 else pose.resize((sw, sh), Image.Resampling.NEAREST)
        ox = tx - round_half_up(Fraction(px) * scale)
        oy = ty - round_half_up(Fraction(py) * scale)
        bx0, by0, bx1, by1 = scaled.getchannel('A').getbbox()
        bbox = [ox + bx0, oy + by0, ox + bx1, oy + by1]
        if bbox[0] < 0 or bbox[1] < 0 or bbox[2] > w or bbox[3] > h:
            raise ValueError(f'frame {i}: opaque pixels outside cell {bbox}; no auto-shrink')
        cell = Image.new('RGBA', (w, h))
        # Paste without alpha mask: exact RGBA at unit scale, including transparent RGB.
        cell.paste(scaled, (ox, oy))
        atlas.paste(cell, (i * w, 0))
        receipts.append({'frame': i, 'path': frame['path'], 'sha256': got,
                         'source_rect': rect, 'source_pivot': [px, py],
                         'offset': [ox, oy], 'visible_bbox': bbox,
                         'scaled_rect_dimensions': [sw, sh]})
    return atlas, {'scope': 'QA assembly only; not a Visual Lock or perceptual approval',
                   'cell': [w, h], 'pivot': [tx, ty], 'uniform_scale': [num, den],
                   'alpha_policy': policy, 'sequence': sequence, 'delays_ms': delays,
                   'duration_ms': sum(delays), 'frames': receipts,
                   'visual_lock': 'NOT_VERIFIED', 'perceptual': 'NOT_VERIFIED',
                   'runtime': 'NOT_VERIFIED'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    parser.add_argument('source_root', type=Path)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    atlas, receipt = assemble(spec, args.source_root)
    # Refuse overwrite and write only to a dedicated QA directory.
    args.output_dir.mkdir(parents=True, exist_ok=False)
    target = args.output_dir / 'qa-atlas.png'
    atlas.save(target, optimize=False)
    receipt['atlas'] = {'path': target.name, 'sha256': sha(target),
                        'dimensions': list(atlas.size), 'bytes': target.stat().st_size}
    (args.output_dir / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt['atlas']))


if __name__ == '__main__':
    main()
