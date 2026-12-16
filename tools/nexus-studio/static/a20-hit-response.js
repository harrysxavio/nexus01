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
    // Scatter only from opaque target pixels within two pixels of the viewport.
    // Max alpha at overlapping distances gives exactly the original Manhattan mask.
    const offsets=[[0,-1,235],[-1,0,235],[1,0,235],[0,1,235],[0,-2,105],[-1,-1,105],[1,-1,105],[-2,0,105],[2,0,105],[-1,1,105],[1,1,105],[0,2,105]];
    for(let y=Math.max(0,y0-2);y<Math.min(height,y1+2);y++)for(let x=Math.max(0,x0-2);x<Math.min(width,x1+2);x++){
      if(!target[(y*width+x)*4+3])continue;
      for(const [dx,dy,alpha] of offsets){const xx=x+dx,yy=y+dy;if(xx<x0||xx>=x1||yy<y0||yy>=y1)continue;
        const i=(yy*width+xx)*4;if(target[i+3]||other[i+3]||out[i+3]>=alpha)continue;
        out[i]=rgb[0];out[i+1]=rgb[1];out[i+2]=rgb[2];out[i+3]=alpha;
      }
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
  // Translate the descriptor of the sprite actually drawn, never a demo anchor.
  // The caller uses only decoded images loaded from the SHA-verifying server.
  function poseFromDraw(p,assets){
    const m=assets?.[p?.assetKey],im=p?.image||p?.im;
    if(!p||!im||m?.available!==true||!m.url||!Array.isArray(m.dimensions)||
      (im.naturalWidth||im.width)!==m.dimensions[0]||(im.naturalHeight||im.height)!==m.dimensions[1]||
      !Array.isArray(p.cell)||p.cell.length!==2)return null;
    const [w,h]=p.cell,pose={image:im,sha256:m.sha256,verified:true,source:[p.frame*w,0,w,h],dest:[p.x,p.y,p.w||w,p.h||h]};
    return validPose(pose)?pose:null;
  }
  function paintCombatResponses(ctx,timing,result,manifest,elapsed,reduced,drawn,cache,create){
    if(!timing?.freshCombat(result)||reduced||!cache||!drawn)return [];
    const assets={...manifest?.assets,...manifest?.action_candidates?.assets},poses={tovan:poseFromDraw(drawn.tovan,assets),hilandera:poseFromDraw(drawn.hilandera,assets)};
    if(!poses.tovan||!poses.hilandera)return [];
    const output=[];
    for(const [attacker,key] of [["tovan","tovanBattleAttack"],["hilandera","hilanderaBattleSequenceV002"]]){
      // Gate on actual drawn attacker atlas, not simply availability in cache.
      const phase=responsePhase(timing,result,attacker,assets[key],elapsed,drawn[attacker]?.assetKey===key,reduced);
      if(!phase)continue;
      try{if(paintResponse(ctx,phase,poses,cache[phase.target]||(cache[phase.target]={}),create))output.push(phase.target);}catch(_){/* Missing/tainted canvas: keep the authoritative text, no false impact. */}
    }
    return output;
  }
  // FXP04: physical motion decoration, not a collision, projectile, magic skill, or hit.
  const STRIKE_FX_SHA="ea2672b42a146b315d6c7760f06c2e4bfbfdd22bd548bd76623413de90d16ead",STRIKE_LANE=[24,112,134,244];
  function strikeMotionFrame(timing,result,manifest,elapsed,reduced,drawn,image){
    const e=result?.event,b=e?.battle_event||e,a=manifest?.assets||{},clip=a.tovanBattleAttack,fx=a.fxStrikeMotion;
    if(reduced||!timing?.freshCombat(result)||b?.raider_action!=="strike"||b?.tovan_attack!=="golpe_desarmado"||
      !b.body_cues?.includes("TOVAN_ATTACK")||!b.effect_cues?.includes("VFX_STRIKE")||
      drawn?.tovan?.assetKey!=="tovanBattleAttack"||drawn.tovan.frame!==1||
      clip?.sha256!==PROFILES.tovan.sha||JSON.stringify(clip.sequence)!=="[0,1,2]"||JSON.stringify(clip.frame_durations_ms)!=="[260,700,500]"||
      a.cameraC?.sha256!=="023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"||
      fx?.available!==true||!fx.url||fx.sha256!==STRIKE_FX_SHA||JSON.stringify(fx.cell)!=="[128,112]"||JSON.stringify(fx.grid)!=="[4,2]"||
      JSON.stringify(fx.frame_durations_ms)!=="[60,60,60,60,60,60,60,60]"||!image||(image.naturalWidth||image.width)!==512||(image.naturalHeight||image.height)!==224||
      !Number.isFinite(elapsed)||elapsed<260||elapsed>=740)return null;
    const assets={...a,...manifest?.action_candidates?.assets},t=poseFromDraw(drawn.tovan,assets),enemy=poseFromDraw(drawn.hilandera,assets);
    if(!t||!enemy||JSON.stringify(t.source)!=="[192,0,192,224]"||JSON.stringify(t.dest)!=="[8,54,192,224]"||enemy.source[2]!==224||enemy.source[3]!==192||enemy.dest[2]!==224||enemy.dest[3]!==192||JSON.stringify(fx.pivot)!=="[96,56]"||a.cameraC?.available!==true||!a.cameraC?.url||JSON.stringify(clip.pivot)!=="[96,220]"||t.dest[0]+96*t.dest[2]/192!==104||t.dest[1]+220*t.dest[3]/224!==274)return null;
    return {frame:Math.floor((elapsed-260)/60),poses:[t,enemy],origin:[8,126]};
  }
  function paintStrikeMotion(ctx,timing,result,manifest,elapsed,reduced,drawn,image,cache,create,background){
    // Actual decoded background, not merely a manifest entry. Both adapters pass the image drawn on this frame.
    if(!background||background.complete===false||(background.naturalWidth||background.width)!==410||(background.naturalHeight||background.height)!==502)return false;
    const phase=strikeMotionFrame(timing,result,manifest,elapsed,reduced,drawn,image);
    if(!phase||!cache)return false;
    const [x0,y0,x1,y1]=STRIKE_LANE,w=x1-x0,h=y1-y0;
    // ROI buffers, not a full-screen alpha readback. Exclude every nonzero-alpha actor pixel.
    const make=()=>{const c=create();c.width=w;c.height=h;return c;};
    try{
      const mask=cache.mask||(cache.mask=make()),out=cache.out||(cache.out=make()),mc=mask.getContext("2d",{willReadFrequently:true}),fc=out.getContext("2d");
      const key=JSON.stringify(phase.poses.map(p=>[p.sha256,p.source,p.dest]));
      if(cache.key!==key){
        mc.clearRect(0,0,w,h);mc.globalAlpha=1;mc.globalCompositeOperation="source-over";mc.imageSmoothingEnabled=false;
        for(const p of phase.poses){const [x,y,pw,ph]=p.dest;mc.drawImage(p.image,...p.source,x-x0,y-y0,pw,ph);}
        const maskData=mc.getImageData(0,0,w,h);for(let i=3;i<maskData.data.length;i+=4)maskData.data[i]=maskData.data[i]?255:0;
        mc.putImageData(maskData,0,0);cache.key=key;
      }
      fc.clearRect(0,0,w,h);fc.globalAlpha=1;fc.globalCompositeOperation="source-over";fc.imageSmoothingEnabled=false;
      fc.drawImage(image,(phase.frame%4)*128,Math.floor(phase.frame/4)*112,128,112,phase.origin[0]-x0,phase.origin[1]-y0,128,112);
      fc.globalCompositeOperation="destination-out";fc.drawImage(mask,0,0);fc.globalCompositeOperation="source-over";
      ctx.save();ctx.globalAlpha=1;ctx.globalCompositeOperation="source-over";ctx.imageSmoothingEnabled=false;ctx.drawImage(out,x0,y0);ctx.restore();return true;
    }catch(_){return false;}
  }
  const api={responsePhase,outlineRGBA,paintResponse,prepareResponse,poseFromDraw,paintCombatResponses,strikeMotionFrame,paintStrikeMotion};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RB04HitResponse=api;
})(typeof globalThis!=='undefined'?globalThis:this);
