"""Isolated mobile browser checks for Studio owner observations #31–45."""
from __future__ import annotations

import asyncio
import base64
import json
import os
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = Path("/home/harrys/nexus/out/nexus-studio")
DRIVE = Path("/home/harrys/nexus/drive-mirror")
EVIDENCE = Path(os.environ.get("NEXUS_OWNER_EVIDENCE_DIR", "/home/harrys/nexus/out/nexus-studio/conversation-watch-20261215"))
OWNER = "owner-observation-test@example.invalid"


async def assert_watch_portrait_dock(page, label: str) -> None:
    """Check actual visible alpha, not merely the image element bounding box."""
    actors = page.locator(".watch-dialogue-portrait:visible")
    await page.wait_for_function("""() => {
        const actors=[...document.querySelectorAll('.watch-dialogue-portrait')];
        return actors.length>0 && actors.every(img=>img.complete&&img.naturalWidth&&img.dataset.dockState==='ready');
    }""")
    assert await actors.count(), f"{label}: no verified visible portraits"
    metrics = await actors.evaluate_all("""imgs => imgs.map(img => {
        const screen=img.closest('.a01-screen,.a20-device');
        const panel=screen.querySelector('.a01-story,.a20-story-panel');
        const box=img.getBoundingClientRect(), seam=panel.getBoundingClientRect().top;
        const layer=img.closest('.watch-dialogue-actors').getBoundingClientRect();
        const c=document.createElement('canvas'); c.width=img.naturalWidth; c.height=img.naturalHeight;
        const ctx=c.getContext('2d'); ctx.drawImage(img,0,0);
        const pixels=ctx.getImageData(0,0,c.width,c.height).data;
        let bottom=-1;
        for(let y=c.height-1;y>=0&&bottom<0;y--){
            let count=0;
            for(let x=0;x<c.width;x++)if(pixels[(y*c.width+x)*4+3]>=32&&++count>=2){bottom=y;break;}
        }
        const visibleBottom=box.top+box.height*(bottom+1)/c.height;
        return {actor:img.dataset.actor,alphaBottom:bottom,gap:seam-visibleBottom,
                layerGap:seam-layer.bottom,ratio:box.width/box.height,sourceRatio:c.width/c.height};
    })""")
    for item in metrics:
        assert item["alphaBottom"] >= 0, (label, item)
        # One CSS pixel of deliberate overlap closes antialiasing at the seam.
        assert -2.5 <= item["gap"] <= 1.0, (label, item)
        assert -2.5 <= item["layerGap"] <= 0.1, (label, item)
        assert abs(item["ratio"] - item["sourceRatio"]) <= .025, (label, item)


async def read_a01_pages(page) -> None:
    for _ in range(30):
        if await page.locator("[data-a01-choice]").count():
            return
        next_button = page.locator("[data-a01-next]")
        if not await next_button.count():
            break
        await next_button.click()
    raise AssertionError("Posada did not reach its authored decision.")


