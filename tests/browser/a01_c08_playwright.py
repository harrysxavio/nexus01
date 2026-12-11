"""Real-browser C08 playtest for a deployed private Studio instance.

Set NEXUS_STUDIO_BASE_URL, NEXUS_STUDIO_TEST_IDENTITY,
PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH, and NEXUS_STUDIO_EVIDENCE_DIR.
This script creates isolated A01 lab sessions in RM09; it does not write campaign state.
"""
import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright

BASE = os.environ["NEXUS_STUDIO_BASE_URL"].rstrip("/") + "/"
IDENTITY = os.environ["NEXUS_STUDIO_TEST_IDENTITY"]
EVIDENCE = Path(os.environ["NEXUS_STUDIO_EVIDENCE_DIR"])
BROWSER = os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"]


async def advance_pages(page):
    while await page.locator("[data-a01-next]").count():
        await page.locator("[data-a01-next]").click()


async def begin_a01(page):
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.nav-item[data-nav="a01"]').click()
    await page.locator("[data-a01-start]").click()
    await page.get_by_text("Estado guardado · S01").wait_for()
    await advance_pages(page)
    await page.locator('[data-a01-choice="observe"]').click()
    await page.locator("[data-a01-confirm]").click()
    await page.get_by_text("Estado guardado · S02").wait_for()
    await advance_pages(page)
    await page.locator("[data-a01-mediate]").wait_for()


async def check_branch(browser, name, action, expected_decision, expected_selector,
                       expected_first, expected_last):
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers={"Tailscale-User-Login": IDENTITY})
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(f"page:{error}"))
    page.on("console", lambda message: errors.append(f"console:{message.text}")
            if message.type == "error" else None)
    page.on("response", lambda response: errors.append(f"http-{response.status}:{response.url}")
            if response.status >= 400 else None)
    await begin_a01(page)
    stage_path = EVIDENCE / f"a01-c08-{name}-decision.png"
    await page.locator(".a01-device").screenshot(path=str(stage_path))
    if action == "mediate":
        await page.locator("[data-a01-mediate]").click()
    else:
        await page.locator("[data-a01-guard]").click()
    await page.locator(".a01-kicker").get_by_text("DESENLACE", exact=False).wait_for()
    await page.locator(".a01-story").get_by_text(expected_first, exact=False).wait_for()
    result_path = EVIDENCE / f"a01-c08-{name}-ending.png"
    await page.locator(".a01-device").screenshot(path=str(result_path))
    session_id = await page.evaluate("localStorage.getItem('nexusStudio.a01.session')")
    response = await page.request.get(f"{BASE}api/v1/a01/sessions/{session_id}")
    assert response.ok, f"resume HTTP {response.status}"
    payload = await response.json()
    snapshot = payload["result"]["snapshot"]
    event = payload["result"]["event"]
    assert snapshot["decision"] == expected_decision, snapshot
    assert event["output_selector"] == expected_selector, event
    assert event["campaign_write"] is False
    # The persisted state survives an actual browser reload and restores authored dialogue.
    await page.reload(wait_until="networkidle")
    await page.locator('.nav-item[data-nav="a01"]').click()
    await page.locator(".a01-kicker").get_by_text("DESENLACE", exact=False).wait_for()
    await page.locator(".a01-story").get_by_text(expected_first, exact=False).wait_for()
    await advance_pages(page)
    await page.locator(".a01-story").get_by_text(expected_last, exact=False).wait_for()
    await page.locator("[data-a01-close]").click()
    await page.get_by_text("FIN DE PRUEBA").wait_for()
    closed = await page.request.get(f"{BASE}api/v1/a01/sessions/{session_id}")
    assert closed.ok
    closed_state = (await closed.json())["result"]["snapshot"]
    assert closed_state["stage"] == "DONE"
    assert closed_state["chronicle"] == [expected_decision]
    assert closed_state["campaign_write"] is False
    assert not errors, errors
    done = {"route": name, "decision": expected_decision, "selector": expected_selector,
            "revision": snapshot["revision"], "campaign_write": event["campaign_write"],
            "console_errors": errors,
            "screenshots": [str(stage_path), str(result_path)]}
    await context.close()
    return done


async def check_approval_gallery(browser):
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers={"Tailscale-User-Login": IDENTITY})
    page = await context.new_page()
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.nav-item[data-nav="portrait-review"]').click()
    await page.get_by_role("heading", name="Personajes y expresiones").wait_for()
    approvals = page.locator(".owner-approval")
    assert await approvals.count() == 2
    states = await page.locator(".owner-approval-state").all_inner_texts()
    assert len(states) == 2 and all("Aprobación del propietario" in state for state in states), states
    assert await page.locator("[data-owner-approve]").count() == 0
    assert await page.locator("[data-owner-correction]").count() == 2
    screenshot = EVIDENCE / "a01-c08-approved-candidates-gallery.png"
    await page.screenshot(path=str(screenshot), full_page=True)
    await context.close()
    return {"exact_approved_masters": 2, "approval_buttons": 0,
            "correction_buttons": 2, "qa_items_are_not_decision_cards": True,
            "screenshot": str(screenshot)}


async def check_animation_and_skill_approval_galleries(browser):
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers={"Tailscale-User-Login": IDENTITY})
    page = await context.new_page()
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.nav-item[data-nav="lab"]').click()
    await page.get_by_role("heading", name="Animation Lab").wait_for()
    assert await page.locator("[data-owner-approve]").count() == 1
    animation_screenshot = EVIDENCE / "a01-c08-animation-candidate-gallery.png"
    await page.screenshot(path=str(animation_screenshot), full_page=True)
    await page.locator('.nav-item[data-nav="effects"]').click()
    await page.get_by_role("heading", name="Skills, poderes y efectos").wait_for()
    await page.get_by_text("G01 · PROFUNDIDAD SELECTIVA", exact=False).wait_for()
    assert await page.locator("[data-owner-approve]").count() == 1
    skill_screenshot = EVIDENCE / "a01-c08-skill-candidate-gallery.png"
    await page.screenshot(path=str(skill_screenshot), full_page=True)
    await context.close()
    return {"animation_candidate_decision_controls": 1,
            "g01_depth_candidate_decision_controls": 1,
            "screenshots": [str(animation_screenshot), str(skill_screenshot)]}


async def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    os.chmod(EVIDENCE, 0o700)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True, executable_path=BROWSER)
        gallery = await check_approval_gallery(browser)
        visual_galleries = await check_animation_and_skill_approval_galleries(browser)
        consent = await check_branch(browser, "consent", "mediate", "letters_consent", "s03a",
                                     "Para Maela", "Precisamente por eso he vuelto.")
        guarded = await check_branch(browser, "guarded", "guard_closed", "letters_guarded", "s03b",
                                     "guardó la carta en una caja nueva", "La dejó donde estaba.")
        await browser.close()
    report = {"case": "A01-C08", "browser": "Chromium headless / Playwright",
              "approval_gallery": gallery, "visual_galleries": visual_galleries,
              "results": [consent, guarded], "passed": True}
    target = EVIDENCE / "a01-c08-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.chmod(target, 0o600)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
