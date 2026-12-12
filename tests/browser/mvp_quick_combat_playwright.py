"""Isolated real-browser acceptance for the direct A20 combat laboratory path.

Run only against an isolated loopback Studio instance. This script creates RM09
MVP sessions and deliberately checks replay/conflict behavior; it must not run
against the owner's production database.
"""
import asyncio
import json
import os
from pathlib import Path

from playwright.async_api import async_playwright


BASE = os.environ["NEXUS_STUDIO_BASE_URL"].rstrip("/") + "/"
IDENTITY = os.environ["NEXUS_STUDIO_TEST_IDENTITY"]
BROWSER = os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"]
EVIDENCE = Path(os.environ["NEXUS_STUDIO_EVIDENCE_DIR"])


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

    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.home-play-card[data-nav="mvp"]').click()
    await page.get_by_role("button", name="Ir directo al combate").click()
    await page.locator('[data-mvp-choice="A"]').wait_for(timeout=20000)
    await page.locator(".simulator-frame").screenshot(
        path=str(EVIDENCE / "combat-threat-390x844.png"))

    if choice in {"O", "G01"}:
        await page.locator('[data-mvp-choice-page="1"]').click()
    await page.locator(f'[data-mvp-choice="{choice}"]').click()
    await page.locator('[data-action="mvp-confirm"]').click()
    await page.get_by_role("status").filter(
        has_text="Esquiva").or_(page.get_by_role("status").filter(has_text="Defensa")).wait_for(timeout=20000)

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
    await page.get_by_role("status").filter(
        has_text="Esquiva").or_(page.get_by_role("status").filter(has_text="Defensa")).wait_for()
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
              "isolated_database": True, "passed": True, "cases": reports}
    target = EVIDENCE / "mvp-quick-combat-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
