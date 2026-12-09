"""Offline candidate T01 from approved technical base only; no runtime integration.
Run: python build_t01.py /path/to/base-v014.png /path/to/output
Requires Pillow and numpy. All coordinates are native pixels, origin top left.
"""
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EXPECTED = 'c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)

def generate(base, strength):
    # Inverse displacement: local chest/shoulder expansion. Smooth falloff at
    # neck, lower belt, hands and outer cape. Do not translate the whole torso.
    yy,xx=np.indices((112,96),dtype=float)
    band=smoothstep((yy-30)/8)*smoothstep((55-yy)/9)
    lateral=smoothstep((xx-21)/12)*smoothstep((73-xx)/9)
    weight=band*lateral
    # At maximum inhale, shoulders rise by <=1.2 native px, chest spreads
    # <=0.8 px. Integer nearest sampling avoids introducing interpolated colors.
    dy=-1.25*strength*weight
    dx=0.78*strength*weight*np.tanh((xx-50)/10)
    sx=np.clip(np.floor(xx-dx+0.5).astype(int),0,95)
    sy=np.clip(np.floor(yy-dy+0.5).astype(int),0,111)
    dst=base[sy,sx].copy()
    # Lock the face/hair, belt, arms below upper sleeve, pelvis and soles.
    lock=(yy<=30)|(yy>=55)|((yy>=48)&((xx<=40)|(xx>=64)))
    dst[lock]=base[lock]
    return dst,lock

