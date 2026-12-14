"""Isolated real-browser acceptance for the direct A20 combat laboratory path.

Run only against an isolated loopback Studio instance. This script creates RM09
MVP sessions and deliberately checks replay/conflict behavior; it must not run
against the owner's production database.
"""
import asyncio
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urljoin

from playwright.async_api import async_playwright


BASE = os.environ["NEXUS_STUDIO_BASE_URL"].rstrip("/") + "/"
IDENTITY = os.environ["NEXUS_STUDIO_TEST_IDENTITY"]
BROWSER = os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"]
EVIDENCE = Path(os.environ["NEXUS_STUDIO_EVIDENCE_DIR"])


async def start_story_combat(page):
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.home-play-card[data-nav="mvp"]').click()
    await page.locator('.sim-stage [data-action]').first.wait_for(timeout=10000)
    while await page.locator('.sim-stage [data-action="mvp-read-next"]').count():
        await page.locator('.sim-stage [data-action="mvp-read-next"]').click()
    async with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/mvp/start")):
        await page.locator('.sim-stage [data-action="start-mvp"]').click()
    await page.wait_for_function("() => document.querySelector('.sim-stage')?.dataset.storyStage === 'routeE'")
    for target in ("routeU", "routeG"):
        async with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/advance")):
            await page.locator('.sim-stage [data-action="mvp-advance"]:not([disabled])').click()
        await page.wait_for_function(
            f"() => document.querySelector('.sim-stage')?.dataset.storyStage === '{target}'",
            timeout=10000)
        await page.wait_for_function("""() => {
          const advance=document.querySelector('.sim-stage [data-action="mvp-advance"]');
          const page=document.querySelector('.sim-stage [data-action="mvp-read-next"]');
          return (page && !page.disabled) || (advance && !advance.disabled);
        }""", timeout=5000)
        while await page.locator('.sim-stage [data-action="mvp-read-next"]').count():
            await page.locator('.sim-stage [data-action="mvp-read-next"]').click()
    async with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/advance")):
        await page.locator('.sim-stage [data-action="mvp-advance"]:not([disabled])').click()
    await page.wait_for_function(
        "() => document.querySelector('.sim-stage')?.dataset.storyStage === 'chamber'",
        timeout=10000)
    await page.locator('.sim-stage [data-action="mvp-read-next"], .sim-stage [data-action="mvp-announce"]').first.wait_for(timeout=10000)
    while await page.locator('.sim-stage [data-action="mvp-read-next"]').count():
        await page.locator('.sim-stage [data-action="mvp-read-next"]').click()
    await page.locator('.sim-stage [data-action="mvp-announce"]').wait_for(timeout=10000)
    await page.locator('.sim-stage [data-action="mvp-announce"]').click()
    await page.locator('[data-mvp-choice="A"]').wait_for(timeout=10000)


