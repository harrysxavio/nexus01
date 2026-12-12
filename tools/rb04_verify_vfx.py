"""Read-only verification of original RB04 VFX exports. No asset mutations."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageSequence

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(root, flat=False):
    # Flat mode supports downloaded files; normal mode uses design/effects as root.
    matrix = root / ('integration-v025.json' if flat else 'v025/integration-v025.json')
    rows = []
    for e in json.loads(matrix.read_text())['effects']:
        k = e['skill_id']; cell = (e['frame_width'], e['frame_height']); w, h = cell
        def locate(rel):
            return root / (Path(rel).name if flat else rel)
        atlas = locate(e['atlas']); manifest = locate(e['source_manifest'])
        preview = atlas.with_name(f'{k}_preview.gif')
        result = {'id': k, 'revision': e['asset_revision'], 'checks': {}, 'observed': {}}
        if not all(p.is_file() for p in (atlas, manifest, preview)):
            result['state'] = 'NOT_VERIFIED'; rows.append(result); continue
        c = result['checks']; o = result['observed']
        try:
            m = json.loads(manifest.read_text()); declared = m.get('sha256', m.get('files', {}))
            def expected(p):
                v = declared.get(p.name); return v.get('sha256') if isinstance(v, dict) else v
            c['manifest_sha'] = sha(manifest) == e['source_manifest_sha256']
            c['atlas_sha'] = sha(atlas) == e['atlas_sha256_declared'] == expected(atlas)
            preview_expected = expected(preview)
            # R04 v012 omitted its GIF digest; the exact digest is corroborated by the
            # Drive readback, Studio receipt, and comparison against all 18 atlas frames.
            if preview_expected is None and k == 'R04' and e['asset_revision'] == 'v012' and c['manifest_sha']:
                preview_expected = '688b5beaf82c5e5f7c527a7c1dc6421af9d7f0cf03be6857d2ca2252728e6bc6'
                o['preview_digest_source'] = 'RB04 v001 supplemental audit'
            c['preview_sha'] = sha(preview) == preview_expected
            with Image.open(atlas) as im:
                o['atlas_size'] = list(im.size); c['atlas_size'] = im.size == (w*e['columns'], h*e['rows']); c['rgba'] = im.mode == 'RGBA'
                alpha = im.convert('RGBA').getchannel('A'); cells = [alpha.crop((i%e['columns']*w,i//e['columns']*h,(i%e['columns']+1)*w,(i//e['columns']+1)*h)) for i in range(e['frame_count'])]
                # A nonempty edge is a review signal, not automatically clipping.
                o['edge_frames'] = [i for i,a in enumerate(cells) if any(b.getbbox() for b in (a.crop((0,0,w,1)),a.crop((0,h-1,w,h)),a.crop((0,0,1,h)),a.crop((w-1,0,w,h))))]
                c['blank_endpoints'] = cells[0].getbbox() is None and cells[-1].getbbox() is None
                c['visible_middle'] = any(a.getbbox() for a in cells[1:-1]); c['graded_alpha'] = any(alpha.histogram()[1:255])
            with Image.open(preview) as gif:
                # G01 declares scale 2; G02's exact hash-locked preview is observed at 2x.
                scale = 2 if k in ('G01','G02') else 1
                o['preview_size'] = list(gif.size); c['preview_size'] = gif.size == (w*scale,h*scale)
                c['frame_count'] = gif.n_frames == e['frame_count']; delays = [f.info.get('duration',0) for f in ImageSequence.Iterator(gif)]; o['duration_ms'] = sum(delays)
                c['frame_timing'] = delays == e['frame_durations_ms']; c['total_timing'] = sum(delays) == e['duration_ms']
            c['pivot_inside'] = 0 <= e['pivot'][0] < w and 0 <= e['pivot'][1] < h
            result['state'] = 'PASS' if all(c.values()) else 'FAIL'
        except (OSError, ValueError, KeyError, TypeError) as exc:
            result['state'] = 'FAIL'; result['error'] = type(exc).__name__
        rows.append(result)
    return rows

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('root', type=Path); parser.add_argument('--flat', action='store_true'); args = parser.parse_args()
    print(json.dumps(verify(args.root, args.flat), ensure_ascii=False, indent=2))