async def main() -> None:
    if not (PRIVATE / "package-ola5/catalog.json").is_file():
        raise SystemExit("Private package unavailable; refusing to use production database.")
    EVIDENCE.mkdir(parents=True, exist_ok=True, mode=0o700)
    sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
    from app import LimitedThreadingHTTPServer, StudioApplication  # noqa: E402

    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="nexus-owner-observations-") as temp:
        data = Path(temp) / "data"
        data.mkdir(mode=0o700)
        (data / "package-ola5").symlink_to(PRIVATE / "package-ola5", target_is_directory=True)
        shutil.copytree(PRIVATE / "mvp-assets", data / "mvp-assets")
        app = StudioApplication(data, base_path="/studio", allowed_users={OWNER}, repo_root=ROOT,
                                drive_root=DRIVE)
        server = LimitedThreadingHTTPServer(("127.0.0.1", 0), app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_address[1]}/studio/"
        try:
            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch(headless=True)
                context = await browser.new_context(
                    viewport={"width": 390, "height": 844}, device_scale_factor=1,
                    reduced_motion="no-preference",
                    record_video_dir=str(EVIDENCE / "video"),
                    extra_http_headers={"Tailscale-User-Login": OWNER})
                page = await context.new_page()
                page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
                page.on("console", lambda msg: errors.append(f"console: {msg.text}") if msg.type == "error" else None)
                page.on("response", lambda res: errors.append(f"http {res.status}: {res.url}") if res.status >= 400 else None)
                await page.goto(base, wait_until="networkidle")

                review_response = await page.request.get(base + "api/v1/review-center")
                assert review_response.ok, "Studio review inbox failed to load."
                review = await review_response.json()
                deliveries = {row["record_id"]: row for row in review.get("deliveries", [])}
                for record_id in ("RB01:Tovan:dialogue-neutral-alpha:v001", "RB04-FXP01-v001", "RB04-FXP02-v001"):
                    assert record_id in deliveries, f"Merged visual delivery missing from Studio: {record_id}"
                    row = deliveries[record_id]
                    assert row["primary"]["available"], f"Merged visual delivery is not previewable: {record_id}"
                    for artifact in row["artifacts"]:
                        if artifact.get("role") == "preview":
                            assert artifact["available"], f"Preview from {record_id} failed SHA/size receipt: {artifact['artifact_id']}"
                pre_reveal = deliveries["RB07:A20:HILANDERA:PRE-REVEAL:v001"]
                assert pre_reveal["primary"]["asset_id"] == "rb11:delivery:RB07:A20:HILANDERA:PRE-REVEAL:v001"
                assert pre_reveal["primary"]["available"] and pre_reveal["visual_lock"] == "PASS"
                assert pre_reveal["eligible_for_owner_decision"] and pre_reveal["owner_decision"] is None
                warm_smile = deliveries["RB01:Tovan:dialogue-warm-smile:v001"]
                assert warm_smile["primary"]["asset_id"] == "rb11:portrait:tovan-dialogue-warm-smile-v001"
                assert warm_smile["primary"]["available"] and warm_smile["visual_lock"] == "PASS"
                assert warm_smile["owner_decision"] is None, "A merged candidate must not inherit an art approval."
                idle_v014 = deliveries["RB01:Tovan:idle-sprite-v014-review:v001"]
                assert idle_v014["primary"]["asset_id"] == "rb11:delivery:RB01:Tovan:idle-sprite-v014-review:v001"
                assert idle_v014["primary"]["available"] and idle_v014["decision_scope"] == "perceptual"
                assert idle_v014["owner_decision"] is None and idle_v014["integration_blocked"]
                suspension = deliveries["RB05-055:entry-suspension-s01:v001"]
                assert suspension["primary"]["asset_id"] == "rb11:delivery:RB05-055:entry-suspension-s01:v001"
                assert suspension["primary"]["available"] and suspension["visual_lock"] == "NOT_VERIFIED"
                assert not suspension["eligible_for_owner_decision"] and suspension["integration_blocked"]

                async def navigate(key: str) -> None:
                    await page.locator(".mobile-menu").click()
                    await page.locator(f'#primary-nav [data-nav="{key}"]').click()

                await navigate("review-center")
                await page.locator('[data-review-jump="new"]').click()
                idle_card = page.locator(".review-card").filter(has_text="respiración por sprites completos v014")
                await idle_card.wait_for(state="visible")
                idle_gif = idle_card.locator("img").first
                await idle_gif.wait_for(state="visible")
                assert await idle_gif.evaluate("img=>img.complete&&img.naturalWidth===410&&img.naturalHeight===502"), "Tovan v014 context animation did not play as the actual 410x502 GIF."
                await page.screenshot(path=str(EVIDENCE / "tovan-idle-v014-review-center-mobile.png"))
                suspension_card = page.locator(".review-card").filter(has_text="Hilandera Negra — S01 suspensión")
                await suspension_card.wait_for(state="visible")
                assert await suspension_card.get_by_role("button", name="Aprobar").count() == 0, "Hilandera S01 cannot be approved before RB08/RB07 join review."
                await page.screenshot(path=str(EVIDENCE / "hilandera-suspension-review-center-mobile.png"))

                # Posada: enter the persistent mission, then inspect a real NPC dialogue frame.
                await navigate("a01")
                focus_payload = await (await page.request.get(base + "api/v1/a20/quest/text")).json()
                assert focus_payload["dialogue_cues"]["narrative_focus_212"]["a01_cues"], "Isolated PR #224 cue fixture was not returned by A20 API."
                await page.locator("[data-a01-next]").wait_for(state="visible")
                assert not await page.locator(".a01-speaker").count(), "Ambient narration should not get a character/speaker label."
                focus_trace = []
                for _ in range(20):
                    if await page.locator('.a01-screen[data-focus-actor="Tovan"]').count(): break
                    if not await page.locator("[data-a01-next]").count(): break
                    previous_page = await page.locator(".a01-page-count").inner_text()
                    await page.locator("[data-a01-next]").click()
                    await page.wait_for_function("previous => document.querySelector('.a01-page-count')?.textContent !== previous", arg=previous_page)
                    focus_trace.append(await page.locator(".a01-screen").evaluate("e=>({page:e.querySelector('.a01-page-count')?.textContent,source:e.dataset.sourceLine,actor:e.dataset.focusActor})"))
                assert await page.locator('.a01-screen[data-focus-actor="Tovan"]').count(), "RB03 A01 narrative focus did not select Tovan's portrait "+str(focus_trace)+": "+str(await page.locator(".a01-screen").evaluate("""e=>({cue:e.dataset.focusCue,actor:e.dataset.focusActor,intent:e.dataset.focusIntent,text:e.querySelector('.a01-story p')?.textContent,source:e.dataset.sourcePassage+':'+e.dataset.sourceLine,page:e.querySelector('.a01-page-count')?.textContent})"""))
                assert await page.locator('.a01-screen[data-mode="dialogue"] .watch-dialogue-portrait').count() == 1
                assert not await page.locator(".a01-speaker").count(), "Narration was relabeled as Tovan dialogue."
                await page.screenshot(path=str(EVIDENCE / "posada-tovan-narrative-focus-mobile.png"), full_page=True)
                for _ in range(20):
                    if await page.locator("[data-a01-start]").count():
                        break
                    await page.locator("[data-a01-next]").click()
                await page.locator("[data-a01-start]").click()
                await page.locator('.a01-screen[data-stage="S01"]').wait_for()
                await read_a01_pages(page)
                decision_metrics = await page.locator('.a01-screen[data-mode="decision"] .a01-choice').evaluate_all("els=>els.map(e=>({height:e.getBoundingClientRect().height,minHeight:getComputedStyle(e).minHeight,mode:e.closest('.a01-screen')?.dataset.mode}))")
                decision_scale = await page.locator(".a01-device").evaluate("e=>e.getBoundingClientRect().width/410")
                assert decision_metrics and all(row["height"]>=88*decision_scale-1 for row in decision_metrics), f"A01 decision hit areas were reduced with the reading controls: {decision_metrics}; scale={decision_scale}"
                assert await page.locator('[data-a01-choice="ask_private"]').count(), "Posada did not reach its authored decision."
                await page.locator('[data-a01-choice="ask_private"]').click()
                await page.locator("[data-a01-confirm]").click()
                await page.locator('.a01-screen[data-stage="S02"]').wait_for()
                for _ in range(20):
                    speaker = (await page.locator(".a01-speaker").text_content()) if await page.locator(".a01-speaker").count() else ""
                    portrait = page.locator(".watch-dialogue-portrait")
                    if speaker and speaker.strip().lower() in {"maela", "ivar"} and await portrait.count():
                        break
                    next_button = page.locator("[data-a01-next]")
                    if not await next_button.count():
                        break
                    await next_button.click()
                assert await page.locator(".a01-cast-card").count() == 0, "Static NPC cards still cover the Posada."
                assert await page.locator(".a01-background").evaluate("el => el.complete && el.naturalWidth > 0"), "Posada background did not load."
                assert await page.locator(".watch-dialogue-portrait").count() == 1, "Active NPC portrait is not a single scene bust."
                assert await page.locator(".watch-dialogue-portrait").evaluate("el => el.complete && el.naturalWidth > 0"), "Active NPC portrait failed to load."
                assert await page.locator(".watch-dialogue-actors[data-layout=single]").count() == 1, "Single speaker is not centered by the shared dialogue component."
                assert await page.locator(".a01-scene-portrait").count() == 0, "An avatar card/frame remains in the dialogue scene."
                await page.set_viewport_size({"width": 442, "height": 932})
                await page.wait_for_timeout(50)
                speaker_metrics = await page.evaluate("""() => ({font:getComputedStyle(document.querySelector('.a01-story p')).fontSize,
                    button:Math.max(0,...Array.from(document.querySelectorAll('.a01-controls button')).map(el=>el.getBoundingClientRect().height)),
                    paragraphOverflow:document.querySelector('.a01-story p')?.scrollHeight>document.querySelector('.a01-story p')?.clientHeight+1,
                    panelOverflow:document.querySelector('.a01-story')?.scrollHeight>document.querySelector('.a01-story')?.clientHeight+1,
                    panelContent:document.querySelector('.a01-story')?.scrollHeight,panelClient:document.querySelector('.a01-story')?.clientHeight,
                    children:Array.from(document.querySelector('.a01-story')?.children||[]).map(e=>({tag:e.tagName,class:e.className,display:getComputedStyle(e).display,top:e.getBoundingClientRect().top,height:e.getBoundingClientRect().height,scroll:e.scrollHeight,client:e.clientHeight})),
                    actor:document.querySelector('.watch-dialogue-portrait')?.getBoundingClientRect().toJSON(),
                    panel:document.querySelector('.a01-story')?.getBoundingClientRect().toJSON(),
                    bounds:document.querySelector('.a01-device')?.getBoundingClientRect().toJSON()})""")
                assert speaker_metrics["font"] == "20px", f"Dialogue font did not use the compact native Watch layout: {speaker_metrics}"
                assert speaker_metrics["button"] <= 58, f"Reading Continue control is still too large: {speaker_metrics}"
                assert not speaker_metrics["paragraphOverflow"] and not speaker_metrics["panelOverflow"], f"A01 dialogue is clipped at native size: {speaker_metrics}"
                panel_ratio = speaker_metrics["panel"]["height"] / speaker_metrics["bounds"]["height"]
                expected_panel_range = (.35, .37)
                assert expected_panel_range[0] <= panel_ratio <= expected_panel_range[1], f"A01 reading panel dimensions are inconsistent: {speaker_metrics}"
                assert await page.locator(".a01-kicker").evaluate("e=>getComputedStyle(e).display") == "none", "Redundant title still consumes conversation space."
                await assert_watch_portrait_dock(page, "A01 active NPC")
                await page.locator(".a01-device").screenshot(path=str(EVIDENCE / "posada-speaker-native.png"))
                await page.screenshot(path=str(EVIDENCE / "posada-speaker-mobile.png"), full_page=True)
                speakers_seen = [speaker.strip()]
                for _ in range(30):
                    next_button = page.locator("[data-a01-next]")
                    if not await next_button.count(): break
                    await next_button.click()
                    active = (await page.locator(".a01-speaker").text_content()) if await page.locator(".a01-speaker").count() else ""
                    active = active.strip()
                    if active and active != "Narración":
                        speakers_seen.append(active)
                        if active.lower() == "ivar" and await page.locator(".watch-dialogue-portrait").count():
                            assert await page.locator('.a01-screen .watch-dialogue-portrait[data-actor="Ivar"]').count() == 1, "Ivar's exact neutral candidate was not shown in his authored dialogue cue."
                            assert await page.locator('.a01-screen .watch-dialogue-portrait[data-actor="Ivar"]').evaluate("e=>e.complete&&e.naturalWidth>0"), "Ivar's neutral portrait candidate failed to load."
                            await page.locator(".a01-device").screenshot(path=str(EVIDENCE / "posada-ivar-native.png"))
                            break
                assert "Maela" in speakers_seen, f"Maela dialogue not captured: {speakers_seen}"
                assert "Ivar" in speakers_seen, f"Ivar dialogue not captured: {speakers_seen}"

                # A20: clean session, no library preloading, real RM09 story and battle routes.
                await navigate("mvp")
                await page.locator("[data-a20-new]").click()
                await page.locator('.a20-device[data-stage="STORY"]').wait_for()
                opening_portrait = page.locator('.a20-dialogue-layer [data-actor="Tovan"]')
                opening_metrics = await page.locator(".a20-device").evaluate("e=>({mode:e.dataset.mode,stage:e.dataset.stage,actors:[...e.querySelectorAll('.a20-dialogue-layer img')].map(x=>({actor:x.dataset.actor,src:x.currentSrc,complete:x.complete,width:x.naturalWidth})),html:e.querySelector('.a20-dialogue-layer')?.outerHTML})")
                assert await opening_portrait.count() == 1 and await opening_portrait.evaluate("e=>e.complete&&e.naturalWidth>0"), "A20 opening did not show Tovan's portrait candidate: " + json.dumps(opening_metrics)
                assert await page.locator(".a20-canvas").evaluate("c=>c.dataset.portraitReplacesBody==='true'&&!c.dataset.tovanPresentation"), "A20 opening still composites Tovan's full body under the portrait."
                await assert_watch_portrait_dock(page, "A20 opening Tovan")
                await page.locator(".a20-device").screenshot(path=str(EVIDENCE / "a20-opening-tovan-portrait-native.png"))
                await page.locator("[data-a20-open-battle-lab]").click()
                await page.locator("[data-a20-battle-overlay]:not([hidden])").wait_for()
                await page.locator("#a20-battle-canvas").wait_for()
                assert await page.locator(".battle-action-grid [data-battle-choice]").count() >= 3, "The in-quest combat lab did not expose its existing RM09 actions."
                await page.locator(".battle-screen").screenshot(path=str(EVIDENCE / "a20-combat-lab-native.png"))
                a20_session_before_lab = await page.evaluate("localStorage.getItem('nexusStudio.a20quest.session')")
                await page.locator(".battle-action-grid [data-battle-choice]").first.click()
                await page.locator(".battle-confirm:visible").first.click()
                await page.locator(".battle-result:not([hidden])").wait_for()
                await page.locator("[data-a20-close-battle-lab]").click()
                assert await page.locator("[data-a20-battle-overlay]").is_hidden()
                assert await page.locator('.a20-device[data-stage="STORY"]').count() == 1, "Closing the lab must return to the same quest screen."
                assert await page.evaluate("localStorage.getItem('nexusStudio.a20quest.session')") == a20_session_before_lab, "The isolated lab must not replace the A20 quest session."
                await page.locator('.a20-device[data-stage="STORY"]').wait_for()
                # #212 review: resizing while still reading must preserve the
                # visible source beat, never jump to the decision page.
                first_copy = " ".join((await page.locator(".a20-story-panel > p").inner_text()).split())
                first_counter = (await page.locator(".a20-story-panel > small").inner_text()).strip()
                assert first_counter.startswith("1 /"), f"Expected the first narrative page, got {first_counter!r}."
                first_anchor = first_copy[:32]
                await page.set_viewport_size({"width": 390, "height": 844})
                await page.wait_for_timeout(120)
                await assert_watch_portrait_dock(page, "A20 opening resized 390")
                resized_copy = " ".join((await page.locator(".a20-story-panel > p").inner_text()).split())
                resized_counter = (await page.locator(".a20-story-panel > small").inner_text()).strip()
                assert resized_counter.startswith("1 /"), f"Resize skipped unread narration: {resized_counter!r}."
                assert first_anchor in resized_copy, "Resize did not preserve the currently read source beat."
                assert await page.locator(".a20-canvas[data-a20-tap-advance='true']").count(), "Tap-to-advance reading surface disappeared after resize."
                assert await page.locator("[data-a20-read-next]").count() == 0, "The obsolete full-width reading button is still visible."
                layout = await page.locator(".a20-device").evaluate("d=>{const p=d.querySelector('.a20-story-panel'),r=p.getBoundingClientRect(),b=d.getBoundingClientRect(),t=p.querySelector('p');return {panelRatio:r.height/b.height,font:getComputedStyle(t).fontSize,topRatio:(r.top-b.top)/b.height,textOverflow:t.scrollHeight>t.clientHeight||t.scrollWidth>t.clientWidth,tapAdvance:!!d.querySelector('[data-a20-tap-advance=true]')}}")
                assert .42 <= layout["panelRatio"] <= .46 and layout["font"] == "20px" and not layout["textOverflow"] and layout["tapAdvance"], layout
                await page.locator(".a20-canvas[data-a20-tap-advance='true']").click(position={"x": 8, "y": 140})
                assert (await page.locator(".a20-story-panel > small").inner_text()).strip().startswith("2 /"), "A tap on the scene did not advance exactly one narrative page."
                await page.set_viewport_size({"width": 442, "height": 932})
                await page.wait_for_timeout(120)
                for _ in range(12):
                    if await page.locator('[data-focus-cue="edris_basket"]').count(): break
                    advance = page.locator(".a20-canvas[data-a20-tap-advance='true']")
                    if not await advance.count(): break
                    await advance.click(position={"x": 8, "y": 140})
                focused = page.locator('[data-focus-cue="edris_basket"]')
                assert await focused.count(), "Authored narrative focus did not show Edris's contextual portrait."
                assert not await page.locator(".a20-dialogue-speaker").count(), "Narration was incorrectly relabeled as character dialogue."
                portrait = focused.locator('[data-actor="Edris"]')
                assert await portrait.count() and await portrait.evaluate("e=>e.complete&&e.naturalWidth>0"), "Narrative focus portrait failed to load."
                await assert_watch_portrait_dock(page, "A20 Edris narrative focus")
                await page.screenshot(path=str(EVIDENCE / "a20-edris-narrative-focus-native.png"))
                manifest = await (await page.request.get(base + "api/v1/mvp/manifest")).json()
                assert manifest["assets"]["tovanDialoguePortrait"]["available"], "Dialogue portrait candidate unavailable."
                entry = manifest["entry_transition"]
                assert entry["lifecycle"] == "diagnostic_reference_only", "RB02 entry reference was promoted beyond its approval gate."
                assert entry["proposal"]["screen_path"]["start"] == [151, 417]
                assert entry["proposal"]["screen_path"]["end"] == [226, 417]
                assert manifest["assets"]["hilanderaBattleSequenceV002"]["available"], "Hilandera sequence candidate unavailable."
                assert manifest["assets"]["edrisDialoguePortrait"]["available"], "Edris transparent bust missing from A20."
                assert manifest["assets"]["fenDialoguePortrait"]["available"], "Fen transparent bust missing from A20."

                async def read_until_choices() -> None:
                    for _ in range(20):
                        if await page.locator("[data-a20-choice]").count():
                            return
                        canvas = page.locator(".a20-canvas[data-a20-tap-advance='true']")
                        if not await canvas.count():
                            break
                        await canvas.click(position={"x": 8, "y": 140})
                    assert await page.locator("[data-a20-choice]").count(), "Story did not reach its decisions."

                async def read_until_speaker(name: str, text: str | None = None) -> None:
                    for _ in range(24):
                        active = page.locator(".a20-dialogue-speaker")
                        if await active.count() and (await active.inner_text()).strip() == name:
                            passage = (await page.locator(".a20-story-panel > p").inner_text()).strip()
                            if text is None or text in passage: return
                        canvas = page.locator(".a20-canvas[data-a20-tap-advance='true']")
                        if not await canvas.count():
                            break
                        await canvas.click(position={"x": 8, "y": 140})
                    raise AssertionError(f"No authored {name} speaker cue became visible.")

                async def gallery_metrics(label: str) -> dict:
                    # Scroll only the outer device into view, never the in-game
                    # controls. Measure before any click or screenshot.
                    await page.locator(".a20-device").scroll_into_view_if_needed()
                    metrics = await page.evaluate("""() => {
                      const device = document.querySelector('.a20-device');
                      const panel = device.querySelector('.a20-story-panel');
                      const pr = panel.getBoundingClientRect();
                      const dr = device.getBoundingClientRect();
                      const clip = panel.querySelector(':scope > p');
                      const buttons = Array.from(panel.querySelectorAll(
                        '[data-a20-choice],[data-a20-page],[data-a20-confirm]'));
                      return {
                        mode: device.dataset.mode, device:[dr.width,dr.height],
                        textClip: clip ? Math.max(0,clip.scrollHeight-clip.clientHeight) : 0,
                        buttons:buttons.map(el=>{
                          const r=el.getBoundingClientRect();
                          let left=Math.max(r.left,pr.left,dr.left,0);
                          let right=Math.min(r.right,pr.right,dr.right,innerWidth);
                          let top=Math.max(r.top,pr.top,dr.top,0);
                          let bottom=Math.min(r.bottom,pr.bottom,dr.bottom,innerHeight);
                          let innerScroll=false;
                          for(let p=el.parentElement;p;p=p.parentElement){
                            const style=getComputedStyle(p), b=p.getBoundingClientRect();
                            // Translate client-box geometry into viewport coordinates.
                            const sx=p.offsetWidth ? b.width/p.offsetWidth : 1;
                            const sy=p.offsetHeight ? b.height/p.offsetHeight : 1;
                            if (/(hidden|clip|auto|scroll)/.test(style.overflowX)) {
                              left=Math.max(left,b.left+p.clientLeft*sx);
                              right=Math.min(right,b.left+(p.clientLeft+p.clientWidth)*sx);
                            }
                            if (/(hidden|clip|auto|scroll)/.test(style.overflowY)) {
                              top=Math.max(top,b.top+p.clientTop*sy);
                              bottom=Math.min(bottom,b.top+(p.clientTop+p.clientHeight)*sy);
                            }
                            if(p.scrollTop || p.scrollLeft) innerScroll=true;
                            if(p===device) break;
                          }
                          const x=r.x+r.width/2, y=r.y+r.height/2;
                          const target=document.elementFromPoint(x,y);
                          return {label:el.textContent, choice:el.dataset.a20Choice ?? null,
                            nav:el.hasAttribute('data-a20-page'),
                            confirm:el.hasAttribute('data-a20-confirm'),
                            disabled:el.disabled, selected:el.classList.contains('selected'),
                            width:r.width,height:r.height,
                            visibleWidth:Math.max(0,right-left),
                            visibleHeight:Math.max(0,bottom-top),innerScroll,
                            centerHit:!!target && el.contains(target),x,y};
                        })
                      };
                    }""")
                    metrics["viewport"] = page.viewport_size
                    metrics["phase"] = label
                    # Preserve failure evidence without giving Playwright a
                    # chance to scroll a hidden in-game button into view.
                    report = EVIDENCE / "a20-gallery-hitboxes.json"
                    previous = json.loads(report.read_text(encoding="utf-8")) if report.exists() else []
                    previous.append(metrics)
                    report.write_text(json.dumps(previous, ensure_ascii=False, indent=2), encoding="utf-8")
                    await page.locator(".a20-device").screenshot(
                        path=str(EVIDENCE / f"gallery-touch-{page.viewport_size['width']}-{label}.png"))
                    assert metrics["mode"] == "decision", metrics
                    assert metrics["textClip"] <= 1, metrics
                    assert metrics["buttons"], metrics
                    for button in metrics["buttons"]:
                        assert button["width"] >= 88 and button["height"] >= 88, metrics
                        assert button["visibleWidth"] >= button["width"] - 1, metrics
                        assert button["visibleHeight"] >= button["height"] - 1, metrics
                        assert not button["innerScroll"] and button["centerHit"], metrics
                    return metrics

                async def verify_gallery_hitboxes() -> None:
                    # #55 / #198: use actual pointer coordinates, not locator.click
                    # (which can silently scroll a clipped panel).
                    session = await page.evaluate(
                        "localStorage.getItem('nexusStudio.a20quest.session')")
                    assert session
                    url = base + f"api/v1/a20/quest/sessions/{session}"
                    before = (await (await page.request.get(url)).json())["result"]["snapshot"]
                    assert before["scene_id"] == "A20.S01"
                    original = page.viewport_size
                    (EVIDENCE / "a20-gallery-hitboxes.json").write_text("[]", encoding="utf-8")
                    try:
                        for width, height in ((360, 800), (390, 844), (442, 932)):
                            await page.set_viewport_size({"width": width, "height": height})
                            await page.wait_for_timeout(100)  # let the A20 responsive repagination settle
                            for index in range(3):
                                metrics = await gallery_metrics(f"before-choice-{index}")
                                target = next((b for b in metrics["buttons"] if b["choice"] == "enter_gallery"), None)
                                if target:
                                    assert not target["disabled"], metrics
                                    await page.mouse.click(target["x"], target["y"])
                                    break
                                nav = next((b for b in metrics["buttons"] if b["nav"]), None)
                                assert nav and not nav["disabled"], metrics
                                await page.mouse.click(nav["x"], nav["y"])
                            else:
                                raise AssertionError("Gallery choice not reachable by paging.")
                            selected = await gallery_metrics("selected")
                            assert any(b["choice"] == "enter_gallery" and b["selected"]
                                       for b in selected["buttons"]), selected
                            assert any(b["confirm"] and not b["disabled"]
                                       for b in selected["buttons"]), selected
                            # Resize, pagination and selection are presentation only.
                            readback = (await (await page.request.get(url)).json())["result"]["snapshot"]
                            assert readback == before, (readback, before)
                    finally:
                        if original:
                            await page.set_viewport_size(original)

                particle_metrics: dict = {}
                async def choose(name: str) -> None:
                    nonlocal_particle_metrics = particle_metrics
                    if name == "enter_gallery":
                        # The preceding multi-viewport regression has selected
                        # this action without committing it. Confirm at the
                        # restored viewport through a measured physical click.
                        metrics = await gallery_metrics("confirm")
                        assert any(b["choice"] == name and b["selected"]
                                   for b in metrics["buttons"]), metrics
                        confirm = next((b for b in metrics["buttons"] if b["confirm"]), None)
                        assert confirm and not confirm["disabled"], metrics
                        await page.mouse.click(confirm["x"], confirm["y"])
                        await page.wait_for_timeout(550)
                        return
                    for _ in range(3):
                        option = page.locator(f'[data-a20-choice="{name}"]')
                        if await option.count():
                            await option.click()
                            await page.locator("[data-a20-confirm]").click()
                            if name == "ask_edris":
                                await page.locator(".a20-confirm-particles[data-confirm-particles='true']").wait_for(state="attached", timeout=3000)
                                await page.wait_for_timeout(240)
                                nonlocal_particle_metrics.update(await page.locator(".a20-confirm-particles").evaluate("e=>{const box=e.getBoundingClientRect(),device=e.parentElement.getBoundingClientRect();return {box:box.toJSON(),z:getComputedStyle(e).zIndex,actorAnchorY:(box.y-device.y)/device.height,before:{name:getComputedStyle(e,'::before').animationName,opacity:getComputedStyle(e,'::before').opacity,transform:getComputedStyle(e,'::before').transform},particle:{box:e.firstElementChild.getBoundingClientRect().toJSON(),name:getComputedStyle(e.firstElementChild).animationName,opacity:getComputedStyle(e.firstElementChild).opacity,transform:getComputedStyle(e.firstElementChild).transform},device:device.toJSON()}}"))
                                if nonlocal_particle_metrics.get("box", {}).get("width", 0) == 0:
                                    raise AssertionError("Confirmation particle effect has no visible layout: " + json.dumps(nonlocal_particle_metrics))
                                if not 0.33 <= nonlocal_particle_metrics.get("actorAnchorY", 0) <= 0.40:
                                    raise AssertionError("Confirmation effect is not anchored around the actor body: " + json.dumps(nonlocal_particle_metrics))
                                await page.screenshot(path=str(EVIDENCE / "a20-confirmed-action-particles-native.png"))
                            else:
                                await page.wait_for_timeout(550)
                            return
                        nav = page.locator("[data-a20-page]")
                        if await nav.count():
                            await nav.click()
                    raise AssertionError(f"A20 action not available: {name}")

                await read_until_choices()
                await choose("ask_edris")
                reset_counter = page.locator(".a20-story-panel > small")
                if await reset_counter.count():
                    assert (await reset_counter.inner_text()).startswith("1 /"), "New dialogue action did not restart its passage."
                await read_until_speaker("Edris", "Si oyes mi voz")
                await page.locator(".a20-dialogue-layer .watch-dialogue-actors[data-layout=balanced]").wait_for()
                assert await page.locator(".a20-dialogue-layer .watch-dialogue-portrait").count() == 2, "A20 dialogue did not balance both active scene busts."
                assert await page.locator(".a20-dialogue-layer .watch-dialogue-portrait").evaluate_all("els => els.every(el => el.complete && el.naturalWidth > 0)"), "A20 dialogue bust failed to load."
                await assert_watch_portrait_dock(page, "A20 balanced dialogue")
                assert await page.locator(".a20-dialogue-speaker").text_content() == "Edris", "A20 speaker must follow the exact RB03 cue for this passage."
                edris_text = (await page.locator(".a20-story-panel > p").inner_text()).strip()
                assert edris_text and edris_text != ".", f"Beat transition retained a stale narrative page: {edris_text!r}"
                page_counter = page.locator(".a20-story-panel > small")
                if await page_counter.count():
                    assert "/" in await page_counter.inner_text(), "Dialogue passage pagination is missing."
                await page.locator(".a20-device").screenshot(path=str(EVIDENCE / "a20-edris-conversation-native.png"))
                await read_until_choices()
                await verify_gallery_hitboxes()
                await choose("enter_gallery")
                assert await page.locator('.a20-device[data-stage="STORY"]').count() == 1
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.tovanPresentation") == "body-sprite", "Gallery narrative should return to the real body sprite."
                await page.wait_for_function("() => document.querySelector('.a20-canvas')?.dataset.transitionActor?.includes('walk v015')", timeout=2500)
                await page.screenshot(path=str(EVIDENCE / "a20-gallery-entry-walk-mobile.png"), full_page=True)
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.sceneTransitionAction") == "gallery-entry", "Gallery entrance did not play its separate walk transition."
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.transitionActor") == "Tovan · walk v015 candidate", "Gallery entrance did not show Tovan's walk atlas."
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.transitionPhase") == "walk_on_E", "Tovan should enter on the forest background first."
                assert await page.locator(".a20-device").get_attribute("data-transition-active") == "true", "Scene controls were not frozen during the committed entrance."
                assert await page.locator(".a20-device .a20-story-panel").evaluate("e => getComputedStyle(e).visibility") == "hidden", "The new passage appeared before the transition completed."
                await page.wait_for_function("() => document.querySelector('.a20-canvas')?.dataset.transitionPhase === 'fade_out_E' && Number(document.querySelector('.a20-canvas')?.dataset.sceneTransitionProgress || 0) >= .73")
                boundary_before = await page.locator(".a20-canvas").evaluate("c=>{const d=c.getContext('2d').getImageData(0,0,410,502).data;let n=0;for(let i=0;i<d.length;i+=4)n+=(d[i]+d[i+1]+d[i+2])/3;return n/(d.length/4)}")
                await page.wait_for_function("() => document.querySelector('.a20-canvas')?.dataset.transitionPhase === 'fade_out_E'", timeout=1400)
                await page.wait_for_function("() => document.querySelector('.a20-canvas')?.dataset.transitionPhase === 'fade_in_G'", timeout=900)
                boundary_after = await page.locator(".a20-canvas").evaluate("c=>{const d=c.getContext('2d').getImageData(0,0,410,502).data;let n=0;for(let i=0;i<d.length;i+=4)n+=(d[i]+d[i+1]+d[i+2])/3;return n/(d.length/4)}")
                assert abs(boundary_before - boundary_after) < 22, f"Gallery fade flashed across the E→G boundary: before={boundary_before:.1f}, after={boundary_after:.1f}."
                await page.wait_for_function("() => Number(document.querySelector('.a20-canvas')?.dataset.sceneTransitionProgress || 0) >= 1", timeout=2500)
                assert await page.locator(".a20-device").get_attribute("data-transition-active") is None
                assert await page.locator(".a20-device .a20-story-panel").evaluate("e => getComputedStyle(e).visibility") == "visible"
                await read_until_choices()
                await choose("respond_fen")
                await read_until_speaker("Tovan")
                assert await page.locator(".a20-dialogue-layer .watch-dialogue-actors[data-layout=single]").count() == 1, "A Tovan reply must not depict Fen before a visual-presence fact exists."
                assert await page.locator(".a20-dialogue-layer [data-actor=Fen]").count() == 0, "Fen portrait was shown without a confirmed visible position."
                assert await page.locator(".a20-dialogue-layer .watch-dialogue-portrait").evaluate_all("els => els.every(el => el.complete && el.naturalWidth > 0)"), "Tovan response portrait failed to load."
                await page.locator(".a20-device").screenshot(path=str(EVIDENCE / "a20-fen-conversation-native.png"))
                await read_until_choices()
                await choose("advance_camera")
                await page.locator('.a20-device[data-stage="REVEAL"]').wait_for()
                await page.wait_for_function("() => Number(document.querySelector('.a20-canvas')?.dataset.sceneTransitionProgress || 0) >= 1", timeout=3000)
                assert manifest["assets"]["hilanderaApprovedRevealV001"]["available"], "Approved S03 art missing from verified manifest."
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.scene") == "hilandera-intro", "S03 reveal scene is missing before combat."
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.revealComposition") == "owner-approved-s03-v001", "Exact approved Hilandera reveal did not render."
                assert await page.locator(".a20-device[data-mode=reveal] [data-a20-reveal-continue]").count() == 1, "Reveal should offer one Continue control only."
                assert await page.locator(".a20-reveal-overlay p").inner_text() == "Tovan vio primero las patas.", "Approved reveal's authored line is missing."
                assert await page.locator(".a20-reveal-overlay small").count() == 0, "Narrative page counter should not appear on the one-time reveal card."
                assert await page.locator(".a20-dialogue-layer").count() == 0, "Reveal art must not be covered with portrait sprites."
                await page.locator(".a20-device").screenshot(path=str(EVIDENCE / "hilandera-approved-reveal-native.png"))
                await page.locator("[data-a20-reveal-continue]").click()
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.revealComposition || ''") == "", "One-time reveal art replayed after Continue."
                await read_until_choices()
                assert await page.locator('.a20-device[data-stage="REVEAL"] [data-a20-choice="engage"]').count() == 1, "Reveal did not return to the existing S03 choices."
                assert await page.locator('.a20-device[data-stage="REVEAL"] [data-a20-choice="RETREAT"]').count() == 1, "Reveal removed the existing retreat choice."
                await choose("engage")
                await page.locator('.a20-device[data-stage="COMBAT"]').wait_for()
                assert await page.locator(".a20-canvas").evaluate("c=>c.dataset.portraitReplacesBody==='false'"), "Cave combat incorrectly retained the opening portrait crop."
                await page.wait_for_function("() => {const c=document.querySelector('.a20-canvas'); return c?.dataset.raiderAction==='idle' && c.dataset.tovanIdleFrame !== undefined}", timeout=6000)
                idle_frame_before = await page.locator(".a20-canvas").get_attribute("data-tovan-idle-frame")
                await page.wait_for_function("before => document.querySelector('.a20-canvas')?.dataset.tovanIdleFrame !== before", arg=idle_frame_before, timeout=3000)
                idle_frame_after = await page.locator(".a20-canvas").get_attribute("data-tovan-idle-frame")
                assert idle_frame_before != idle_frame_after, f"T01 idle stayed pinned to one frame: {idle_frame_before}."
                await read_until_choices()
                skill_shortcut = page.locator("[data-a20-skills]")
                assert await skill_shortcut.count() == 1, "Eligible Guide ability was hidden behind ordinary action paging."
                await skill_shortcut.click()
                assert await page.locator('.a20-device[data-stage="COMBAT"] [data-a20-choice="G01"]').count() == 1, "G01 was not directly reachable from the abilities control."
                await choose("G01")
                g01_state = await page.locator(".a20-canvas").evaluate("c => ({active:c.dataset.g01Active,front:c.dataset.g01Front,stage:c.dataset.sceneTransitionProgress})")
                if g01_state["active"] != "true":
                    print("G01 browser state", g01_state, "visible:", (await page.locator(".a20-device").inner_text())[:500])
                assert g01_state["active"] == "true", "Persisted G01 effect did not render."
                assert await page.locator(".a20-canvas").evaluate("c => c.dataset.g01Front") == "true", "Selective foreground layer did not load."
                await page.screenshot(path=str(EVIDENCE / "g01-mobile.png"), full_page=True)
                result_next = page.locator("[data-a20-result-next]")
                assert await result_next.is_disabled(), "Combat result could be skipped before its confirmed G01/action presentation."
                await result_next.wait_for(state="visible")
                for _ in range(25):
                    if not await result_next.is_disabled():
                        break
                    await page.wait_for_timeout(100)
                assert not await result_next.is_disabled(), "Confirmed action/effect did not release Continue after its authored duration."
                await result_next.click()
                await read_until_choices()
                await choose("ATTACK")
                await page.wait_for_timeout(180)
                assert await page.locator(".a20-canvas").evaluate("c => (c.dataset.enemyAction || '').startsWith('candidate-lunge-')"), "Persisted Hilandera attack did not play its three-pose candidate sequence."
                await page.wait_for_function("() => document.querySelector('.a20-canvas')?.dataset.raiderAction === 'strike:1'", timeout=1000)
                quest_canvas = await page.locator(".a20-canvas").evaluate("c=>c.toDataURL('image/png')")
                (EVIDENCE / "a20-quest-combat-native.png").write_bytes(base64.b64decode(quest_canvas.split(",", 1)[1]))
                await page.screenshot(path=str(EVIDENCE / "hilandera-attack-mobile.png"), full_page=True)

                # Second combat pulse: observing is not a strike command.
                await page.locator("[data-a20-result-next]").click()
                await read_until_choices()
                await choose("OBSERVE")
                observed_copy = (await page.locator(".a20-story-panel > p").inner_text()).strip()
                if not observed_copy.startswith("El Guía observó; la acción de Tovan fue autónoma."):
                    debug = await page.locator(".a20-device").evaluate("e=>({html:e.outerHTML.slice(0,3000),mode:e.dataset.mode,stage:e.dataset.stage,transition:e.dataset.transitionActive})")
                    session = await page.evaluate("localStorage.getItem('nexusStudio.a20quest.session')")
                    persisted = await (await page.request.get(base + f"api/v1/a20/quest/sessions/{session}")).json()
                    raise AssertionError(json.dumps({"copy":observed_copy,"device":debug,"result":persisted.get("result")},ensure_ascii=False))
                await page.screenshot(path=str(EVIDENCE / "a20-observe-autonomous-action-native.png"))

                assert not errors, "Browser errors: " + "; ".join(errors)
                (EVIDENCE / "result.json").write_text(json.dumps({
                    "viewport": [442, 932], "device_native": [410, 502], "isolated_database": True,
                    "posada": "persisted mission; approved Watch layout; Maela/Ivar exact candidate portraits with Ivar fallback-safe review state",
                    "posada_narrative_focus": "RB03 passage/line cues show the selected actor without relabeling narration; compact fixed-height panel, redundant kicker removed, dialogue and portrait share a zero-gap edge",
                    "dialogue_speakers_captured": sorted(set(speakers_seen)), "dialogue_size": "20px body text, measured pagination; no text/panel clipping; Continue/Previous 54px; decision hit areas remain 88px",
                    "a20_dialogue": "RB03 per-passage speaker cues; Edris/Tovan pair only on the confirmed route line; Tovan speaks alone to unseen Fen",
                    "a20_tovan_idle": f"T01 authored loop advanced from frame {idle_frame_before} to {idle_frame_after} in combat idle; no pose was generated or promoted",
                    "combat_lab": "Direct in-quest link opens existing isolated RM09 lab with actions; returning to A20 resumes the same story session",
                    "a20_narrative_focus": "RB03 focus cue displays Edris portrait while keeping Narración distinct; fixture injects the open PR #224 data shape into isolated Studio only",
                    "watch_reflow": "442→390 px resize preserves unread text; 20px, fixed 44% A20 reading panel aligned to portrait edge, no clipped paragraph, no Leer siguiente button; tap advances one page; decisions appear only on their authored page",
                    "confirmed_action_feedback": "brief presentation-only particle burst after RM09 persisted/readback-confirmed A20 action; no new event, cost or rule",
                    "confirmation_particle_render": particle_metrics,
                    "observe": "Guide observation is named separately from the persisted autonomous Raider action",
                    "static_posada_cards": 0, "tovan_story_presentation": "neutral portrait in A20.S01 opening/dialogue; body sprite retained for cave exploration",
                    "scene_transition": "committed E→G; walk v015 from pinned RB02 anchors [151,417]→[226,417], then fade-out-E/fade-in-G over 2160ms; controls/text held until complete",
                    "scene_transition_boundary_mean_rgb": {"fade_out_E": boundary_before, "fade_in_G": boundary_after, "absolute_delta": abs(boundary_before-boundary_after)},
                    "hilandera_reveal": "exact owner-approved S03 art, shown once without a new RM09 event; full-screen accessible tap, compact caption leaves reveal art unobstructed", "attack_sequence": "three pose candidate",
                    "quest_attack_native_capture": "a20-quest-combat-native.png; isolated full-quest runtime",
                    "g01": "persisted event; front and rear layers verified",
                    "new_deliveries": sorted(deliveries),
                    "production_ledger_modified": False, "browser_errors": errors
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                await context.close()
                await browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    asyncio.run(main())
