"""Independently verify the serialized pack with compiled C decoder against exact atlas bytes.
Requires Python, Pillow, NumPy and a host C compiler (not ESP-IDF)."""
import argparse, ctypes as C, hashlib, json, pathlib, subprocess, tempfile, zlib, time, random
from PIL import Image
import numpy as np
P=argparse.ArgumentParser();P.add_argument('--physical',type=pathlib.Path,required=True);P.add_argument('--creative',type=pathlib.Path,required=True);P.add_argument('--pack',type=pathlib.Path,required=True);a=P.parse_args();p=a.pack
idx=json.loads((p/'watchpack-index.json').read_text());blob=(p/'watchpack.bin').read_bytes();assert hashlib.sha256(blob).hexdigest()==idx['payload']['sha256'] and len(blob)==idx['payload']['bytes'];root=pathlib.Path(__file__).parent
with tempfile.TemporaryDirectory() as td:
    lib=pathlib.Path(td)/'decode.so';subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-O2','-shared','-fPIC',str(root/'watchpack_decode.c'),'-o',str(lib)],check=True);fn=C.CDLL(str(lib)).rb04_decode;fn.argtypes=[C.c_int,C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t,C.c_size_t];fn.restype=C.c_int
    tasks=[];expected_offset=0; checks=0;max_working=0
    for r in idx['records']:
        folder=a.physical if r['id'] in ('FXP01','FXP02') else a.creative;path=folder/(r['id']+'_atlas.png');assert hashlib.sha256(path.read_bytes()).hexdigest()==r['source_atlas_sha256'];im=Image.open(path);w,h=r['cell'];cols=im.width//w
        for f in r['frames']:
            assert f['offset']==expected_offset and f['offset']+f['length']<=len(blob);expected_offset+=f['length'];assert f['i']<len(r['times']) and f['ms']==r['times'][f['i']];x,y,cw,ch=f['rect'];assert 0<=x<=x+cw<=w and 0<=y<=y+ch<=h and f['draw_offset']==[x-r['pivot'][0],y-r['pivot'][1]];assert f['decoded_bytes']==cw*ch*4
            i=f['i'];original=im.crop(((i%cols)*w,(i//cols)*h,(i%cols+1)*w,(i//cols+1)*h)).tobytes();tasks.append((r,f,original))
    assert expected_offset==len(blob);random.Random(42).shuffle(tasks)
    for r,f,original in tasks:
        o,l=f['offset'],f['length'];payload=blob[o:o+l];assert f'{zlib.crc32(payload):08x}'==f['crc32'];x,y,w,h=f['rect'];buf=C.create_string_buffer(max(1,w*h*4));inp=C.create_string_buffer(payload);codec={'empty':0,'raw':1,'zrle16':2}[f['codec']];assert fn(codec,inp,l,buf,w*h*4,w*h)==0
        frame=Image.new('RGBA',tuple(r['cell']));
        if w*h:frame.paste(Image.frombytes('RGBA',(w,h),buf.raw[:w*h*4]),(x,y))
        assert frame.tobytes()==original and hashlib.sha256(original).hexdigest()==f['frame_sha256'];checks+=1;max_working=max(max_working,l+w*h*4)
    # Deliberately malformed inputs: zero runs, overrun, truncation, unknown codec, insufficient output.
    cases=[(2,b'\x00\x80',1,4),(2,b'\x02\x80',1,4),(2,b'\x01',1,4),(2,b'\x01\x00\x00',1,4),(2,b'\x01\x80',2,8),(2,b'\x01\x80\x01\x80',1,4),(1,b'123',1,4),(3,b'1234',1,4),(1,b'1234',1,3),(0,b'1',0,0)]
    for codec,data,n,cap in cases:
        out=C.create_string_buffer(b'\xaa'*16);before=out.raw;assert fn(codec,C.create_string_buffer(data),len(data),out,cap,n)!=0 and out.raw==before
    assert checks==177
    report={'schema':'rb04-watchpack-native-qa-v001','host':'C99 compiled with -Wall -Wextra -Werror; host only','exact_frames_random_order':checks,'invalid_streams_rejected_without_writes':len(cases),'max_actual_input_plus_output_bytes':max_working,'index_and_crc_checks':'PASS','hardware':'NOT_VERIFIED','runtime':'NOT_VERIFIED'}
    (p/'native-qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
