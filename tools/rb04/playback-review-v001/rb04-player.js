/* RB04: isolated, read-only atlas player. No gameplay/event logic. */
(function(root){
  'use strict';
  function frameAt(times, elapsed, loop=false){
    // Durations are milliseconds from the exact source manifest.
    if(!Array.isArray(times)||!times.length||times.some(t=>!Number.isFinite(t)||t<=0)||!Number.isFinite(elapsed)) throw new TypeError('Invalid timing');
    const total=times.reduce((a,b)=>a+b,0);
    let t=Math.max(0,elapsed);
    if(!loop&&t>=total)return -1;
    if(loop)t%=total;
    for(let i=0;i<times.length;i++){if(t<times[i])return i;t-=times[i];}
    return -1;
  }
  function rect(record,i){
    // Coordinates in the existing atlas; no resampling or animation interpolation.
    if(!Number.isInteger(i)||i<0||i>=record.times.length)throw new RangeError('Invalid frame');
    const [w,h]=record.cell,[cols]=record.grid;
    return [(i%cols)*w,Math.floor(i/cols)*h,w,h];
  }
  function frameFor(record,elapsed,reduced=false){
    // Reduced motion: static peak for one-shots; ambient motion suppressed.
    return reduced?(record.loop_runtime?-1:record.peak_visual_index):frameAt(record.times,elapsed,record.loop_runtime);
  }
  function draw(ctx,atlas,record,index,anchor,options={}){
    // Caller must supply a real approved anchor in gameplay; demo uses illustrative anchor only.
    if(index<0)return;
    const [sx,sy,w,h]=rect(record,index),[px,py]=record.pivot;
    if(!Array.isArray(anchor)||anchor.length!==2||anchor.some(x=>!Number.isFinite(x)))throw new TypeError('Anchor required');
    ctx.save();ctx.imageSmoothingEnabled=false;
    if(options.viewport){const [x,y,r,b]=options.viewport;ctx.beginPath();ctx.rect(x,y,r-x,b-y);ctx.clip();}
    ctx.drawImage(atlas,sx,sy,w,h,anchor[0]-px,anchor[1]-py,w,h);ctx.restore();
  }
  const api={frameAt,rect,frameFor,draw};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.RB04Player=api;
})(typeof globalThis!=='undefined'?globalThis:this);
