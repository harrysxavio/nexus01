"""Build a lossless, random-access VFX pack. No gameplay bindings or asset replacement.
Usage: python build_watchpack.py --physical DIR --creative DIR --out DIR
"""
import argparse, hashlib, json, struct, zlib, time
from pathlib import Path
from PIL import Image
import numpy as np

SHA = {'physical-vfx-manifest.json':'c040d1f1b818fd15c40fd2580c8cf72f4a8c8bbadb7c390e382a206fab2252b1','creative-vfx-manifest.json':'5c643129820b66d3f7391d9085a575eea2af4e31d5914011ef1c04fd7b062803'}
def digest(b): return hashlib.sha256(b).hexdigest()
def encode(raw):
    # Token LE16: high bit=zero RGBA run, low 15 bits=count; literals follow otherwise.
    p=np.frombuffer(raw,dtype='<u4'); zero=p==0; out=bytearray(); i=0
    while i<len(p):
        j=i+1
        while j<len(p) and j-i<32767 and zero[j]==zero[i]: j+=1
        out+=struct.pack('<H',(j-i)|(0x8000 if zero[i] else 0))
        if not zero[i]: out+=raw[i*4:j*4]
        i=j
    return bytes(out)
def decode(payload,codec,n):
    # Bounds are verified before decoding, including exact input consumption.
    if codec=='raw':
        if len(payload)!=n*4: raise ValueError('raw length')
        return payload
    if codec=='empty':
        if payload or n: raise ValueError('empty length')
        return b''
    if codec!='zrle16': raise ValueError('codec')
    out=bytearray(); i=0
    while i<len(payload):
        if i+2>len(payload): raise ValueError('truncated token')
        token=struct.unpack_from('<H',payload,i)[0];i+=2; count=token&0x7fff
        if not count or len(out)+count*4>n*4: raise ValueError('run bounds')
        if token&0x8000: out+=b'\0'*(count*4)
        else:
            if i+count*4>len(payload): raise ValueError('literal bounds')
            out+=payload[i:i+count*4];i+=count*4
    if len(out)!=n*4: raise ValueError('decoded length')
    return bytes(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('--physical',type=Path,required=True);p.add_argument('--creative',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    index={'schema':'rb04-watchpack-v001','candidate_only':True,'pixel_format':'straight RGBA8888, byte order R,G,B,A','codec':'raw or zrle16; empty when all bytes zero','source_manifests':SHA,'records':[]}; blob=bytearray(); full=cropped=png=0; maximum_full=maximum_crop=maximum_payload=0; checks=0; rows=[]
    for folder,name in [(a.physical,'physical-vfx-manifest.json'),(a.creative,'creative-vfx-manifest.json')]:
        m=(folder/name).read_bytes();assert digest(m)==SHA[name]
        for r in json.loads(m)['records']:
            art=next(x for x in r['artifacts'] if x['name'].endswith('_atlas.png')); src=(folder/art['name']).read_bytes();assert digest(src)==art['sha256'] and len(src)==art['bytes'];im=Image.open(folder/art['name']);w,h=r['cell'];cols,ny=r['grid'];assert im.mode=='RGBA' and im.size==(w*cols,h*ny);assert sum(r['times'])==r['duration_ms'];png+=len(src)
            rec={k:r[k] for k in ('id','cell','pivot','times','duration_ms','peak_visual_index','loop_runtime','gate')};rec.update(title=r.get('title',r.get('name')),source_atlas_sha256=art['sha256'],binding=None,frames=[]); rec_full=rec_crop=rec_pack=0
            for i,ms in enumerate(r['times']):
                x=(i%cols)*w;y=(i//cols)*h;frame=np.array(im.crop((x,y,x+w,y+h)));full_bytes=frame.tobytes();full+=len(full_bytes);rec_full+=len(full_bytes);maximum_full=max(maximum_full,len(full_bytes));ys,xs=np.nonzero(np.any(frame!=0,axis=2))
                if len(xs):
                    x0,x1=int(xs.min()),int(xs.max())+1;y0,y1=int(ys.min()),int(ys.max())+1;raw=frame[y0:y1,x0:x1].tobytes();encoded=encode(raw);codec,payload=('zrle16',encoded) if len(encoded)<len(raw) else ('raw',raw)
                else: x0=y0=x1=y1=0;raw=payload=b'';codec='empty'
                cw,ch=x1-x0,y1-y0;recon=np.zeros_like(frame);decoded=decode(payload,codec,cw*ch)
                if cw and ch:recon[y0:y1,x0:x1]=np.frombuffer(decoded,dtype=np.uint8).reshape(ch,cw,4)
                assert recon.tobytes()==full_bytes;checks+=1;cropped+=len(raw);rec_crop+=len(raw);rec_pack+=len(payload);maximum_crop=max(maximum_crop,len(raw));maximum_payload=max(maximum_payload,len(payload))
                rec['frames'].append({'i':i,'ms':ms,'rect':[x0,y0,cw,ch],'draw_offset':[x0-r['pivot'][0],y0-r['pivot'][1]],'offset':len(blob),'length':len(payload),'codec':codec,'decoded_bytes':len(raw),'crc32':f'{zlib.crc32(payload):08x}','frame_sha256':digest(full_bytes)});blob+=payload
            rows.append({'id':r['id'],'frames':len(rec['frames']),'full_rgba_bytes':rec_full,'cropped_rgba_bytes':rec_crop,'packed_bytes':rec_pack,'source_png_bytes':len(src)});index['records'].append(rec)
    assert len(index['records'])==12 and checks==177
    index['payload']={'name':'watchpack.bin','bytes':len(blob),'sha256':digest(blob)}; index['runtime_authorized']=False
    (a.out/'watchpack.bin').write_bytes(blob);(a.out/'watchpack-index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':'))+'\n');idx=(a.out/'watchpack-index.json').stat().st_size
    report={'schema':'rb04-watchpack-qa-v001','resources':12,'frames_exact_rgba':checks,'source_atlas_png_bytes':png,'full_frames_rgba_bytes':full,'cropped_rgba_bytes':cropped,'pack_payload_bytes':len(blob),'index_bytes':idx,'total_bytes':len(blob)+idx,'max_full_frame_bytes':maximum_full,'max_crop_bytes':maximum_crop,'max_frame_payload_bytes':maximum_payload,'rows':rows,'hardware':'NOT_VERIFIED','runtime':'NOT_VERIFIED','source_scope':'12 candidate FX only; no approved magical families or game assets'}
    (a.out/'watchpack-qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
