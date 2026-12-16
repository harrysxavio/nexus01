"""RB08 independent sprite continuity QA, no runtime or approval mutation.
Run: python rb08_motion_gate.py INPUT_DIR OUTPUT_DIR
Requires Pillow. Input names and exact hashes are pinned to #326/#332.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib, json, sys

FILES = {
    'strike-study-atlas.png': '14529557b039d7a1183c6f2fd8bbdc44ceef6be1710be6e82343975224f5d10c',
    'strike-study-410x502.gif': 'ba376a46683d06dc7b36d5cbc0e47b50d161b7d7a6c55fc016899f9e722b6e2d',
    'tovan-strike-study-key-0.png': '68f12e23cf28cf2b1e55ca94e2a1554004f2991c35a344bf4a0380f360387c4c',
    'tovan-strike-study-key-1.png': 'b807986f451b16ce4dc081da05a295b185def677179aecf5e566997ea09d35f2',
    'tovan-strike-extension-key-v001.png': '30abb22326b4b98f78ac21fa18b4b3832700d6d54da03f55712946c360702a90',
    'tovan-impact-recoil-key-v001.png': '3a81945bc9d2b5bfd1d58842b6974e9459128fce7b8f7afee790d648dd15611e',
    'tovan-skill-ready-key-v001.png': '845f4f7c7ea2792c6324686ca0d9b8c7f90890dd64dc7d32efdb22d85ac55ac6',
}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def runs(xs):
    # Report contiguous contact intervals, inclusive, at the actual ground row.
    out=[]
    for x in xs:
        if not out or x > out[-1][1]+1: out.append([x,x])
        else: out[-1][1]=x
    return out

def metrics(im):
    a=im.getchannel('A'); b=a.getbbox()
    if im.size!=(96,112) or not b or set(a.getdata())-{0,255}: raise ValueError('invalid cell')
    if b[3]!=108: raise ValueError('ground row changed')
    return {'bbox':list(b),'height':b[3]-b[1],'ground_runs':runs([x for x in range(96) if a.getpixel((x,107))]),'opaque_pixels':sum(v==255 for v in a.getdata())}

def run(src,out):
    for name,sha in FILES.items():
        if digest(src/name)!=sha: raise ValueError('hash mismatch: '+name)
    atlas=Image.open(src/'strike-study-atlas.png').convert('RGBA')
    if atlas.size!=(288,112): raise ValueError('atlas dimensions')
    base,prep,ext=[atlas.crop((i*96,0,(i+1)*96,112)) for i in range(3)]
    for i,im in enumerate([prep,ext]):
        if im.tobytes()!=Image.open(src/f'tovan-strike-study-key-{i}.png').convert('RGBA').tobytes(): raise ValueError('atlas/key mismatch')
    poses={'base':base,'rb08_prep':prep,'rb08_ext':ext}
    for label,name in [('rb01_strike','tovan-strike-extension-key-v001.png'),('rb01_recoil','tovan-impact-recoil-key-v001.png'),('rb01_skill','tovan-skill-ready-key-v001.png')]:
        poses[label]=Image.open(src/name).convert('RGBA')
    stats={k:metrics(v) for k,v in poses.items()}
    seq=['base','rb08_prep','rb08_ext','rb08_prep','base']
    expected=[160,300,140,180,220]
    gif=Image.open(src/'strike-study-410x502.gif')
    if gif.size!=(410,502) or gif.n_frames!=5: raise ValueError('GIF geometry')
    delays=[]; frame_hashes=[]
    for i in range(gif.n_frames):
        gif.seek(i);delays.append(gif.info['duration']);frame_hashes.append(hashlib.sha256(gif.convert('RGB').tobytes()).hexdigest())
    if delays!=expected: raise ValueError('GIF timing')
    if frame_hashes[1]!=frame_hashes[3] or frame_hashes[0]!=frame_hashes[4]: raise ValueError('expected repeated frames mismatch')
    edges=[]
    for a,b in zip(seq,seq[1:]):
        edges.append({'from':a,'to':b,'bbox_top_delta_native_px':2*(stats[b]['bbox'][1]-stats[a]['bbox'][1]),'support_from':stats[a]['ground_runs'],'support_to':stats[b]['ground_runs']})
    # Candidate gates are factual blockers, not an aesthetic threshold or approval.
    report={'scope':'Independent QA of real #326/#332 bytes; not approval or production','source_hashes':FILES,'pose_metrics':stats,'gif':{'size':[410,502],'frames':5,'delays_ms':delays,'total_ms':sum(delays),'unique_decoded_frames':len(set(frame_hashes))},'edges':edges,'production_gate':{'state':'BLOCKED','reasons':['recovery repeats preparation','no independently authored recovery','no approved anatomical/identity gate','largest top jump is not a normative threshold but requires visual review']},'comparison':'RB08 line shows stronger full-body gesture; RB01 line preserves original height and outfit more closely. Use RB08 as motion intent only and retain RB01 as identity reference; custodial selection still required.'}
    out.mkdir(parents=True,exist_ok=True)
    (out/'rb08-motion-gate-report-v001.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    # Native-size frames extracted from actual GIF; no simulated movement or editing.
    board=Image.new('RGB',(410*5,530),'#25313b'); draw=ImageDraw.Draw(board)
    for i,label in enumerate(['Neutral','Preparacion','Extension','Retorno repetido','Neutral']):
        gif.seek(i);board.paste(gif.convert('RGB'),(410*i,28));draw.text((410*i+8,7),f'{label} | {delays[i]} ms',fill='white')
    board.save(out/'rb08-strike-native-contact-v001.png')
    return report

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2])),ensure_ascii=False,indent=2))
