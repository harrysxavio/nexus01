"""Check real local Chromium playback of the comparison GIF; no live Studio claim."""
import base64,hashlib,io,json,time,sys
from pathlib import Path
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
out=Path(sys.argv[1]);p=out/'idle-t01-v014-compare.gif';data=p.read_bytes()
with Image.open(p) as g:
 frames=[];delays=[]
 for i in range(g.n_frames):g.seek(i);frames.append(np.array(g.convert('RGB')));delays.append(g.info['duration'])
assert sum(delays)==4320
# Focus on variable actor pixels; compare against actual decoded GIF frames.
# Sample only the two actors and their cape region; all full frames remain in GIF.
# Smaller capture reduces PNG encode latency without changing presentation.
x,y,w,h=26,92,560,148
a=np.stack(frames)[:,y:y+h,x:x+w,:].astype(np.int16);mask=np.any(a!=a[0],axis=(0,3));refs=a[:,mask];canonical=[next(i for i,r in enumerate(refs) if np.array_equal(r,v)) for v in refs]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':820,'height':530},device_scale_factor=1);page.set_content('<body style="margin:0"><img id="clip" style="display:block" src="data:image/gif;base64,'+base64.b64encode(data).decode()+'"></body>');page.wait_for_function('clip.complete && clip.naturalWidth===820');cdp=page.context.new_cdp_session(page);start=time.monotonic();samples=[]
 while time.monotonic()-start<3.15*sum(delays)/1000:
  raw=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'clip':{'x':x,'y':y,'width':w,'height':h,'scale':1}})['data']);pix=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')).astype(np.int16);d=np.abs(refs-pix[mask]).mean(axis=(1,2));i=int(d.argmin());samples.append([round((time.monotonic()-start)*1000,1),i,round(float(d[i]),5)])
 b.close()
obs=[]
for _,i,_ in samples:
 if not obs or i!=obs[-1]:obs.append(i)
allowed=set(zip(canonical,canonical[1:]+canonical[:1]));gaps=[[x,y] for x,y in zip(obs,obs[1:]) if (x,y) not in allowed]
report={'sha256':hashlib.sha256(data).hexdigest(),'frames':len(frames),'cycle_ms':sum(delays),'samples':len(samples),'unique_expected':len(set(canonical)),'unique_observed':len(set(obs)),'sample_gaps':gaps,'max_mae':max(x[2] for x in samples),'technical_playback':'PASS' if set(obs)==set(canonical) and not gaps and max(x[2] for x in samples)<1.5 else 'NOT_VERIFIED_SAMPLING','perceptual':'NOT_VERIFIED','scope':'local browser GIF comparison, not full runtime or physical screen'}
(out/'idle-playback.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
