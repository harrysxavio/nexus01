"""RB08 replay of deployed transition drawing fragment, isolated Chromium canvas.
No Studio, persistence, UI, or new artwork. Input hashes pinned from deployed manifest.
Usage: python gallery_transition_qa.py /mnt/data OUTPUT_DIR
"""
import base64,hashlib,io,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from playwright.sync_api import sync_playwright
root,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
expected={'E':('grieta-dia-410x502.png','42dd5b9670d5f8a9e6cc8dbeab8a49a46b0da5dd79193f097770587ea16d975e'),'G':('galeria-iluminada-preview-410x502.png','39f32312e456b8f4a9546fceeb451a9786c837011227b5ecaad990914620b1fb'),'walk':('walk-clean-v015-atlas.png','ea1b2d3a521f6e21c1f0bc41913abd07322993fb50540a3930a735a390472b10')}
urls={}
for k,(name,h) in expected.items():
    data=(root/name).read_bytes();assert hashlib.sha256(data).hexdigest()==h
    urls[k]='data:image/png;base64,'+base64.b64encode(data).decode()
# Reproduce the actual fragment's frame selection, background and per-layer alpha.
# Fixed variant: select frame_ms, paint scene + actor as a single opaque composite,
# then apply a black overlay; scene switch only at full black.
js='''async (urls)=>{const imgs={};for(const [k,v] of Object.entries(urls)){const i=new Image();i.src=v;await i.decode();imgs[k]=i;}window.render=(t,fixed)=>{const c=document.querySelector('canvas').getContext('2d');c.imageSmoothingEnabled=false;c.globalAlpha=1;c.drawImage(imgs.G,0,0,410,502);const phase=t<1080?0:t<1620?1:2;let frame=null,anchor=null;function actor(){const x=phase===0?151+75*Math.min(1,t/1080):226;const d=fixed?90:100;frame=Math.min(11,Math.floor(Math.min(t,1079)/d));anchor=x;c.drawImage(imgs.walk,frame*96,0,96,112,x-96,201,192,224);}if(phase<2){const fade=phase===1?1-Math.min(1,(t-1080)/540):1;if(fixed){c.drawImage(imgs.E,0,0,410,502);actor();c.fillStyle=`rgba(0,0,0,${1-fade})`;c.fillRect(0,0,410,502);}else{c.globalAlpha=fade;c.drawImage(imgs.E,0,0,410,502);actor();c.globalAlpha=1;}}else{c.fillStyle=`rgba(0,0,0,${1-Math.min(1,(t-1620)/540)})`;c.fillRect(0,0,410,502);}return {time:t,phase,frame,anchor,png:c.canvas.toDataURL('image/png').split(',')[1]};};}'''
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':410,'height':502});page.set_content('<canvas width="410" height="502"></canvas>');page.evaluate(js,urls)
    def render(t,fixed):
        r=page.evaluate('([t,f])=>window.render(t,f)',[t,fixed]);img=Image.open(io.BytesIO(base64.b64decode(r.pop('png')))).convert('RGB');return r,img
    # Exact interval schedules; no claim these times equal a live browser's timer jitter.
    base=[render(t,False) for t in range(0,1080,100)];fix=[render(t,True) for t in range(0,1080,90)]
    assert [r['frame'] for r,_ in base]==list(range(11));assert [r['frame'] for r,_ in fix]==list(range(12))
    # Native-size corrected presentation and comparison, sampled at 90ms.
    left=[];right=[];compare=[]
    for t in range(0,2160,90):
        a,im=render((t//100)*100,False);b,jm=render(t,True);left.append(im);right.append(jm)
        board=Image.new('RGB',(820,536),(18,24,28));d=ImageDraw.Draw(board);d.text((10,6),'DESPLEGADO: reloj 100ms / muestra',fill='white');d.text((420,6),'PROPUESTA: 90ms / fundido negro',fill='white');board.paste(im,(0,34));board.paste(jm,(410,34));compare.append(board)
    # Direct boundary test at 1619 and 1620. Pixel at upper corner is unoccluded.
    a0,old0=render(1619,False);a1,old1=render(1620,False);b0,new0=render(1619,True);b1,new1=render(1620,True)
    pix=lambda im:list(im.getpixel((5,5)))
    assert max(pix(new0))<=1 and max(pix(new1))==0
    browser.close()
right[0].save(out/'gallery-entry-corrected-410x502-qa.gif',save_all=True,append_images=right[1:],duration=90,loop=0,optimize=False,disposal=2)
compare[0].save(out/'gallery-entry-comparison-qa.gif',save_all=True,append_images=compare[1:],duration=90,loop=0,optimize=False,disposal=2)
board=Image.new('RGB',(1640,536),(18,24,28));d=ImageDraw.Draw(board)
for i,(name,im) in enumerate([('Actual: 1619ms',old0),('Actual: 1620ms',old1),('Propuesta: 1619ms',new0),('Propuesta: 1620ms',new1)]):
    d.text((410*i+8,8),name,fill='white');board.paste(im,(410*i,34))
board.save(out/'gallery-fade-boundary-qa.png')
report={'scope':'Chromium Canvas reproduction of isolated deployed draw fragment at ideal scheduled ticks; not Studio or full quest, no new sprites or state writes','commit':'51fb52cc1c110bb2f6d9d64d47a51d3f0417cba7','adapter_blob':'a746c7f2f828a645a1eb0b821c471711ca5485f8','requests':[37,49,62,74],'sources':expected,'actual_walk_frames':[r['frame'] for r,_ in base],'corrected_walk_frames':[r['frame'] for r,_ in fix],'actual_pixel_1619_1620':[pix(old0),pix(old1)],'corrected_pixel_1619_1620':[pix(new0),pix(new1)],'clock_proposal':'rAF or elapsed-based clock <= 90ms; honor frame_ms when frame_durations_ms absent; draw last cell at phase boundary; composite E+actor opaque before black fade','duration_ms':2160,'boundary_canvas_stats':[{"max_rgb":int(np.asarray(im).max()),"mean_rgb":round(float(np.asarray(im).mean()),3),"pixels_rgb_gt_1":int(np.count_nonzero(np.any(np.asarray(im)>1,axis=2)))} for im in (old0,old1,new0,new1)],'outputs':{}}
for f in out.glob('*'):
    if f.suffix in ['.gif','.png']:
        with Image.open(f) as im: report['outputs'][f.name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'dimensions':list(im.size),'frames':getattr(im,'n_frames',1)}
(out/'gallery-transition-qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
