"""Isolated Playwright check for the hash-pinned Posada fire presentation layer."""
import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright


BASE = os.environ["NEXUS_STUDIO_BASE_URL"].rstrip("/") + "/"
IDENTITY = os.environ["NEXUS_STUDIO_TEST_IDENTITY"]
BROWSER = os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"]
EVIDENCE = Path(os.environ["NEXUS_STUDIO_EVIDENCE_DIR"])


async def main():
    if os.environ.get("NEXUS_STUDIO_ISOLATED_TEST") != "1" or not BASE.startswith("http://127.0.0.1:"):
        raise SystemExit("Refusing to create an A01 session outside isolated loopback Studio.")
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True, executable_path=BROWSER)
        context = await browser.new_context(
            viewport={"width": 390, "height": 844},
            extra_http_headers={"Tailscale-User-Login": IDENTITY},
        )
        page = await context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(f"page:{error}"))
        page.on("console", lambda message: errors.append(f"console:{message.text}")
                if message.type == "error" else None)
        page.on("response", lambda response: errors.append(f"http-{response.status}:{response.url}")
                if response.status >= 400 else None)
        await page.goto(BASE, wait_until="networkidle")
        await page.locator('.home-play-card[data-nav="a01"]').click()
        await page.locator("[data-a01-start]").click()
        await page.locator('.a01-screen[data-stage="S01"]').wait_for()
        await page.locator(".a01-side > summary").click()
        button = page.get_by_role("button", name="Probar fuego")
        await button.wait_for()
        await button.click()
        canvas = page.locator('.a01-ambient-canvas[data-ambient="fire"]')
        await canvas.wait_for()
        await page.wait_for_timeout(130)
        sample = await canvas.evaluate("c => { const d=c.getContext('2d').getImageData(0,0,410,502).data; let n=0,minX=410,minY=502,maxX=-1,maxY=-1; for(let y=0;y<502;y++) for(let x=0;x<410;x++) if(d[(y*410+x)*4+3]) {n++;minX=Math.min(minX,x);minY=Math.min(minY,y);maxX=Math.max(maxX,x);maxY=Math.max(maxY,y);} return {pixels:n,bounds:[minX,minY,maxX+1,maxY+1]}; }")
        await page.locator(".a01-device").screenshot(path=str(EVIDENCE / "a01-posada-fire-candidate-390x844.png"))
        session_id = await page.evaluate("localStorage.getItem('nexusStudio.a01.session')")
        state_response = await page.request.get(BASE + f"api/v1/a01/sessions/{session_id}")
        snapshot = (await state_response.json())["result"]["snapshot"]
        assert sample["pixels"] > 0, sample
        assert sample["bounds"][0] >= 30 and sample["bounds"][1] >= 173
        assert sample["bounds"][2] <= 78 and sample["bounds"][3] <= 219, sample
        assert snapshot["stage"] == "S01" and snapshot["facts"] == []
        assert snapshot["campaign_write"] is False
        assert not errors, errors
        report = {"test": "A01 fire layer presentation", "passed": True,
                  "ambient_state": "candidate; visual test only",
                  "alpha_pixels": sample["pixels"], "mask_bounds": sample["bounds"],
                  "snapshot_revision": snapshot["revision"],
                  "no_game_state_change": True, "errors": errors}
        (EVIDENCE / "a01-ambient-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False))
        await context.close()
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