async def run_manual_route(browser):
    """Issue #130 / request #19: prove animation, not merely route state.

    Use the same isolated loopback server as the existing combat acceptance.
    The authored lab route has two movement descriptors (E->U, U->G);
    G->C is a logical transition with no authorized walk descriptor.
    """
    context = await browser.new_context(
        viewport={"width": 390, "height": 844},
        reduced_motion="no-preference",
        extra_http_headers={"Tailscale-User-Login": IDENTITY},
    )
    page = await context.new_page()
    reports = []
    try:
        await page.goto(BASE, wait_until="networkidle")
        await page.locator('.home-play-card[data-nav="mvp"]').click()
        await page.locator('.sim-stage [data-action]').first.wait_for()
        story_response = await page.request.get(BASE + 'api/v1/mvp/story')
        assert story_response.ok
        passages = (await story_response.json())["passages"]
        assert "Edris" not in json.dumps(passages, ensure_ascii=False)
        assert "Fen" not in json.dumps(passages, ensure_ascii=False)
        assert "La Arboleda de las Costillas" in await page.locator(".mvp-story").inner_text()
        await page.locator(".sim-stage").screenshot(path=str(EVIDENCE / "story-opening-390x844.png"))
        manifest_response = await page.request.get(BASE + 'api/v1/mvp/manifest')
        assert manifest_response.ok
        walk = (await manifest_response.json())["assets"]["tovanWalk"]
        assert walk["available"] and walk["revision"] == "v015", walk
        atlas_response = await page.request.get(urljoin(BASE, walk["url"]))
        assert atlas_response.ok
        walk_sha256 = hashlib.sha256(await atlas_response.body()).hexdigest()
        assert walk_sha256 == walk["sha256"] == "ea1b2d3a521f6e21c1f0bc41913abd07322993fb50540a3930a735a390472b10"
        while await page.locator('.sim-stage [data-action="mvp-read-next"]').count():
            await page.locator('.sim-stage [data-action="mvp-read-next"]').click()
        await page.locator('.sim-stage [data-action="start-mvp"]').click()
        await page.locator('.sim-stage [data-action="mvp-advance"]').wait_for()
        session = await page.evaluate("localStorage.getItem('nexusStudio.mvp.session')")
        assert session
        for revision, before, after, expected_scene, motion_expected in (
                (1, "E", "U", "E", True),
                (2, "U", "G", "G", True),
                (3, "G", "C", "C", False)):
            while await page.locator('.sim-stage [data-action="mvp-read-next"]').count():
                await page.locator('.sim-stage [data-action="mvp-read-next"]').click()
            async with page.expect_response(
                    lambda r: r.request.method == "POST" and
                    r.url.endswith(f"/mvp/sessions/{session}/advance")) as pending:
                await page.locator('.sim-stage [data-action="mvp-advance"]').click()
            response = await pending.value
            assert response.ok
            result = (await response.json())["result"]
            event, state = result["event"], result["snapshot"]
            assert result["status"] == "ok", result
            assert {"commit_ok", "readback_ok"}.issubset(result["trace"]), result
            assert event["persisted"] is True and event["storage_receipt_valid"] is True
            assert event["campaign_write"] is False
            assert (event["node_before"], event["node_after"]) == (before, after)
            assert state["revision"] == revision and state["node"] == after
            assert state["scene"] == expected_scene
            assert event["cost_applied"] == 0 and event["damage_applied"] == 0
            report = {"event_id": event["event_id"], "revision": revision,
                      "from": before, "to": after, "motion_expected": motion_expected,
                      "walk_revision": walk["revision"], "walk_sha256": walk_sha256}
            if motion_expected:
                motion = event["motion"]
                assert motion["duration_ms"] == 1080
                assert motion["end"][0] - motion["start"][0] == 36
                assert motion["physical_route_verified"] is False
                walker = page.locator(".sim-stage .mvp-walker.is-moving")
                await walker.wait_for(state="visible", timeout=3000)
                next_action = page.locator('.sim-stage [data-action="mvp-advance"]')
                assert await next_action.is_disabled(), "route advanced before walk presentation ended"
                # Sample actual pixels' presentation inputs over time, rather
                # than asserting a class exists or a receipt has a motion field.
                samples = await walker.evaluate("""async el => {
                    const out=[];
                    for(let i=0;i<7;i++){
                      if(!el.isConnected)break;
                      const cs=getComputedStyle(el), rect=el.getBoundingClientRect();
                      out.push({x:rect.x, pos:cs.backgroundPosition,
                                transform:cs.transform, image:cs.backgroundImage});
                      await new Promise(r=>setTimeout(r,100));
                    }
                    return out;
                }""")
                assert len(samples) >= 3, samples
                assert all(x["image"] != "none" for x in samples), samples
                assert len({x["pos"] for x in samples}) > 1, ("no frame progression", samples)
                assert max(x["x"] for x in samples) - min(x["x"] for x in samples) > 2, (
                    "no screen translation", samples)
                await page.locator(".sim-stage").screenshot(
                    path=str(EVIDENCE / f"manual-move-{revision}.png"))
                report["samples"] = samples
                await page.wait_for_timeout(1200)
                unlocked = page.locator(
                    '.sim-stage [data-action="mvp-read-next"]' if after == "G"
                    else '.sim-stage [data-action="mvp-advance"]')
                await unlocked.wait_for(state="visible", timeout=3000)
                assert not await unlocked.is_disabled(), "story did not unlock after arrival"
                if after == "G":
                    await page.locator(".sim-stage").screenshot(
                        path=str(EVIDENCE / "story-gallery-390x844.png"))
            else:
                assert event["motion"] is None, event
                assert not await page.locator(".sim-stage .mvp-walker.is-moving").count()
            # Reload each committed transition: no autoplay or new event.
            await page.reload(wait_until="networkidle")
            await page.locator('.home-play-card[data-nav="mvp"]').click()
            action = "mvp-read-next" if after in {"G", "C"} else "mvp-advance"
            await page.locator(f'.sim-stage [data-action="{action}"]').wait_for()
            assert not await page.locator(".sim-stage .mvp-walker.is-moving").count()
            resumed = await page.request.get(BASE + f"api/v1/mvp/sessions/{session}")
            assert resumed.ok
            resumed_state = (await resumed.json())["result"]["snapshot"]
            assert resumed_state == state, (resumed_state, state)
            reports.append(report)
        return reports
    finally:
        await context.close()


