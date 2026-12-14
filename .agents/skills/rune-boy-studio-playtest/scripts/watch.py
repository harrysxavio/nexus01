"""Browser probe. All game writes stay in a temporary SQLite database."""
import argparse, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'tools/nexus-studio'))
from app import LimitedThreadingHTTPServer, StudioApplication
parser=argparse.ArgumentParser()
parser.add_argument("nexus",type=Path)
parser.add_argument("out",type=Path)
parser.add_argument("--studio",required=True)
parser.add_argument("--chromium",type=Path,help="Optional Chromium executable override; defaults to Playwright's installed browser")
args=parser.parse_args()
if not args.studio.startswith("https://") or not args.studio.endswith("/studio/"):
    parser.error("Use the private Studio HTTPS URL with trailing slash")
args.out.mkdir(mode=0o700,parents=True,exist_ok=True)
private=args.nexus.resolve()/'out/nexus-studio'
identity="watch-isolated"
seen=set()
errors=[]
sandbox=tempfile.TemporaryDirectory()
data=Path(sandbox.name)
for folder in ("package-ola5","mvp-assets"):
    (data/folder).symlink_to(private/folder,target_is_directory=True)
app=StudioApplication(data,base_path="/studio",allowed_users={identity},catalog_path=private/'catalog.json',
                      repo_root=root,drive_root=args.nexus.resolve()/'drive-mirror')