def run(src,out):
    out.mkdir(parents=True,exist_ok=True)
    assert sha(src)==EXPECTED, 'Unexpected technical base SHA256'
    base=np.array(Image.open(src).convert('RGBA'))
    assert base.shape==(112,96,4)
    assert set(np.unique(base[:,:,3]))=={0,255}
    # Three distinct levels, with explicit variable-duration inhale/exhale.
    levels=[0.0,0.52,0.82,1.0]
    frames=[]
    for level in levels:
        arr,lock=generate(base,level)
        if not any(np.array_equal(arr,p) for p in frames): frames.append(arr)
    assert len(frames)>=3, 'Need at least 3 distinct poses'
    ims=[Image.fromarray(f,'RGBA') for f in frames]
    n=len(ims); seq=list(range(n))+list(range(n-2,0,-1))
    durations=[560]+[240]*(n-2)+[480]+[320]*(n-2)
    assert len(seq)==len(durations)
    # Candidate atlas: one row; actual playback uses sequence and durations.
    atlas=Image.new('RGBA',(96*n,112))
    for i,im in enumerate(ims): atlas.paste(im,(96*i,0))
    atlas.save(out/'t01-candidate-atlas.png')
    # Review GIF uses a dark neutral backdrop and integer 2x (not a game scene).
    # Build a common palette with a montage to avoid per-frame palette flicker.
    bg=(25,32,37,255)
    previews=[]
    for im in ims:
        canvas=Image.new('RGBA',(410,502),bg)
        canvas.alpha_composite(im.resize((192,224),Image.Resampling.NEAREST),(109,94))
        d=ImageDraw.Draw(canvas);d.line((24,310,386,310),fill=(70,83,90),width=1)
        d.text((24,20),'T01 | CANDIDATO INDIVIDUAL',fill=(224,230,222))
        d.text((24,342),'Tovan v0.14  /  escala 2x  /  in place',fill=(182,195,188))
        d.text((24,365),'Fondo neutro de QA; no escena CONTEXTO',fill=(182,195,188))
        previews.append(canvas.convert('RGB'))
    # Palette derived from base + backdrop, reused consistently.
    montage=Image.new('RGB',(410*n,502))
    for i,im in enumerate(previews):montage.paste(im,(410*i,0))
    pal=montage.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in previews]
    indexed[seq[0]].save(out/'t01-review.gif',save_all=True,append_images=[indexed[i] for i in seq[1:]],duration=durations,loop=0,disposal=2,optimize=False)
    previews[-1].save(out/'t01-preview-410x502.png')
    # Key pose contact sheet. Same source pixels, integer 4x for audit.
    sheet=Image.new('RGB',(n*224,290),(25,32,37)); d=ImageDraw.Draw(sheet)
    for i,im in enumerate(ims):
        x=i*224+16; z=im.resize((192,224),Image.Resampling.NEAREST)
        sheet.paste(z,(x,30),z);d.line((x,246,x+192,246),fill=(92,111,119),width=1)
        d.text((x,10),f'P{i:02} / {"K0 base" if i==0 else "respiracion"}',fill=(224,230,222));d.text((x,264),'suelo fijo y=108',fill=(182,195,188))
    sheet.save(out/'t01-key-poses.png')
    # Per-frame invariance and topology checks. 4-neighbor connected components
    # for alpha; the source may contain small pre-existing isolated pixels.
    def components(a):
        mask=a[:,:,3]>0; seen=set();sizes=[]
        for y,x in zip(*np.nonzero(mask)):
            if (y,x) in seen:continue
            todo=[(y,x)];seen.add((y,x));size=0
            while todo:
                cy,cx=todo.pop();size+=1
                for ny,nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                    if 0<=ny<112 and 0<=nx<96 and mask[ny,nx] and (ny,nx) not in seen:
                        seen.add((ny,nx));todo.append((ny,nx))
            sizes.append(size)
        return sorted(sizes,reverse=True)
    metrics=[]; base_comp=components(base)
    for i,f in enumerate(frames):
        diff=np.any(f!=base,axis=2)
        bbox=ims[i].getbbox();cs=components(f)
        assert not diff[lock].any()
        assert np.array_equal(f[107,:,3],base[107,:,3])
        assert bbox==(16,4,74,108),bbox
        assert set(np.unique(f[:,:,3]))=={0,255}
        assert len(cs)<=len(base_comp), (base_comp,cs)
        metrics.append({'frame':i,'bbox_exclusive':list(bbox),'changed_pixels':int(diff.sum()),'changed_alpha':int(np.count_nonzero(f[:,:,3]!=base[:,:,3])),'alpha_components_sizes':cs,'protected_region_changed_pixels':int(diff[lock].sum())})
    gif=Image.open(out/'t01-review.gif');actual=[]
    for i in range(gif.n_frames):gif.seek(i);actual.append(gif.info['duration'])
    assert actual==durations,(actual,durations)
    # Numeric seam comparison; this is not a perceptual approval.
    transitions=[int(np.any(frames[a]!=frames[b],axis=2).sum()) for a,b in zip(seq,seq[1:]+seq[:1])]
    metadata={'actor_id':'Tovan','demand_id':'T01','clip_id':'tovan-combat-idle-l1-candidate-v001','status':'candidate_not_approved','scene':'A20.S04','view':'3/4 screen right, unmirrored','source_path':'design/characters/ursak/bambu/tovan/sprites/base-v014.png','source_sha256':sha(src),'pose_guide':'RM-04 PR16 K0 base; K1/F0 and K2/F3 diagnostic movement intent only; new frames derived exclusively from K0','cell':[96,112],'ground_pivot':[48,108],'render_scale_preview':2,'frames':[{'index':i,'rect':[96*i,0,96,112],'ground_pivot':[48,108],'root_motion':[0,0],'supports':{'near_visual':[39,108],'far_visual':[64,108],'alpha_runs_y107_inclusive':[[34,44],[60,68]]},'pelvis_inferred':[51,69],'sockets':{'ground':[48,108],'pelvis_inferred':[51,69],'hand_near':None,'hand_far':None,'impact':None}} for i in range(n)],'anchor_notes':'Ground pivot documentary; soles and pelvis from RB01 manual landmarks; protected pixels exact, not physical contact; other sockets null, no need in T01.','sequence':seq,'frame_durations_ms':durations,'cycle_ms':sum(durations),'loop':True,'in_place':True,'layer_order':['actor_flat_rgba'],'contact_events_ms':[],'state_mutation':False,'qa':{'source_hash':'PASS','structure':'PASS','protected_regions_exact':'PASS','sole_alpha_row_exact':'PASS','bbox_constant':'PASS','binary_alpha':'PASS','component_count_not_increased':'PASS','frames':metrics,'cyclic_diff_pixels':transitions,'gif_decode_and_timing':'PASS','perceptual_realtime':'NOT_VERIFIED','owner_visual_approval':'PENDING','context_composition':'NOT_VERIFIED','hardware':'NOT_VERIFIED'},'files':{p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in out.glob('t01-*') if p.suffix in ['.png','.gif']}}
    (out/'t01-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.source,a.out)
