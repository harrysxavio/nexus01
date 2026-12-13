"""RB08: read-only browser playback of published correction GIFs, not Studio QA.
Usage: python correction_playback.py DRIVE_ROOT CHROMIUM OUTPUT_DIR
"""
import base64,hashlib,io,json,sys,time
from pathlib import Path
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
CASES=[('walk-clean-v015','walk-clean-v015-410x502.gif','7dda4c0c53df1a3cd82ddc531ee9e636d9af0489b69314efe0ecec4606a3d22c',[90]*12),('rest-fixed-support-v017','rest-fixed-support-v017-410x502.gif','a9a2ff68772cb85c91060f4bf58f20262fe644bae80b15d85132964febb372e2',[1200,220,200,1300]),('meditate-calm-v017','meditate-calm-v017.gif','87d00103359602d11e51e29d0d7b8c8b341d7167887d77ea5cd4a0926273bed7',[1500,1000,1500,1200])]
def check(ok,why):
    if not ok: raise ValueError(why)
def run(browser,root,out,case):
    tag,name,expected,ms=case
    path=root/'design/characters/ursak/bambu/tovan/qa'/tag/name
    if not path.is_file():path=root/name
    check(path.resolve().is_relative_to(root.resolve()),'outside source root')
    data=path.read_bytes();check(hashlib.sha256(data).hexdigest()==expected,'SHA '+name)
    frames=[];delays=[]
    with Image.open(io.BytesIO(data)) as g:
        check(g.size==(410,502) and g.info.get('loop')==0,'geometry/loop')
        for i in range(g.n_frames):
            g.seek(i);frames.append(np.array(g.convert('RGB')));delays.append(g.info['duration'])
    check(delays==ms,'delays')
    # Classify screenshots against decoded frames using only varying pixels.
    a=np.stack(frames).astype(np.int16);mask=np.any(a!=a[0],axis=(0,3));check(mask.any(),'static');refs=a[:,mask,:]
    canonical=[int(np.where(np.all(refs==r,axis=(1,2)))[0][0]) for r in refs]
    p=browser.new_page(viewport={'width':410,'height':502},device_scale_factor=1);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    uri='data:image/gif;base64,'+base64.b64encode(data).decode()
    p.set_content('<body style="margin:0;overflow:hidden"><img style="display:block;width:410px;height:502px" id="clip" src="'+uri+'"></body>');p.wait_for_function('clip.complete && clip.naturalWidth===410')
    cdp=p.context.new_cdp_session(p)
    start=time.monotonic();samples=[];seen={}
    # Actual browser playback, sampled over two cycles; sampling gaps are not proof of skipped frames.
    while time.monotonic()-start<((4.15 if tag.startswith('walk') else 2.15)*sum(ms)+150)/1000:
        t0=time.monotonic();raw=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True})['data']);t1=time.monotonic()
        pix=np.array(Image.open(io.BytesIO(raw)).convert('RGB')).astype(np.int16);d=np.abs(refs-pix[mask]).mean(axis=(1,2));i=int(d.argmin());check(d[i]<=1.5,'browser frame mismatch')
        samples.append([round((0.5*(t0+t1)-start)*1000,1),i,round(float(d[i]),5)])
        if i not in seen:
            n=f'{tag}-browser-f{i:02}.png';(out/n).write_bytes(raw);seen[i]={'file':n,'sha256':hashlib.sha256(raw).hexdigest()}
        p.wait_for_timeout(1)
    p.close();check(not errors,'browser errors')
    seq=[]
    for _,i,_ in samples:
        if not seq or seq[-1]!=i:seq.append(i)
    allowed=set(zip(canonical,canonical[1:]+canonical[:1]));gaps=[[x,y] for x,y in zip(seq,seq[1:]) if (x,y) not in allowed];wraps=sum(x==canonical[-1] and y==canonical[0] for x,y in zip(seq,seq[1:]))
    return dict(tag=tag,sha256=expected,dimensions=[410,502],delays_ms=ms,duration_ms=sum(ms),unique_expected=sorted(set(canonical)),unique_observed=sorted(seen),sample_count=len(samples),transitions=seq,wraps_observed=wraps,sample_gaps=gaps,max_mae=max(s[2] for s in samples),browser_decode='PASS' if set(seen)==set(canonical) and wraps else 'NOT_VERIFIED',ordered_samples='PASS' if not gaps else 'NOT_VERIFIED_SAMPLING_GAPS',evidence=seen,samples=samples,perceptual='NOT_VERIFIED',studio_live='NOT_VERIFIED',hardware='NOT_VERIFIED')
if __name__=='__main__':
    root=Path(sys.argv[1]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=sys.argv[2],headless=True,args=['--no-sandbox']);results=[];version=b.version
        for c in CASES:
            r=run(b,root,out,c);results.append(r);print(c[0],r['browser_decode'],r['ordered_samples'],r['sample_count'],r['wraps_observed'],flush=True)
        b.close()
    (out/'correction-playback-results.json').write_text(json.dumps(dict(scope='offline exact GIF playback only',browser=version,results=results),indent=2)+'\n')