server=LimitedThreadingHTTPServer(("127.0.0.1",0),app)
isolated=f"http://127.0.0.1:{server.server_port}"
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as w:
 browser_path=args.chromium
 if browser_path is None:
  installed=Path(w.chromium.executable_path)
  browser_path=installed if installed.is_file() else None
  if browser_path is None:
   # Ubuntu server may have Playwright's headless-shell package without its full GUI browser.
   browser_path=next(iter(sorted(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell'))),None)
 if browser_path is None or not browser_path.is_file():
  parser.error("Chromium executable unavailable. Install the Playwright browser in the project environment or pass --chromium explicitly.")
 b=w.chromium.launch(executable_path=str(browser_path.resolve()))
 p=b.new_page(viewport={'width':360,'height':800},is_mobile=True,has_touch=True,service_workers="block")
 import urllib.parse
 def isolate(route):
  req=route.request
  if req.method=='GET':return route.continue_()
  base=isolated
  path=urllib.parse.urlsplit(req.url).path
  if req.method!='POST' or not any('/api/v1/'+x+'/' in path for x in ('sanctuary','mvp','a01')):return route.abort()
  response=p.request.post(base+path,data=req.post_data,headers={'Origin':base,'Content-Type':'application/json','Tailscale-User-Login':identity})
  if response.status>=400:print('post failed',path,response.status)
  route.fulfill(response=response)
 p.route('**/*',isolate)
 def snap(name):
  p.wait_for_timeout(300)
  p.screenshot(path=args.out/(name+'.png'))
 p.set_default_timeout(20000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 def click(selector):p.locator(selector).first.click()
 def nav(key):
  p.goto(args.studio,wait_until='domcontentloaded')
  if key=='mvp':
   click('.home-play-card[data-nav="mvp"]')
   p.locator('.simulator-frame').wait_for()
  else:
   click('#mobile-menu')
   click('#sidebar [data-nav="'+key+'"]')
 def check():
  return p.evaluate("""()=>{let s=document.querySelector('.a01-story'), c=document.querySelector('.a01-controls');return [s.parentElement.getBoundingClientRect().top-s.getBoundingClientRect().top,s.scrollHeight-s.clientHeight,s.getBoundingClientRect().bottom-c.getBoundingClientRect().top,document.body.scrollWidth-innerWidth]}""")
 for branch,ending in [('ask_private','mediate'),('observe','guard')]:
  if branch=='ask_private':nav('a01')
  click('[data-a01-start]' if branch=='ask_private' else '[data-a01-replay]')
  p.wait_for_selector('[data-stage=S01]')
  for i in range(90):
   if i==2:snap(branch)
   if p.locator('.a01-speaker-portrait').count():
    who=p.locator('.a01-speaker').first.inner_text().lower()
    if who in ('ivar','maela','tovan') and who not in seen:
     print('portrait',who,p.locator('.a01-speaker-portrait').evaluate('el=>el.decode().then(()=>el.naturalWidth)'))
     seen.add(who)
     snap(who)
   issue=check()
   assert max(issue)<=1,(i,issue)
   if p.query_selector('[data-a01-next]'):click('[data-a01-next]')
   elif p.query_selector('[data-a01-confirm]'):
    if branch=='observe':click('[data-a01-choice-page]')
    click('[data-a01-choice='+branch+']')
    click('[data-a01-confirm]')
    p.wait_for_selector('[data-stage=S02]')
   elif p.query_selector('[data-a01-mediate]'):
    click('[data-a01-'+ending+']')
    p.wait_for_selector('[data-stage=END]')
   elif p.query_selector('[data-a01-close]'):
    click('[data-a01-close]')
    p.wait_for_selector('[data-stage=DONE]')
   else:break
  assert i<{'mediate':41,'guard':34}[ending] and p.locator('[data-stage=DONE]').count()
  snap(ending)
  print(branch,i,p.inner_text('.a01-controls'))
 nav('sanctuary')
 click('[data-sanctuary-start]')
 click('[data-sanctuary-action=autonomous]')
 p.wait_for_timeout(800)
 snap('santuario')
 print(p.inner_text('.sanctuary-stage'))

 nav('mvp')
 for c in ['A','B','O','G01']:
  click('[data-action=mvp-quick-combat]' if c=='A' else '.sim-stage [data-action=mvp-quick-combat]')
  p.wait_for_selector('[data-mvp-choice]')
  if c=='A':
   p.wait_for_selector('.mvp-candidate-tovan[data-active-frame="1"]',timeout=5000)
   snap('hold')
  if not p.query_selector('[data-mvp-choice='+c+']'):click('[data-mvp-choice-page]')
  click('[data-mvp-choice='+c+']')
  click('[data-action=mvp-confirm]')
  print(c,p.inner_text('.mvp-action-outcome'))
  snap(c)
  p.wait_for_timeout(1400)
  click('.sim-stage [data-action=finish-mvp]')
  print('recap',p.inner_text('.pulse-recap'))
  assert p.locator('.pulse-recap tbody tr').count()==['A','B','O','G01'].index(c)+1
  snap('recap'+c)


 # RB07 #19 / issue #130: exercise the normal route independently of quick combat.
 # Keep the previous four equivalent encounter tests; only discard the browser's
 # session pointer, never a persisted session or any production ledger entry.
 p.evaluate("localStorage.removeItem('nexusStudio.mvp.session')")
 nav('mvp')
 if not p.locator('.sim-stage [data-action=mvp-read-next]').count() and not p.locator('.sim-stage [data-action=start-mvp]').count():
  p.locator('.sim-stage [data-action=restart-mvp]').wait_for()
  click('.sim-stage [data-action=restart-mvp]')
  p.locator('.sim-stage [data-action=mvp-read-next]').wait_for()
 p.emulate_media(reduced_motion="no-preference")
 for _ in range(20):
  if not p.locator('.sim-stage [data-action=mvp-read-next]').count():
   break
  click('.sim-stage [data-action=mvp-read-next]')
 if not p.locator('[data-action=start-mvp]').count():
  snap('manual-route-ready-state-fail')
  raise AssertionError('Start action missing on normal route; actions=' + str(p.locator('[data-action]').evaluate_all("xs=>xs.map(x=>x.dataset.action)")))
 click('[data-action=start-mvp]')
 p.wait_for_selector('.sim-stage [data-action=mvp-advance]')
 route_cases=[
  ("E","U","E",[176,442],[212,442]),
  ("U","G","G",[216,438],[252,438]),
  ("G","C","C",None,None),
 ]
 for revision,(before,after,scene,start,end) in enumerate(route_cases,1):
  # Sample the actual painted actor, not merely a CSS class or a receipt.
  # Stage-relative coordinates compensate for the mobile fit transform.
  p.evaluate("""() => {
   const samples=[]; window.rb07RouteSamples=samples;
   const token={}; window.rb07RouteToken=token;
   const begin=performance.now();
   function tick(now){
    if(window.rb07RouteToken!==token || now-begin>8000)return;
    const stage=document.querySelector('.sim-stage');
    const actor=stage?.querySelector('.mvp-walker.is-moving');
    if(actor && stage.offsetWidth && stage.offsetHeight){
     const r=actor.getBoundingClientRect(),s=stage.getBoundingClientRect();
     const sx=s.width/stage.offsetWidth,sy=s.height/stage.offsetHeight;
     if(sx>0&&sy>0){
      const css=getComputedStyle(actor);
      samples.push({t:now,x:(r.left-s.left)/sx+96,
                    y:(r.top-s.top)/sy+216,
                    frame:css.backgroundPositionX,
                    animation:css.animationName});
     }
    }
    requestAnimationFrame(tick);
   }
   requestAnimationFrame(tick);
  }""")
  with p.expect_response(lambda response: response.request.method=="POST"
                         and response.url.split("?")[0].endswith("/advance")) as pending:
   click('.sim-stage [data-action=mvp-advance]')
  response=pending.value
  assert response.ok, ("route HTTP",revision,response.status)
  result=response.json()["result"]
  event=result["event"]
  state=result["snapshot"]
  assert result["status"]=="ok" and "readback_ok" in result["trace"], (revision,result["status"])
  assert event["persisted"] is True and event["storage_receipt_valid"] is True
  assert event["campaign_write"] is False and state["revision"]==revision
  assert event["node_before"]==before and state["node"]==after and state["scene"]==scene
  assert event["damage_applied"]==0 and event["cost_applied"]==0
  if start is not None:
   motion=event["motion"]
   assert motion["start"]==start and motion["end"]==end and motion["duration_ms"]==1080
   p.wait_for_selector('.sim-stage .mvp-walker.is-moving',timeout=5000)
   snap("route-"+before+"-"+after+"-moving")
   # Observe a full native cycle. Capturing only the end pose cannot pass.
   p.wait_for_timeout(1200)
   samples=p.evaluate("window.rb07RouteSamples")
   assert len(samples)>=8, ("no visible walk",before,len(samples))
   xs=[sample["x"] for sample in samples]
   ys=[sample["y"] for sample in samples]
   frames={sample["frame"] for sample in samples}
   assert abs(min(xs)-start[0])<=6 and abs(max(xs)-end[0])<=3, (before,min(xs),max(xs))
   # The authored route keeps the actor within a 5px vertical band while backgrounds change.
   # The browser measures DOM bounds, not the art's foot pixel, so allow 1px raster rounding.
   assert max(abs(y-start[1]) for y in ys)<=6, ("vertical drift",before,ys)
   assert len(frames)>=6, ("atlas not advancing",before,frames)
   assert any("mvp-walk-move" in sample["animation"] for sample in samples)
   print("RB07 route",before,after,"samples",len(samples),"x span",round(max(xs)-min(xs),1),"atlas positions",len(frames))
  else:
   # G -> C is a committed scene transition, not a verified physical walk.
   assert event["motion"] is None
   p.wait_for_selector('.sim-stage .mvp-candidate-enemy')
   assert not p.locator('.sim-stage .mvp-walker.is-moving').count()
  p.evaluate("window.rb07RouteToken=null")
  snap("route-"+before+"-"+after+"-after")
 # Only reveal the threat after C is confirmed; no pulse before intervention.
 click('.sim-stage [data-action=mvp-announce]')
 p.wait_for_selector('.sim-stage [data-mvp-choice]')
 assert not p.locator('.sim-stage .mvp-action-outcome').count()
 snap("route-normal-hold")

 assert not errors and seen=={"maela","ivar","tovan"}, (errors,seen)
server.shutdown()
server.server_close()
sandbox.cleanup()
