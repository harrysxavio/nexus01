"""Exact G02 source comparison at 410x502. No new art, gameplay or actor animation.
Run: python compose_heal.py --refs /path/to/sources --out /path/to/output
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHA = {
 'G02_atlas.png':'13c7d090726f9a96a5448b031d8f95f6111a86104e04f74ecd650cbdd6f00f92',
 'base-v014.png':'c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122',
 'camara-c-preview-410x502.png':'023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd',
 'hilandera-k0-v003.png':'2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1',
}
W,H=410,502; VIEW=(24,50,386,278); ACTOR=(8,58); ENEMY=(182,80)
TIMES=[70,80,80,90,90,100,100,110,110,120,150,150,110,110,100,100,100,130]
# Existing G02 pivot [96,174], official candidate ground [104,274].
BASELINE=(8,102); CORRECTED=(8,100)

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def layer(im, xy):
    out=Image.new('RGBA',(W,H));out.alpha_composite(im,xy);return out

def write_gif(frames, times, p):
    frames[0].save(p,save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2,optimize=False)
    with Image.open(p) as im:
        actual=[]
        for i in range(im.n_frames):im.seek(i);actual.append(im.info['duration'])
    assert actual==times,(p,actual)

def main():
    p=argparse.ArgumentParser();p.add_argument('--refs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    for name,h in SHA.items():assert digest(a.refs/name)==h,name
    load=lambda n:Image.open(a.refs/n).convert('RGBA')
    atlas=load('G02_atlas.png');assert atlas.size==(1152,576)
    bg=load('camara-c-preview-410x502.png');assert bg.size==(W,H)
    tovan=layer(load('base-v014.png').resize((192,224),Image.Resampling.NEAREST),ACTOR);enemy=layer(load('hilandera-k0-v003.png'),ENEMY)
    ta=np.array(tovan.getchannel('A'));ea=np.array(enemy.getchannel('A'));assert set(np.unique(ta)).issubset({0,255})
    viewport=np.zeros((H,W),bool);x,y,r,b=VIEW;viewport[y:b,x:r]=True
    # Head protection borrows the screen-space 88..100 reference only for exact base v014.
    # This is a review candidate, not a binding to arbitrary poses or head geometry.
    yy=np.arange(H)[:,None]-ACTOR[1];head=(ta>0)&(yy<100);weight=np.clip((yy-88)/12,0,1);weight=weight*weight*(3-2*weight)
    actor_mask=(ta==255)&(ea==0)&viewport
    base=Image.alpha_composite(Image.alpha_composite(bg,enemy),tovan);base_np=np.array(base)
    frames_a=[];frames_b=[];comparisons=[];rows=[]
    font=ImageFont.load_default(size=17)
    for i,ms in enumerate(TIMES):
        cell=atlas.crop((i%6*192,i//6*192,(i%6+1)*192,(i//6+1)*192))
        old=np.array(layer(cell,BASELINE));old[:,:,3]=np.rint(old[:,:,3]*.95).astype(np.uint8)
        old_im=Image.alpha_composite(base,Image.fromarray(old));old_px=np.array(old_im)
        rear=np.array(layer(cell,CORRECTED));rear[:,:,3]=np.where(viewport,np.rint(rear[:,:,3]*.95),0).astype(np.uint8)
        # Rear original once; selective foreground retains luminous flower core, reduces diffuse veil.
        front=rear.copy();lum=np.dot(rear[:,:,:3].astype(float),[.2126,.7152,.0722]);core=np.clip((lum-145)/85,0,1);front_weight=.35+.40*core
        front[:,:,3]=np.rint(rear[:,:,3]*front_weight*weight*actor_mask).astype(np.uint8)
        front[head,3]=0 # exact protection, even within gradient transition
        new=Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(bg,Image.fromarray(rear)),enemy),tovan),Image.fromarray(front));new_px=np.array(new)
        # Only compare opaque actor pixels where actual backdrop cannot affect the head.
        protected_head=head&(ta==255)
        assert np.array_equal(new_px[~viewport],base_np[~viewport]),i
        assert np.array_equal(new_px[protected_head],base_np[protected_head]),i
        assert not np.any(front[:,:,3][ea>0]),i
        assert np.all(front[:,:,3]<=rear[:,:,3]),i
        changed_old=np.any(old_px!=base_np,axis=2);changed_new=np.any(new_px!=base_np,axis=2)
        rows.append({'frame':i,'ms':ms,'baseline_nonzero_alpha_outside_viewport':int(np.count_nonzero((old[:,:,3]>0)&~viewport)),'baseline_head_pixels_changed':int(np.count_nonzero(changed_old&protected_head)),'candidate_outside_pixels_changed':int(np.count_nonzero(changed_new&~viewport)),'candidate_head_pixels_changed':int(np.count_nonzero(changed_new&protected_head)),'candidate_front_peak_alpha':int(front[:,:,3].max()),'candidate_pixels_changed':int(changed_new.sum())})
        frames_a.append(old_im);frames_b.append(new)
        combined=Image.new('RGB',(820,534),'#182128');combined.paste(old_im.convert('RGB'),(0,32));combined.paste(new.convert('RGB'),(410,32));d=ImageDraw.Draw(combined);d.text((12,7),'ACTUAL: capa frontal',font=font,fill='white');d.text((422,7),'CANDIDATO: profundidad + recorte',font=font,fill='white');comparisons.append(combined)
    assert len(rows)==18 and sum(TIMES)==1900
    assert sum(r['baseline_nonzero_alpha_outside_viewport'] for r in rows)>0
    assert sum(r['baseline_head_pixels_changed'] for r in rows)>0
    peak=max(range(18),key=lambda i:rows[i]['baseline_head_pixels_changed'])
    comparisons[peak].save(a.out/'G02_comparison_peak.png');write_gif(comparisons,TIMES,a.out/'G02_before_after.gif');write_gif(frames_b,TIMES,a.out/'G02_candidate_410x502.gif')
    report={'schema':'rb04-g02-depth-qa-v001','scope':'exact static camera, base v014 at 2x and K0; offline composition, not live Studio, not new atlas or gameplay binding','references':SHA,'viewport':VIEW,'ground_anchor':[104,274],'baseline_origin':BASELINE,'candidate_origin':CORRECTED,'duration_ms':sum(TIMES),'frames':len(rows),'peak_comparison_frame':peak,'baseline_frames_with_outside_alpha':sum(r['baseline_nonzero_alpha_outside_viewport']>0 for r in rows),'baseline_frames_with_head_change':sum(r['baseline_head_pixels_changed']>0 for r in rows),'baseline_total_outside_alpha_pixel_frames':sum(r['baseline_nonzero_alpha_outside_viewport'] for r in rows),'baseline_total_head_changed_pixel_frames':sum(r['baseline_head_pixels_changed'] for r in rows),'candidate_outside_pixel_frames':sum(r['candidate_outside_pixels_changed'] for r in rows),'candidate_head_changed_pixel_frames':sum(r['candidate_head_pixels_changed'] for r in rows),'candidate_front_max_alpha':max(r['candidate_front_peak_alpha'] for r in rows),'rows':rows,'perceptual':'candidate pending review','runtime':'NOT_VERIFIED','hardware':'NOT_VERIFIED'}
    (a.out/'G02_depth_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
