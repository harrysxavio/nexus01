"""RB08 #78/#79: exact existing sprite comparison; no promotion or runtime changes.
Usage: python review_motion.py SOURCE_DIR OUTPUT_DIR
"""
import hashlib, json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
root,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
expected={'idle-v014.png':'c2f3e88dd3968709f0f5aea92c1fe55751bff3706b12f9664778bce0b1650043','t01-candidate-atlas.png':'fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426','base-v014.png':'c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122','camara-c-preview-410x502.png':'023249fe313d526406ce11180dd9e503e614f8aa3c2fef8aa3c2fef6b4145b0c1fe7b85bd','hilandera-k0-v003.png':'2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1'}
# Camera exact hash from CONTEXTO v004.
expected['camara-c-preview-410x502.png']='023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd'
def verified(n):
 p=root/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==expected[n],n;return Image.open(p).convert('RGBA')
base=verified('base-v014.png'); bg=verified('camara-c-preview-410x502.png'); enemy=verified('hilandera-k0-v003.png')
# Fixed scene registration: only complete original cells, no per-frame scaling.
def cells(n,count):
 a=verified(n);assert a.size==(count*96,112);return [a.crop((96*i,0,96*(i+1),112)) for i in range(count)]
old=cells('t01-candidate-atlas.png',4);new=cells('idle-v014.png',8)
seqs=[[0,1,2,3,2,1],list(range(8))];durations=[[560,240,240,480,320,320],[240]*8]
def at(seq,ds,t):
 t=t%sum(ds)
 for i,d in zip(seq,ds):
  if t<d:return i
  t-=d
 raise AssertionError(t)
def spans(im):
 cols=np.flatnonzero(np.array(im)[107,:,3]);return [[int(g[0]),int(g[-1])] for g in np.split(cols,np.flatnonzero(np.diff(cols)>1)+1) if len(g)]
def metrics(poses,seq):
 a=[np.array(p) for p in poses];assert all(set(np.unique(p[:,:,3]))<={0,255} for p in a)
 return {'bbox':[list(p.getbbox()) for p in poses],'support_proxy_row107':[spans(p) for p in poses],'edge_changes_source_px':[int(max(abs(x-y) for m,n in zip(spans(poses[i]),spans(poses[j])) for x,y in zip(m,n))) if len(spans(poses[i]))==len(spans(poses[j])) else None for i,j in zip(seq,seq[1:]+seq[:1])],'rgba_changes':[int(np.any(a[i]!=a[j],axis=2).sum()) for i,j in zip(seq,seq[1:]+seq[:1])],'alpha_xor':[int(np.count_nonzero(a[i][:,:,3]!=a[j][:,:,3])) for i,j in zip(seq,seq[1:]+seq[:1])],'bottom_rows_85plus_exact_to_base':[bool(np.array_equal(p[85:],np.array(base)[85:])) for p in a]}
def scene(p):
 c=bg.copy();c.alpha_composite(enemy,(182,80));c.alpha_composite(p.resize((192,224),Image.Resampling.NEAREST),(8,58));return c.convert('RGB')
# Side-by-side comparison runs two complete cycles of both sources (4320ms), each at authored timing.
ends={0,4320}
for seq,ds in zip(seqs,durations):
 for k in range(4):
  for d in np.cumsum([0]+ds):
   t=k*sum(ds)+int(d)
   if t<=4320:ends.add(t)
ends=sorted(ends);frames=[];ms=[]
for a,b in zip(ends,ends[1:]):
 f=Image.new('RGB',(820,530),(20,25,28));d=ImageDraw.Draw(f);d.text((8,7),'T01 - 4 poses / 2160 ms',fill='white');d.text((418,7),'v014 - 8 sprites / 1920 ms',fill='white');f.paste(scene(old[at(seqs[0],durations[0],a)]),(0,28));f.paste(scene(new[at(seqs[1],durations[1],a)]),(410,28));frames.append(f);ms.append(b-a)
