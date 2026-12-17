"""Stage the exact RB07 private transfer in a NEW directory; never overwrite mirror."""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, zipfile
ZIP_SHA = '5f841fe8013783e4c9918de006e7bc3266131fbf0d89e260c1548cebe355493c'
def stage(archive, output):
    archive, output = Path(archive), Path(output)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ZIP_SHA:
        raise ValueError('Unexpected archive SHA-256')
    if output.exists():
        raise ValueError('Use a new staging directory; no existing path can be overwritten')
    with zipfile.ZipFile(archive) as z:
        m = json.loads(z.read('transfer-manifest.json'))
        entries = m['files']
        if m['schema'] != 'rb07-private-transfer-v001' or len(entries) != 11:
            raise ValueError('Unexpected transfer manifest')
        names = [e['path'] for e in entries]
        if len(set(names)) != 11 or sorted(z.namelist()) != sorted(['transfer-manifest.json'] + names) or z.testzip() is not None:
            raise ValueError('Unexpected archive members or CRC')
        for e in entries:
            p = PurePosixPath(e['path'])
            if p.is_absolute() or '..' in p.parts or '\\' in e['path'] or p.parts[0] != 'design':
                raise ValueError('Unsafe path')
            raw = z.read(e['path'])
            if len(raw) != e['bytes'] or hashlib.sha256(raw).hexdigest() != e['sha256']:
                raise ValueError('Entry mismatch: ' + e['path'])
        # Every byte is validated before writing; do not use extractall.
        output.mkdir(parents=False, exist_ok=False)
        for e in entries:
            dest = output / e['path']
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as f:
                f.write(z.read(e['path']))
            if hashlib.sha256(dest.read_bytes()).hexdigest() != e['sha256']:
                raise ValueError('Readback mismatch: ' + e['path'])
        (output / 'transfer-manifest.json').write_bytes(z.read('transfer-manifest.json'))
    return {'verified': len(entries), 'status': 'staged_not_received_in_studio'}
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive'); p.add_argument('output')
    a = p.parse_args(); print(json.dumps(stage(a.archive, a.output)))