async def run_choice(browser, choice):
    context = await browser.new_context(
        viewport={"width": 390, "height": 844},
        extra_http_headers={"Tailscale-User-Login": IDENTITY},
    )
    page = await context.new_page()
    errors = []
    submitted = []
    page.on("pageerror", lambda error: errors.append(f"page:{error}"))
    page.on("console", lambda message: errors.append(f"console:{message.text}")
            if message.type == "error" and "409 (Conflict)" not in message.text else None)
    page.on("response", lambda response: errors.append(f"http-{response.status}:{response.url}")
            if response.status >= 400 and not (response.status == 409 and response.url.endswith("/submit")) else None)
    page.on("response", lambda response: submitted.append(response)
            if response.url.endswith("/submit") else None)

    await start_story_combat(page)
    await page.locator(".simulator-frame").screenshot(
        path=str(EVIDENCE / "combat-threat-390x844.png"))

    if choice in {"O", "G01"}:
        await page.locator('[data-mvp-choice-page="1"]').click()
    await page.locator(f'[data-mvp-choice="{choice}"]').click()
    await page.locator('[data-action="mvp-confirm"]').click()
    await page.locator(".mvp-action-outcome").wait_for(timeout=20000)

    session_id = await page.evaluate("localStorage.getItem('nexusStudio.mvp.session')")
    assert session_id, "RM09 session ID was not persisted in the browser"
    assert submitted, "No actual RM09 submit request was made"
    result = await submitted[-1].json()
    receipt = result["result"]
    event = receipt["event"]
    snapshot = receipt["snapshot"]
    assert receipt["status"] == "ok", receipt
    assert "commit_ok" in receipt["trace"] and "readback_ok" in receipt["trace"], receipt
    assert event["persisted"] is True and event["storage_receipt_valid"] is True, event
    assert event["campaign_write"] is False, event
    assert snapshot["node"] == "C" and snapshot["stage"] == "POST_COMMIT", snapshot
    assert snapshot["revision"] == 4, snapshot

    visual = {"body_action": False, "g01_canvas": False, "g01_nontransparent_pixels": 0}
    if choice in {"A", "B", "O"} and event["resolved_action"] in {"evade", "defend"}:
        actor = page.locator("[data-body-action]")
        await actor.wait_for(timeout=3000)
        visual["body_action"] = True
        await actor.screenshot(path=str(EVIDENCE / f"combat-{choice.lower()}-action-390x844.png"))
        visual["active_frame"] = await actor.get_attribute("data-active-frame")
    if choice == "G01":
        canvas = page.locator("canvas[aria-label^='G01']").first
        await canvas.wait_for(timeout=3000)
        await page.wait_for_timeout(250)
        visual["g01_canvas"] = True
        visual["g01_nontransparent_pixels"] = await canvas.evaluate(
            "c => { const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; "
            "let n=0; for(let i=3;i<d.length;i+=4) if(d[i]) n++; return n; }"
        )
        assert visual["g01_nontransparent_pixels"] > 0, visual
        await page.locator(".simulator-frame").screenshot(
            path=str(EVIDENCE / "combat-g01-result-390x844.png"))

    # Repeating the exact payload is idempotent; changing it cannot replace the result.
    replay = await page.evaluate("async ({url, body}) => { const r = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)}); return {status:r.status, body:await r.json()}; }",
                                 {"url": BASE + f"api/v1/mvp/sessions/{session_id}/submit",
                                  "body": {"intervention": choice}})
    replay_payload = replay["body"]
    assert "result" in replay_payload, replay
    replay_result = replay_payload["result"]
    assert replay_result["status"] == "replay", replay_result
    assert replay_result["event"]["event_id"] == event["event_id"]
    conflict_choice = "B" if choice != "B" else "A"
    conflict = await page.evaluate("async ({url, body}) => { const r = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)}); return {status:r.status, body:await r.json()}; }",
                                   {"url": BASE + f"api/v1/mvp/sessions/{session_id}/submit",
                                    "body": {"intervention": conflict_choice}})
    conflict_payload = conflict["body"]
    assert "result" in conflict_payload, conflict
    conflict_result = conflict_payload["result"]
    assert conflict_result["status"] == "conflict", conflict_result

    await page.reload(wait_until="networkidle")
    await page.locator('.home-play-card[data-nav="mvp"]').click()
    await page.locator(".mvp-action-outcome").wait_for()
    assert not errors, errors
    report = {
        "choice": choice,
        "resolved_action": event["resolved_action"],
        "damage_applied": event["damage_applied"],
        "reserve_after": snapshot["reserve"],
        "persisted_before_presentation": event["persisted"],
        "storage_receipt_valid": event["storage_receipt_valid"],
        "campaign_write": event["campaign_write"],
        "same_payload_replay": replay_result["status"],
        "changed_payload": conflict_result["status"],
        "visual": visual,
        "console_or_http_errors": errors,
    }
    await context.close()
    return report


