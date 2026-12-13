"""Browser probe. All game writes stay in a temporary SQLite database."""
import argparse, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'tools/nexus-studio'))
from app import LimitedThreadingHTTPServer, StudioApplication
parser=argparse.ArgumentParser()
parser.add_argument("nexus",type=Path)
parser.add_argument("chromium",type=Path)
parser.add_argument("out",type=Path)
parser.add_argument("--studio",required=True)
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
 b=w.chromium.launch(executable_path=str(args.chromium.resolve()))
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

 assert not errors and seen=={"maela","ivar","tovan"}, (errors,seen)
server.shutdown()
server.server_close()
sandbox.cleanup()
