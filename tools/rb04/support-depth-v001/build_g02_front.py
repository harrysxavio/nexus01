"""Derive a reusable G02 front atlas, preserving original RGB and timing.
Usage: python build_g02_front.py --refs /path/to/sources --out /path/to/output
The renderer MUST clip to the verified active actor body mask, exclude head/enemy,
and draw the original rear layer only once. This is not a runtime authorization.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image

SHA={'G02_atlas.png':'13c7d090726f9a96a5448b031d8f95f6111a86104e04f74ecd650cbdd6f00f92','base-v014.png':'c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122','camara-c-preview-410x502.png':'023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd','hilandera-k0-v003.png':'2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1'}
TIMES=[70,80,80,90,90,100,100,110,110,120,150,150,110,110,100,100,100,130]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def layer(im,xy):
    out=Image.new('RGBA',(410,502));out.alpha_composite(im,xy);return np.array(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('--refs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    for name,h in SHA.items(): assert sha(a.refs/name)==h,name
    load=lambda name:Image.open(a.refs/name).convert('RGBA')
    original=load('G02_atlas.png');assert original.size==(1152,576)
    source=np.array(original);front=source.copy()
    # Bake only effect-local opacity. Do not bake actor shape, head, or coordinates.
    lum=source[:,:,:3].astype(float)@np.array([.2126,.7152,.0722]);weight=.35+.40*np.clip((lum-145)/85,0,1)
    rear_alpha=np.rint(source[:,:,3]*.95);front[:,:,3]=np.rint(rear_alpha*weight).astype(np.uint8)
    assert np.array_equal(front[:,:,:3],source[:,:,:3]);assert np.all(front[:,:,3]<=source[:,:,3]);assert np.all(front[:,:,3][source[:,:,3]==0]==0)
    path=a.out/'G02_front_selective_atlas.png';Image.fromarray(front).save(path);assert np.array_equal(np.array(Image.open(path)),front)
    # Static regression against the previously delivered formula, in exact CONTEXTO v004.
    actor=layer(load('base-v014.png').resize((192,224),Image.Resampling.NEAREST),(8,58));enemy=layer(load('hilandera-k0-v003.png'),(182,80));bg=load('camara-c-preview-410x502.png')
    ta=actor[:,:,3];ea=enemy[:,:,3];assert set(np.unique(ta)).issubset({0,255})
    view=np.zeros((502,410),bool);view[50:278,24:386]=True
    yy=np.arange(502)[:,None]-58;head=(ta>0)&(yy<100);mask=(ta==255)&(ea==0)&view&~head
    base=Image.alpha_composite(Image.alpha_composite(bg,Image.fromarray(enemy)),Image.fromarray(actor));base_px=np.array(base)
    tests=[]
    for i,ms in enumerate(TIMES):
        x=i%6*192;y=i//6*192;rect=(x,y,x+192,y+192)
        raw=layer(original.crop(rect),(8,100));rear=raw.copy();rear[:,:,3]=np.where(view,np.rint(raw[:,:,3]*.95),0).astype(np.uint8)
        lum=rear[:,:,:3].astype(float)@np.array([.2126,.7152,.0722]);prior=np.rint(rear[:,:,3]*(.35+.40*np.clip((lum-145)/85,0,1))*mask).astype(np.uint8)
        derived=layer(Image.fromarray(front).crop(rect),(8,100));derived[:,:,3]=np.where(mask,derived[:,:,3],0)
        # Exact previous formula: the head exclusion removes the entire gradient transition.
        assert np.array_equal(derived[:,:,3],prior),i
        out=Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(bg,Image.fromarray(rear)),Image.fromarray(enemy)),Image.fromarray(actor)),Image.fromarray(derived));px=np.array(out)
        assert np.array_equal(px[~view],base_px[~view]);assert np.array_equal(px[head&(ta==255)],base_px[head&(ta==255)])
        assert not np.any(derived[:,:,3][ea>0]);tests.append({'frame':i,'ms':ms,'alpha_matches_prior_formula':True,'protected_pixels_unchanged':True,'front_nonzero_pixels':int(np.count_nonzero(derived[:,:,3]))})
    report={'schema':'rb04-g02-front-qa-v001','references':SHA,'atlas':{'name':path.name,'sha256':sha(path),'bytes':path.stat().st_size,'dimensions':[1152,576],'cell':[192,192],'grid':[6,3],'pivot':[96,174],'times':TIMES,'duration_ms':sum(TIMES)},'frames_verified':len(tests),'scope':'exact static reference mask, alpha parity with #211; active pose, perceptual, browser, hardware and runtime NOT_VERIFIED','tests':tests}
    (a.out/'G02_front_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='tests'},indent=2))
if __name__=='__main__':main()