async def main():
    if os.environ.get("NEXUS_STUDIO_ISOLATED_TEST") != "1":
        raise SystemExit("Refusing to write RM09 sessions: isolated-test flag is required.")
    if not BASE.startswith("http://127.0.0.1:"):
        raise SystemExit("Refusing to write RM09 sessions outside an isolated loopback server.")
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True, executable_path=BROWSER)
        route = await run_manual_route(browser)
        reports = [await run_choice(browser, choice) for choice in ("A", "B", "O", "G01")]
        await browser.close()
    by_choice = {item["choice"]: item for item in reports}
    assert by_choice["A"]["resolved_action"] == "evade", by_choice["A"]
    assert by_choice["B"]["resolved_action"] == "defend", by_choice["B"]
    assert by_choice["A"]["damage_applied"] != by_choice["B"]["damage_applied"]
    assert by_choice["G01"]["reserve_after"] == 0, by_choice["G01"]
    assert by_choice["G01"]["damage_applied"] < by_choice["B"]["damage_applied"]
    assert all(item["visual"]["body_action"] for item in reports[:3])
    report = {"test": "MVP A20 quick-combat real-browser acceptance",
              "isolated_database": True, "passed": True, "manual_route": route, "cases": reports}
    target = EVIDENCE / "mvp-quick-combat-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
