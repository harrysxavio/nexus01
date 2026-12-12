"""Real-browser C08 playtest for a deployed private Studio instance.

Set NEXUS_STUDIO_BASE_URL, PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH, and
NEXUS_STUDIO_EVIDENCE_DIR. Set NEXUS_STUDIO_TEST_IDENTITY only for an isolated
loopback test server; omit it for Tailscale Serve, which supplies the identity.
This script creates isolated A01 lab sessions in RM09; it does not write campaign state.
"""
import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright

BASE = os.environ["NEXUS_STUDIO_BASE_URL"].rstrip("/") + "/"
IDENTITY = os.environ.get("NEXUS_STUDIO_TEST_IDENTITY")
EVIDENCE = Path(os.environ["NEXUS_STUDIO_EVIDENCE_DIR"])
BROWSER = os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"]


async def advance_pages(page, feedback=None, page_text=None):
    # Stable semantic IDs expose the existing RB03 projection, not new rewards.
    # Collect each visible card throughout the paged passage.
    while True:
        if page_text is not None:
            page_text.append((await page.locator(".a01-story p").inner_text()).strip())
        if feedback is not None:
            cards = page.locator(".a01-device [data-progression-card]")
            for card in await cards.all():
                if await card.is_visible():
                    key = await card.get_attribute("data-progression-card")
                    feedback.setdefault(key, set()).add((await card.inner_text()).strip())
        if not await page.locator("[data-a01-next]").count():
            break
        await page.locator("[data-a01-next]").click()


async def advance_until_text(page, text):
    for _ in range(30):
        if await page.locator(".a01-story").get_by_text(text, exact=False).count():
            return
        if not await page.locator("[data-a01-next]").count():
            break
        await page.locator("[data-a01-next]").click()
    raise AssertionError(f"Authored passage text was not found: {text}")


async def begin_a01(page, entry="observe", feedback=None):
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.nav-item[data-nav="a01"]').click()
    await page.locator("[data-a01-start]").click()
    await page.locator('.a01-screen[data-stage="S01"]').wait_for()
    await advance_pages(page)
    if not await page.locator(f'[data-a01-choice="{entry}"]').count():
        await page.locator('[data-a01-choice-page="1"]').click()
    await page.locator(f'[data-a01-choice="{entry}"]').click()
    await page.locator("[data-a01-confirm]").click()
    await page.locator('.a01-screen[data-stage="S02"]').wait_for()
    await advance_pages(page, feedback)
    await page.locator("[data-a01-mediate]").wait_for()