frames[0].save(out/'idle-t01-v014-compare.gif',save_all=True,append_images=frames[1:],duration=ms,loop=0,optimize=False,disposal=2)
# Review complete unmodified source cells at 2x, no new art.
board=Image.new('RGB',(4*192,3*250),(32,38,42));d=ImageDraw.Draw(board)
for i,p in enumerate(old+new):
 x=i%4*192;y=i//4*250;d.text((x+8,y+4),('T01 '+str(i)) if i<4 else ('v014 '+str(i-4)),fill='white');board.paste(p.resize((192,224),Image.Resampling.NEAREST),(x,y+24),p.resize((192,224),Image.Resampling.NEAREST))
board.save(out/'idle-t01-v014-poses.png')
# Reconstruct the deployed candidate bytes using the exact pinned #64 mapping, only for QA.
# These are NOT new art or suitable production replacements.
nodes=(0,38,65,88,111)
def hu(x):return math.floor(x+.5)
def interp(y,xs,ys):
 if y<=xs[0]:return float(ys[0])
 for i in range(1,len(xs)):
  if y<=xs[i]:return ys[i-1]+(y-xs[i-1])/(xs[i]-xs[i-1])*(ys[i]-ys[i-1])
 return float(ys[-1])
def remap(dest,dx):
 o=Image.new('RGBA',(96,112));a=base.load();b=o.load()
 for y in range(112):
  if y>=88:
   for x in range(96):b[x,y]=a[x,y]
   continue
  sy=interp(y,dest,nodes);iy=hu(sy);shift=interp(sy,nodes,dx)
  if not 0<=iy<88:continue
  for x in range(96):
   sx=hu(x-shift)
   if 0<=sx<96:b[x,y]=a[sx,iy]
 return o
recipes={'evade':((2,40,67,88,111),(-7,-7,-4,0,0),[80,120,180,160,180],'4603b504a686967466d599278dcb2645d1e0f507dd6a5d780f1c50569ad3fe6e'),'defend':((6,44,68,88,111),(2,2,1,0,0),[100,160,280,180,180],'1b2a18d8c0aa569e95c8d33e7d0b4b868144bd1ae747158f1b4723fb27cc77f1')}
import io
checks={}
for k,(dy,dx,ds,h) in recipes.items():
 poses=[base.copy(),remap(tuple(hu((a+b)/2) for a,b in zip(nodes,dy)),tuple(hu(v/2) for v in dx)),remap(dy,dx)]
 atlas=Image.new('RGBA',(288,112))
 for i,p in enumerate(poses):atlas.alpha_composite(p,(96*i,0))
 b=io.BytesIO();atlas.save(b,format='PNG',optimize=False);got=hashlib.sha256(b.getvalue()).hexdigest();assert got==h,(k,got)
 checks[k]={'exact_atlas_sha256':got,'duration_ms':sum(ds),'poses':3,'method':'inverse nearest row remapping of same base; no independent articulated keys','support_rows_88plus_exact':all(np.array_equal(np.array(p)[88:],np.array(base)[88:]) for p in poses),'verdict':'FAIL action intention, no new key; prior owner requests remain open','missing_key':('complete lateral avoidance pose with weight transfer and distinct arm/hip/foot relation' if k=='evade' else 'complete braced forearm cover with bent elbows and weight-bearing stance, then return')}
report={'scope':'QA offline: identical old A/B bytes regenerated from pinned recipe for verification, not published as assets; no private strike bytes, no live Studio or hardware','commit':'15bbabae208e638c0b40d6d737cd96e7089be3ad','requests':[56,64,76,78,79],'sources':expected,'idle':{'T01':metrics(old,seqs[0]),'v014':metrics(new,seqs[1]),'cycles_ms':[2160,1920],'comparison_duration_ms':sum(ms),'comparison_frame_durations_ms':ms},'combat':checks,'strike':'NOT_VERIFIED private source unavailable; do not infer pose from metadata','outputs':{}}
for p in [out/'idle-t01-v014-compare.gif',out/'idle-t01-v014-poses.png']:
 report['outputs'][p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'dimensions':list(Image.open(p).size)}
(out/'motion-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'idle':report['idle'],'combat':checks,'outputs':report['outputs']},indent=2))
