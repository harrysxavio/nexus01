"""Build standalone private review HTML from the two exact RB04 manifests.
Usage: python build_review.py --refs /path/to/masters --physical /path/to/physical-vfx-v001 --creative /path/to/creative-vfx-v001 --out /path/to/review.html
Requires Pillow; source originals are never edited. No runtime binding or gameplay.
"""
import argparse, base64, hashlib, io, json
from pathlib import Path
from PIL import Image, ImageDraw
P=argparse.ArgumentParser();P.add_argument('--refs',type=Path,required=True);P.add_argument('--physical',type=Path,required=True);P.add_argument('--creative',type=Path,required=True);P.add_argument('--out',type=Path,required=True);a=P.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
physical=read(a.physical/'physical-vfx-manifest.json');creative=read(a.creative/'creative-vfx-manifest.json')
# Verify exact source masters and every atlas against recorded SHA before embedding.
for name,digest in creative['references'].items(): assert sha((a.refs/name).read_bytes())==digest,name
for name,digest in physical['references'].items(): assert creative['references'][name]==digest,name
W,H=410,502;VIEW=(24,50,386,278)
load=lambda n:Image.open(a.refs/n).convert('RGBA')
C=load('camara-c-preview-410x502.png');E=load('grieta-dia-410x502.png');G=load('galeria-iluminada-revision-v001.png');s=max(W/G.width,H/G.height);G=G.resize((round(G.width*s),round(G.height*s)),Image.Resampling.LANCZOS);x=(G.width-W)//2;y=(G.height-H)//2;G=G.crop((x,y,x+W,y+H))
actors=Image.new('RGBA',(W,H));actors.alpha_composite(load('hilandera-k0-v003.png'),(182,80));actors.alpha_composite(load('base-v014.png').resize((192,224),Image.Resampling.NEAREST),(8,58));m=Image.new('L',(W,H));ImageDraw.Draw(m).rectangle((24,50,385,277),fill=255);actors=Image.composite(actors,Image.new('RGBA',(W,H)),m);C=Image.alpha_composite(C,actors)
# Binary mask reproduces the creative reference compositor: never paint over actor pixels.
mask=Image.new('RGBA',(W,H));mask.putalpha(actors.getchannel('A').point(lambda x:255 if x else 0))
def uri(b): return 'data:image/png;base64,'+base64.b64encode(b).decode()
def image_uri(im):
    b=io.BytesIO();im.save(b,format='PNG');return uri(b.getvalue())
records=[]
for manifest,folder in [(physical,a.physical),(creative,a.creative)]:
    for r in manifest['records']:
        d=next(x for x in r['artifacts'] if x['name'].endswith('_atlas.png'));b=(folder/d['name']).read_bytes();assert sha(b)==d['sha256'] and len(b)==d['bytes'];im=Image.open(io.BytesIO(b));w,h=r['cell'];cols,rows=r['grid'];assert im.mode=='RGBA' and im.size==(w*cols,h*rows) and len(r['times'])<=cols*rows and sum(r['times'])==r['duration_ms']
        records.append({k:r[k] for k in ('id','cell','pivot','grid','times','duration_ms','peak_visual_index','gate','loop_runtime')}|{'title':r.get('title',r.get('name')),'scene':r.get('scene','C'),'anchor':r.get('anchor',r.get('demo_anchor')),'mask_actors':manifest is creative and r.get('scene')=='C','atlas':uri(b),'atlas_sha256':d['sha256']})
source=Path(__file__).with_name('rb04-player.js').read_text();template=Path(__file__).with_name('review-template.html').read_text()
payload={'records':records,'scenes':{k:image_uri(v) for k,v in {'C':C,'E':E,'G':G}.items()},'actorMask':image_uri(mask),'viewport':VIEW,'source_manifest_sha256':{'physical':sha((a.physical/'physical-vfx-manifest.json').read_bytes()),'creative':sha((a.creative/'creative-vfx-manifest.json').read_bytes())}}
a.out.write_text(template.replace('/*__PLAYER__*/',source).replace('/*__DATA__*/',json.dumps(payload,ensure_ascii=False).replace('</','<\\/')))
print(f'{len(records)} resources, {sum(len(r["times"]) for r in records)} frames; {a.out.stat().st_size} bytes')
