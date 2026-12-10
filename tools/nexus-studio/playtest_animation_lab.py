#!/usr/bin/env python3
"""Private Playwright smoke test for the Sprite-First Animation Lab."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright


def wait_image(page, expected_width: int | None = None) -> int:
    for _ in range(150):
        state = page.locator("#lab-frame").evaluate("(img) => ({complete:img.complete,width:img.naturalWidth})")
        if state["complete"] and state["width"] and (expected_width is None or state["width"] == expected_width):
            return int(state["width"])
        time.sleep(0.2)
    raise AssertionError(f"Animation Lab frame did not load: {state}; expected width {expected_width}")


def wait_for_text(locator, fragment: str, timeout_seconds: float = 15) -> str:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        value = locator.text_content() or ""
        if fragment in value:
            return value
        time.sleep(0.15)
    raise AssertionError(f"Timed out waiting for {fragment!r} in {locator}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="private Studio URL, for example https://host/studio/")
    parser.add_argument("--output-dir", required=True, type=Path, help="private directory for real screenshots")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True, mode=0o700)

    console_errors: list[str] = []
    failed_requests: list[str] = []
    bad_responses: list[dict[str, str | int]] = []
    checks: list[dict[str, int | str]] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
        page.on("pageerror", lambda error: console_errors.append(str(error)))
        page.on("requestfailed", lambda request: failed_requests.append(request.url))
        page.on("response", lambda response: bad_responses.append({"status": response.status, "url": response.url}) if response.status >= 400 else None)
        response = page.goto(args.url, wait_until="networkidle", timeout=60000)
        assert response and response.status == 200, "private Studio did not return HTTP 200"
        page.locator("#primary-nav [data-nav='lab']").click()
        page.locator("#lab-frame").wait_for()
        wait_image(page)
        if page.locator("#lab-play").inner_text() == "Pausar":
            page.locator("#lab-play").click()
        page.screenshot(path=str(args.output_dir / "animation-lab-desktop.png"), full_page=True)

        asset_ids = page.locator("[data-lab-select]").evaluate_all("(buttons) => buttons.map(button => button.dataset.labSelect)")
        assert len(asset_ids) == 15, f"expected 15 curated source entries, got {len(asset_ids)}"
        for asset_id in asset_ids:
            page.locator(f"[data-lab-select='{asset_id}']").click()
            if page.locator("#lab-play").inner_text() == "Pausar":
                page.locator("#lab-play").click()
            width = wait_image(page)
            count = int(page.locator("#lab-frame-range").get_attribute("max")) + 1
            checks.append({"id": asset_id, "width": width, "frames": count})

        page.locator("[data-lab-select='read-v016']").click()
        page.locator("#lab-scene").click()
        assert page.locator("#lab-title").inner_text() == "Santuario · leer"
        wait_image(page, 410)
        before = page.locator("#lab-frame-range").input_value()
        page.locator("#lab-next").click()
        after = page.locator("#lab-frame-range").input_value()
        assert before != after, "frame-step control did not advance"
        page.locator("#lab-play").click()
        assert page.locator("#lab-play").inner_text() == "Reproducir"
        page.locator("#lab-play").click()
        page.locator("#lab-speed").select_option("2")
        page.locator("#lab-bg").select_option("light")
        assert "bg-light" in page.locator("#lab-stage").get_attribute("class")
        page.screenshot(path=str(args.output_dir / "santuario-scene-desktop.png"), full_page=True)

        page.locator("[data-lab-select='santuario-day-night-v002']").click()
        if page.locator("#lab-play").inner_text() == "Pausar":
            page.locator("#lab-play").click()
        wait_image(page, 410)
        page.set_viewport_size({"width": 390, "height": 844})
        page.locator("main").evaluate("(main) => {main.setAttribute('tabindex','-1');main.focus();window.scrollTo(0,0)}")
        page.wait_for_timeout(350)
        page.screenshot(path=str(args.output_dir / "santuario-day-night-mobile.png"))
        mobile = page.locator("body").evaluate("body => ({body:body.scrollWidth,viewport:innerWidth,stage:document.querySelector('#lab-stage').getBoundingClientRect().width})")
        assert mobile["body"] == mobile["viewport"], f"mobile horizontal overflow: {mobile}"

        page.set_viewport_size({"width": 1440, "height": 1000})
        page.locator("#primary-nav [data-nav='mvp']").click()
        page.locator(".sim-stage").wait_for()
        labels = page.locator(".sim-overlay-label")
        assert labels.evaluate("node => getComputedStyle(node).display") == "none", "technical asset labels must be hidden in normal play view"
        assert page.locator(".sim-location").evaluate("node => getComputedStyle(node).display") == "none", "scene diagnostics must be hidden in normal play view"
        page.screenshot(path=str(args.output_dir / "mvp-player-mode-desktop.png"), full_page=True)
        page.locator("#mvp-diagnostics").check()
        assert labels.evaluate("node => getComputedStyle(node).display") != "none", "diagnostics toggle must reveal technical asset labels"
        assert page.locator(".sim-location").evaluate("node => getComputedStyle(node).display") != "none", "diagnostics toggle must reveal scene labels"
        page.locator("#mvp-diagnostics").uncheck()
        assert page.locator(".sim-stage [data-action='mvp-read-next']").is_visible(), "intro should page through the approved text inside the screen"
        page.locator(".sim-stage [data-action='mvp-read-next']").click()
        assert page.locator(".sim-stage .mvp-story").inner_text().startswith("Pero junto a la grieta"), "second authored page must be visible"
        page.locator(".sim-stage [data-action='mvp-read-next']").click()
        assert page.locator(".sim-stage .mvp-story").inner_text().startswith("Tovan miró la abertura"), "third authored page must be visible"
        start_button = page.locator(".sim-stage [data-action='start-mvp']")
        assert start_button.is_visible(), "start interaction must be inside the 410×502 screen"
        start_button.click()
        wait_for_text(page.locator("#mvp-session-label"), "MVP-01 persistido")
        page.reload(wait_until="networkidle")
        page.locator("#primary-nav [data-nav='mvp']").click()
        wait_for_text(page.locator("#mvp-session-label"), "MVP-01 persistido")
        for revision in (1, 2, 3):
            page.locator(".sim-stage [data-action='mvp-advance']").click()
            if revision == 1:
                page.locator(".sim-stage .mvp-walker.is-moving").wait_for(timeout=5000)
            wait_for_text(page.locator("#mvp-result-title"), f"revisión {revision}")
        page.locator(".sim-stage [data-action='mvp-announce']").click()
        page.locator(".sim-stage [data-mvp-choice='A']").click()
        page.locator(".sim-stage [data-action='mvp-confirm']").click()
        page.locator(".sim-stage [data-action='finish-mvp']").wait_for(timeout=15000)
        assert page.locator(".sim-stage .mvp-action-outcome").inner_text() == "Esquiva"
        page.locator(".sim-stage [data-action='finish-mvp']").click()
        assert page.locator(".sim-stage [data-action='restart-mvp']").is_visible()
        page.locator(".sim-stage [data-action='restart-mvp']").click()
        page.set_viewport_size({"width": 390, "height": 844})
        page.locator(".sim-stage [data-action='mvp-read-next']").wait_for()
        page.locator("[data-stage-scale='fit']").click()
        page.wait_for_timeout(4500)  # let the previous confirmed-result toast expire before evidence capture
        game_mobile = page.locator("body").evaluate("body => ({body:body.scrollWidth,viewport:innerWidth,stage:document.querySelector('.sim-stage').getBoundingClientRect().width})")
        assert game_mobile["body"] == game_mobile["viewport"], f"mobile game screen overflow: {game_mobile}"
        page.screenshot(path=str(args.output_dir / "mvp-player-mode-mobile.png"))
        player_mode = {"default_labels_hidden": True, "diagnostics_toggle": True,
                       "authored_intro_pages_inside_screen": 3, "start_inside_screen": True,
                       "persisted_resume": True, "full_run": "A → esquiva → TECH_CHECKPOINT",
                       "walk_animation_on_confirmed_transition": True,
                       "mobile": game_mobile}
        browser.close()

    assert not bad_responses, f"HTTP errors: {bad_responses}"
    assert not console_errors, f"browser console errors: {console_errors}"
    assert not failed_requests, f"failed browser requests: {failed_requests}"
    print(json.dumps({"portal_status": response.status, "resources": checks, "frame_step": [before, after],
                      "mobile": mobile, "player_mode": player_mode, "console_errors": console_errors,
                      "failed_requests": failed_requests, "bad_responses": bad_responses},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