async def check_branch(browser, name, action, expected_decision, expected_selector,
                       expected_first, expected_last, entry="observe"):
    headers = {"Tailscale-User-Login": IDENTITY} if IDENTITY else None
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers=headers)
    page = await context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(f"page:{error}"))
    page.on("console", lambda message: errors.append(f"console:{message.text}")
            if message.type == "error" else None)
    page.on("response", lambda response: errors.append(f"http-{response.status}:{response.url}")
            if response.status >= 400 else None)
    knowledge = {}
    await begin_a01(page, entry, knowledge)
    expected_knowledge = {
        "ask_private": ("a01_testimony", "Cartas de otros inviernos"),
        "examine_seal": ("a01_lintel", "Sello y dintel coinciden"),
        "observe": (None, None),
    }[entry]
    card_id, card_text = expected_knowledge
    assert set(knowledge) == ({card_id} if card_id else set()), knowledge
    if card_id:
        assert any(card_text in text for text in knowledge[card_id]), knowledge
    stage_path = EVIDENCE / f"a01-c08-{name}-decision.png"
    await page.locator(".a01-device").screenshot(path=str(stage_path))
    if action == "mediate":
        await page.locator("[data-a01-mediate]").click()
    else:
        await page.locator("[data-a01-guard]").click()
    await page.locator(".a01-kicker").get_by_text("DESENLACE", exact=False).wait_for()
    await advance_until_text(page, expected_first)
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
    # Read the whole committed outcome, collecting the exact authorized memory.
    # Replay may show a stored memory, but must never create another acquisition.
    memories = {}
    await advance_pages(page, memories)
    memory_id, memory_text = {
        "letters_consent": ("a01_consent_memory", "Una mesa para dos"),
        "letters_guarded": ("a01_guarded_memory", "El sobre cerrado"),
    }[expected_decision]
    assert set(memories) == {memory_id}, memories
    assert any(memory_text in text for text in memories[memory_id]), memories
    assert snapshot["facts"].count(expected_decision) == 1
    assert snapshot["chronicle"] == []
    assert snapshot["memory"] == {
        "letters_consent": "table_for_two", "letters_guarded": "closed_envelope"
    }[expected_decision]
    # The persisted state survives an actual browser reload and restores authored dialogue.
    await page.reload(wait_until="networkidle")
    await page.locator('.nav-item[data-nav="a01"]').click()
    await page.locator(".a01-kicker").get_by_text("DESENLACE", exact=False).wait_for()
    await advance_until_text(page, expected_first)
    ending_pages = []
    await advance_pages(page, page_text=ending_pages)
    assert expected_last in " ".join(ending_pages), ending_pages
    await page.locator("[data-a01-close]").click()
    await page.locator('.a01-screen[data-stage="DONE"]').wait_for()
    closed = await page.request.get(f"{BASE}api/v1/a01/sessions/{session_id}")
    assert closed.ok
    closed_state = (await closed.json())["result"]["snapshot"]
    assert closed_state["stage"] == "DONE"
    assert closed_state["chronicle"] == [expected_decision]
    assert closed_state["facts"].count(expected_decision) == 1
    assert closed_state["facts"].count("A01_seen") == 1
    assert closed_state["memory"] == snapshot["memory"]
    assert closed_state["campaign_write"] is False
    assert not errors, errors
    done = {"route": name, "decision": expected_decision, "selector": expected_selector,
            "revision": snapshot["revision"], "campaign_write": event["campaign_write"],
            "console_errors": errors,
            "screenshots": [str(stage_path), str(result_path)]}
    await context.close()
    return done


async def check_approval_gallery(browser):
    headers = {"Tailscale-User-Login": IDENTITY} if IDENTITY else None
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers=headers)
    page = await context.new_page()
    await page.goto(BASE, wait_until="networkidle")
    await page.locator('.nav-item[data-nav="portrait-review"]').click()
    await page.get_by_role("heading", name="Personajes y expresiones").wait_for()
    approvals = page.locator(".owner-approval")
    assert await approvals.count() == 2
    states = await page.locator(".owner-approval-state").all_inner_texts()
    assert len(states) == 2 and all("Aprobación del propietario · revisión exacta" in state for state in states), states
    assert await page.locator("[data-owner-approve]").count() == 0
    assert await page.locator("[data-owner-correction]").count() == 2
    screenshot = EVIDENCE / "a01-c08-approved-candidates-gallery.png"
    await page.screenshot(path=str(screenshot), full_page=True)
    await context.close()
    return {"exact_approved_masters": 2, "approval_buttons": 0,
            "correction_buttons": 2, "qa_items_are_not_decision_cards": True,
            "screenshot": str(screenshot)}


async def check_animation_and_skill_approval_galleries(browser):
    headers = {"Tailscale-User-Login": IDENTITY} if IDENTITY else None
    context = await browser.new_context(viewport={"width": 1440, "height": 1000},
                                       extra_http_headers=headers)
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
        # Both ordinary discoveries are tested through real UI/CLI/Store paths.
        testimony = await check_branch(browser, "testimony-consent", "mediate",
                                       "letters_consent", "s03a", "Para Maela",
                                       "Precisamente por eso he vuelto.", entry="ask_private")
        lintel = await check_branch(browser, "lintel-guarded", "guard_closed",
                                    "letters_guarded", "s03b",
                                    "guardó la carta en una caja nueva",
                                    "La dejó donde estaba.", entry="examine_seal")
        await browser.close()
    report = {"case": "A01-C08", "browser": "Chromium headless / Playwright",
              "approval_gallery": gallery, "visual_galleries": visual_galleries,
              "results": [consent, guarded, testimony, lintel], "passed": True}
    target = EVIDENCE / "a01-c08-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.chmod(target, 0o600)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
