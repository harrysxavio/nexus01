"""Browser acceptance for the isolated RB04 atlas player. Requires Playwright/Chromium."""
import argparse,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
P=argparse.ArgumentParser();P.add_argument('html',type=Path);P.add_argument('--report',type=Path,required=True);P.add_argument('--screenshot',type=Path);P.add_argument('--chromium',default='/usr/bin/chromium');a=P.parse_args()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=a.chromium,headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);errors=[];network=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if r.url.startswith(('https:','http:')) else None)
    page.set_content(a.html.read_text(), wait_until='load');page.wait_for_selector('body[data-ready=true]');assert page.locator('#effect option').count()==12
    # Walk every original frame and every timing boundary using the browser's real canvas.
    results=page.evaluate('''() => {
      let checks=0, rendered=0, exterior=0, rects=0, changed=0;
      const canvas=document.getElementById('screen'), ctx=canvas.getContext('2d');
      const pixel=()=>ctx.getImageData(0,0,410,502).data;
      const outsideSame=(base,other)=>{for(let y=0;y<502;y++)for(let x=0;x<410;x++)if(x<24||x>=386||y<50||y>=278){let k=(y*410+x)*4;for(let c=0;c<4;c++)if(base[k+c]!==other[k+c])return false}return true};
      for(const [n,r] of reviewTest.records.entries()){
        reviewTest.select(n);reviewTest.seek(0);const base=pixel();let elapsed=0;
        for(let i=0;i<r.times.length;i++){
          if(RB04Player.frameAt(r.times,elapsed,r.loop_runtime)!==i||RB04Player.frameAt(r.times,elapsed+r.times[i]-0.001,r.loop_runtime)!==i)throw Error(r.id+' timing');checks+=2;
          const [x,y,w,h]=RB04Player.rect(r,i);if(x<0||y<0||x+w>r.cell[0]*r.grid[0]||y+h>r.cell[1]*r.grid[1])throw Error(r.id+' rect');rects++;
          reviewTest.seek(i);const other=pixel();if(!outsideSame(base,other))throw Error(r.id+' exterior');exterior++;if(other.some((v,j)=>v!==base[j]))changed++;rendered++;elapsed+=r.times[i];
        }
        if(RB04Player.frameAt(r.times,elapsed,r.loop_runtime)!==(r.loop_runtime?0:-1))throw Error(r.id+' end');checks++;
        if(RB04Player.frameFor(r,0,true)!==(r.loop_runtime?-1:r.peak_visual_index))throw Error(r.id+' reduced');checks++;
      }
      return {timing_checks:checks,rectangles:rects,rendered_frames:rendered,viewport_checks:exterior,frames_different_from_first:changed};
    }''')
    assert results['rendered_frames']==177 and results['viewport_checks']==177 and results['rectangles']==177
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.select_option('#effect','0');page.click('#play');page.wait_for_timeout(1100);assert page.locator('#counter').inner_text()=='Sin efecto / fin';page.click('#reduced');assert page.locator('#counter').inner_text()=='6 / 12';page.select_option('#effect','10');assert page.locator('#counter').inner_text()=='Sin efecto / fin';page.click('#reduced');page.click('#play');page.wait_for_timeout(250);page.click('#pause');old=page.locator('#counter').inner_text();page.wait_for_timeout(250);assert page.locator('#counter').inner_text()==old
    page.click('#isolated');assert page.locator('#isolated').get_attribute('aria-pressed')=='true';page.click('#context');page.select_option('#effect','4');page.evaluate('reviewTest.seek(reviewTest.records[4].peak_visual_index)');
    if a.screenshot:page.screenshot(path=str(a.screenshot),full_page=True)
    assert not errors and not network,(errors,network)
    b.close()
report={'schema':'rb04-playback-qa-v001','html_sha256':hashlib.sha256(a.html.read_bytes()).hexdigest(),'browser':'Chromium headless 390×844','resources':12,**results,'controls':'PASS: one-shot stop, reduced static peak, reduced ambient disabled, play/pause, isolated/context','mobile_no_horizontal_overflow':True,'page_errors':errors,'external_network_requests':network,'gameplay_integration':'NOT_VERIFIED','hardware':'NOT_VERIFIED','scope':'isolated atlas player; static source compositions and illustrative anchors; not live Studio'}
a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
