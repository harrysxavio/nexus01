/* RB04 presentation-only candidate. No resolver, contact inference or new skill.
 * Use the exact currently drawn pose and verified asset, never a demo anchor.
 * All coordinates are native 410x502. Keep the existing HUD lane protected. */
(function(root){
  'use strict';
  const W=410,H=502;
  const RECT=[24,78,386,278]; // excludes top quest condition meters and lower controls
  const PROFILES={
    tovan:{sha:'668ce8ce442c7bfcb613864b9e517837d08bb8fc43fb5b8a3e1fe3557c2ee6b6',sequence:[0,1,2],times:[260,700,500],start:260,length:200,target:'hilandera',rgb:[255,217,142]},
    hilandera:{sha:'a62273b90ee33f54e02142cbfede4fb1ecd777f8e78b49b8b8034766e4022518',sequence:[0,1,2,1,0],times:[180,100,140,120,220],start:280,length:140,target:'tovan',rgb:[255,132,99]}
  };
  function responsePhase(timing,result,attacker,clip,elapsed,poseAvailable,reduced=false){
    const p=PROFILES[attacker];
    if(!p||!timing?.impactPhase||clip?.sha256!==p.sha||JSON.stringify(clip.sequence)!==JSON.stringify(p.sequence)||JSON.stringify(clip.frame_durations_ms)!==JSON.stringify(p.times)||!Number.isFinite(elapsed)||elapsed<p.start||elapsed>=p.start+p.length||!timing.impactPhase(result,attacker,clip,elapsed,poseAvailable,reduced))return null;
    // A short, decaying response marks the confirmed damage, NOT an anatomical hit point.
    const remaining=1-(elapsed-p.start)/p.length;
    return {target:p.target,opacity:0.86*remaining,rgb:p.rgb};
  }
  function outlineRGBA(target,other,width,height,rect=RECT,rgb=[255,217,142]){
    if(!Number.isInteger(width)||!Number.isInteger(height)||width<1||height<1||width>W||height>H||target?.length!==width*height*4||other?.length!==target.length)throw Error('invalid projected masks');
    const [x0,y0,x1,y1]=rect;
    if(!rect.every(Number.isInteger)||x0<0||y0<0||x1>width||y1>height||x0>=x1||y0>=y1)throw Error('invalid viewport');
    const out=new Uint8ClampedArray(target.length);
    // Strict nonzero-alpha exclusion preserves even antialiased edge pixels of both actors.
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
      const i=(y*width+x)*4;
      if(target[i+3]||other[i+3])continue;
      let nearest=3;
      for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){
        const xx=x+dx,yy=y+dy,d=Math.abs(dx)+Math.abs(dy);
        if(d>2||d>=nearest||xx<0||yy<0||xx>=width||yy>=height)continue;
        if(target[(yy*width+xx)*4+3])nearest=d;
      }
      if(nearest<=2){out[i]=rgb[0];out[i+1]=rgb[1];out[i+2]=rgb[2];out[i+3]=nearest===1?235:105;}
    }
    return out;
  }
  function validPose(p){return p?.verified===true&&typeof p.sha256==='string'&&/^[a-f0-9]{64}$/.test(p.sha256)&&p.image&&Array.isArray(p.source)&&p.source.length===4&&p.source.every(Number.isInteger)&&p.source[0]>=0&&p.source[1]>=0&&p.source[2]>0&&p.source[3]>0&&p.source[0]+p.source[2]<=(p.image.naturalWidth||p.image.width)&&p.source[1]+p.source[3]<=(p.image.naturalHeight||p.image.height)&&Array.isArray(p.dest)&&p.dest.length===4&&p.dest.every(Number.isInteger)&&p.dest[2]>0&&p.dest[3]>0;}
  function makeBuffer(create){const c=create();c.width=W;c.height=H;return c;}
  function prepareResponse(phase,target,other,cache,create){
    if(!phase||!validPose(target)||!validPose(other)||!cache||!Array.isArray(phase.rgb))return null;
    // Bounded single-entry cache. Rebuild only on a different actual pose/position.
    const key=JSON.stringify([phase.target,phase.rgb,target.sha256,target.source,target.dest,other.sha256,other.source,other.dest]);
    if(cache.key===key&&cache.out)return cache.out;
    const a=cache.a||(cache.a=makeBuffer(create)),b=cache.b||(cache.b=makeBuffer(create)),out=cache.out||(cache.out=makeBuffer(create));
    const raster=(canvas,p)=>{const c=canvas.getContext('2d',{willReadFrequently:true});c.clearRect(0,0,W,H);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.imageSmoothingEnabled=false;c.drawImage(p.image,...p.source,...p.dest);return c.getImageData(0,0,W,H).data;};
    const rgba=outlineRGBA(raster(a,target),raster(b,other),W,H,RECT,phase.rgb);
    const c=out.getContext('2d'),im=c.createImageData(W,H);im.data.set(rgba);c.putImageData(im,0,0);cache.key=key;return out;
  }
  function paintResponse(ctx,phase,poses,cache,create){
    if(!phase||!Number.isFinite(phase.opacity)||phase.opacity<=0||phase.opacity>1||!['tovan','hilandera'].includes(phase.target))return false;
    const other=phase.target==='tovan'?'hilandera':'tovan',out=prepareResponse(phase,poses?.[phase.target],poses?.[other],cache,create);
    if(!out)return false;
    ctx.save();ctx.globalCompositeOperation='source-over';ctx.globalAlpha=phase.opacity;ctx.imageSmoothingEnabled=false;ctx.drawImage(out,0,0);ctx.restore();return true;
  }
  const api={responsePhase,outlineRGBA,paintResponse,prepareResponse};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RB04HitResponse=api;
})(typeof globalThis!=='undefined'?globalThis:this);
