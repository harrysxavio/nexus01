"""Chromium candidate inspector QA with actual temporary RM09 A01 receipts."""
from pathlib import Path
import json
import sys
import tempfile
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'prototype/runemotion-m01'))
from engine import EventStore, initial_a01_snapshot, resolve_a01_action
from a01_inspector_candidate import inspect_a01

HERE=Path(__file__).resolve().parent

def main():
    checks=0
    with tempfile.TemporaryDirectory() as tmp:
        store=EventStore(Path(tmp)/'test.sqlite3')
        store.lab_create('a01',initial_a01_snapshot('a01'))
        payloads=[inspect_a01(store.path,expected_revision=0)]
        for rev,action in enumerate(('ask_private','mediate','close'),1):
            store.lab_commit_once('a01',{'namespace':'a01','event_id':f'qa-{rev}','revision':rev,'action':action},resolve_a01_action)
            payloads.append(inspect_a01(store.path,expected_revision=rev))
        with sync_playwright() as p:
            # Existing Chromium installation; optional override for server.
            import os
            browser=p.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH') or None,headless=True)
            page=browser.new_page();errors=[];requests=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:requests.append(r.url))
            for width in (360,390,442,1366):
                page.set_viewport_size({'width':width,'height':844})
                for rev,payload in enumerate(payloads):
                    page.set_content('<main><div class="a01-device" style="width:min(410px,100%);height:502px;background:#222">Watch</div><div id="external"></div></main>')
                    page.add_style_tag(content=(HERE/'a01_inspector_view_candidate.css').read_text())
                    page.add_script_tag(content=(HERE/'a01_inspector_view_candidate.js').read_text())
                    page.evaluate('([payload,rev])=>NexusA01InspectorCandidate.render(document.querySelector("#external"),payload,rev)',[payload,rev])
                    panel=page.locator('.rb06-inspector')
                    assert not panel.evaluate('e=>e.open')
                    panel.locator('summary').click()
                    assert panel.evaluate('e=>e.open')
                    assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
                    assert panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                    assert panel.locator('.rb06-events li').count()==rev
                    assert panel.get_by_text('No evaluado',exact=True).count()==5
                    assert 'Revisión confirmada '+str(rev) in panel.inner_text()
                    assert 'El sobre cerrado' not in panel.inner_text() # unchosen ending
                    assert ('Una mesa para dos' in panel.inner_text()) == (rev>=2)
                    assert ('Crónica' in panel.inner_text())
                    assert panel.evaluate('e=>e.getBoundingClientRect().top>=document.querySelector(".a01-device").getBoundingClientRect().bottom')
                    assert page.evaluate('([payload,rev])=>{try{NexusA01InspectorCandidate.render(document.querySelector(".a01-device"),payload,rev);return false}catch{return true}}',[payload,rev])
                    # A stale payload may never be rendered as current progress.
                    page.evaluate('([payload,rev])=>NexusA01InspectorCandidate.render(document.querySelector("#external"),payload,rev+1)',[payload,rev])
                    assert panel.get_by_text('No verificable.',exact=False).count()==1
                    assert panel.locator('.rb06-count').count()==0
                    assert panel.locator('.rb06-events li').count()==0
                    checks+=1
            assert not errors,errors
            assert not requests,requests
            browser.close()
    print(json.dumps({'viewport_revision_cases':checks,'viewports':4,'revisions':4,'errors':0,'network_requests':0,'status':'PASS'}))

if __name__=='__main__': main()
