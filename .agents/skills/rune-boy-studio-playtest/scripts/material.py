"""Read-only preflight. No generation, writes, API or promotion."""
from pathlib import Path
import argparse, hashlib, json
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[4]
RM = ROOT / 'prototype/runemotion-m01'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def check(condition, why):
    if not condition:
        raise ValueError(why)

def image(root, row):
    path = (root / row['path']).resolve()
    check(path.is_relative_to(root.resolve()), 'fuera del espejo')
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == row['sha256'], 'SHA ' + path.name)
    check(len(data) == row['bytes'], 'bytes ' + path.name)
    with Image.open(path) as im:
        check(list(im.size) == row['dimensions'], 'lienzo ' + path.name)
        return im.convert('RGBA')

def expression(drive):
    cast = load(RM / 'manifest-character-review-v001.json')['assets']
    record = next(x for x in load(ROOT / 'design/studio/overrides/rb05-a01-expressions-v001.json')['records']
                  if x['record_id']=='RB05-005:expression:cordial:v001')
    master = cast['maela-neutral-candidate-master']
    check(master['sha256'] in record['dependencies'][0]['relation'], 'linaje de Maela')
    a = image(drive, master)
    b = image(drive, next(x for x in record['artifacts'] if x['role']=='pose'))
    check(a.size == b.size, 'perspectiva y escala requieren revisión')
    delta = ImageChops.difference(a,b)
    region = delta.convert('RGB').getbbox()
    check(region, 'expresión idéntica')
    return dict(master=master['sha256'], changed_box=region, alpha_changed=bool(delta.getchannel('A').getbbox()))

def motion(studio):
    data = load(RM / 'manifest-mvp-a20-action-candidates-v001.json')
    report = {}
    for name, action in data['actions'].items():
        row = data['assets'][action['asset']]
        check(row['source_sha256']==data['visual_lock']['sha256'], 'fuente de la acción')
        atlas = image(studio,row)
        w,h = action['cell']
        frames, delays = action['sequence'], action['frame_durations_ms']
        check(len(frames)==len(delays) and min(delays)>0 and sum(delays)==action['duration_ms'], 'reloj')
        check(atlas.height==h and atlas.width%w==0 and min(frames)>=0 and (max(frames)+1)*w<=atlas.width, 'índices')
        cells = [atlas.crop((i*w,0,(i+1)*w,h)) for i in frames]
        check(all(c.getbbox() for c in cells) and len({c.tobytes() for c in cells})>1, 'poses vacías o idénticas')
        check(cells[0].tobytes()==cells[-1].tobytes(), 'sin retorno a reposo')
        report[name]=dict(ms=sum(delays), anchor=action['anchor'],pivot=action['pivot'])
    return report

def barrier(drive):
    data = load(ROOT/'design/effects/g01-depth-binding-v003.json')
    b = data['binding']
    rear = image(drive,data['original'])
    front = image(drive,next(a for a in data['artifacts'] if a['artifact_id']==b['front_artifact_id']))
    w,h=b['effect_cell']
    delays=b['timing']['effect_frame_delays_ms']
    check(front.size==rear.size and front.width%w==front.height%h==0, 'rejillas')
    check(len(delays)==front.width//w*(front.height//h) and min(delays)>0 and
          sum(delays)==b['timing']['duration_ms'] and not b['timing']['loop'], 'tiempo de barrera')
    check(front.getbbox() and front.tobytes()!=rear.tobytes(), 'capa frontal')
    return dict(frames=len(delays),ms=sum(delays),layers=b['layers'])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('nexus',type=Path,help='directorio privado con drive-mirror y out')
    base=parser.parse_args().nexus
    for fn,source in [(expression,'drive-mirror'),(motion,'out/nexus-studio'),(barrier,'drive-mirror')]:
        print(fn.__name__,fn(base/source))
