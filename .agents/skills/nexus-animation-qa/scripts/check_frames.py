"""Check exported animation frames without claiming visual or device QA.
Requires Pillow. Provide individual PNGs in playback order.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image


def inspect_frames(paths, width, height, pivot):
    """Return mechanical results; edge pixels and duplicates need review."""
    errors, warnings, frames, seen = [], [], [], {}
    if not (0 <= pivot[0] < width and 0 <= pivot[1] < height):
        errors.append("Pivot is outside the frame")
    for path in paths:
        path = Path(path)
        try:
            with Image.open(path) as img:
                if img.format != 'PNG' or img.size != (width, height):
                    errors.append(f"{path}: expected PNG {width}x{height}")
                if 'A' not in img.getbands() and 'transparency' not in img.info:
                    errors.append(f"{path}: missing alpha/transparency")
                rgba = img.convert('RGBA')
                alpha = rgba.getchannel('A')
                bounds = alpha.getbbox()
                if not bounds:
                    errors.append(f"{path}: empty frame")
                elif bounds == (0, 0, img.width, img.height) or any((bounds[0] == 0, bounds[1] == 0, bounds[2] == img.width, bounds[3] == img.height)):
                    warnings.append(f"{path}: opaque pixels touch cell boundary; inspect clipping")
                pixels_hash = hashlib.sha256(rgba.tobytes()).hexdigest()
                if pixels_hash in seen:
                    warnings.append(f"{path}: identical pixels to {seen[pixels_hash]}; confirm intentional hold")
                seen[pixels_hash] = str(path)
                frames.append({'file': str(path), 'size': list(img.size), 'alpha_bbox': bounds, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'decoded_rgba_bytes': img.width * img.height * 4})
        except (OSError, ValueError) as exc:
            errors.append(f"{path}: {exc}")
    return {'mechanical_status': 'FAIL' if errors else 'PASS_WITH_REVIEW' if warnings else 'PASS', 'visual_status': 'NOT_VERIFIED', 'hardware_status': 'NOT_VERIFIED', 'pivot_declared': pivot, 'frame_count': len(frames), 'decoded_rgba_bytes': sum(f['decoded_rgba_bytes'] for f in frames), 'errors': errors, 'warnings': warnings, 'frames': frames}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', nargs=2, type=int, required=True, metavar=('W', 'H'))
    parser.add_argument('--pivot', nargs=2, type=int, required=True, metavar=('X', 'Y'))
    parser.add_argument('frames', nargs='+', help='PNG paths in playback order')
    args = parser.parse_args()
    if min(args.size) <= 0:
        parser.error('Frame dimensions must be positive')
    report = inspect_frames(args.frames, *args.size, args.pivot)
    print(json.dumps(report, indent=2))
    return 1 if report['errors'] else 2 if report['warnings'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
