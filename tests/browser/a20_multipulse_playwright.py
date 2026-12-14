"""Play the A20 battle in an isolated Studio process and record real browser evidence."""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from PIL import Image

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = Path("/home/harrys/nexus/out/nexus-studio")
DRIVE = Path("/home/harrys/nexus/drive-mirror")
EVIDENCE = Path(os.environ.get("NEXUS_BATTLE_EVIDENCE_DIR", "/home/harrys/nexus/out/nexus-studio/a20-battle-v001/browser"))
OWNER = "battle-test@example.invalid"


async def main() -> None:
    if not (PRIVATE / "package-ola5/catalog.json").is_file():
        raise SystemExit("Private Studio package is unavailable; refusing to use production data.")
    EVIDENCE.mkdir(parents=True, exist_ok=True, mode=0o700)
    sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
    from app import LimitedThreadingHTTPServer, StudioApplication  # noqa: E402

    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="nexus-a20-browser-") as tmp:
        data = Path(tmp) / "data"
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
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(viewport={"width": 390, "height": 844},
                    device_scale_factor=1, record_video_dir=str(EVIDENCE / "video"),
                    extra_http_headers={"Tailscale-User-Login": OWNER})
                page = await context.new_page()
                page.on("pageerror", lambda error: errors.append(f"pageerror: {error}"))
                page.on("console", lambda msg: errors.append(f"console: {msg.text}") if msg.type == "error" else None)
                page.on("response", lambda response: errors.append(f"http {response.status}: {response.url}") if response.status >= 400 else None)
                await page.goto(base, wait_until="networkidle")
                await page.locator(".battle-home-card[data-action='a20-battle']").click()
                try:
                    await page.locator("#a20-battle-canvas").wait_for(timeout=15000)
                except Exception:
                    print("DEBUG route", page.url, "main:", (await page.locator("#main").inner_text())[:1200], "errors:", errors)
                    raise
                manifest_response = await page.request.get(base + "api/v1/mvp/manifest")
                assert manifest_response.ok, "MVP resource manifest failed"
                manifest = await manifest_response.json()
                for key in ("cameraC", "tovanBattleAttack", "hilanderaBattleLunge", "a20BattleImpact", "g01", "g02Heal"):
                    assert manifest["assets"][key]["available"], f"pinned battle resource unavailable: {key}"

                actions = ["G01", "ATTACK", "ATTACK", "ATTACK", "HEAL"]
                observed = []
                for pulse, action in enumerate(actions, 1):
                    choice = page.locator(f"[data-battle-choice='{action}']")
                    await choice.wait_for(timeout=7000)
                    await choice.click()
                    async with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/act")) as pending:
                        await page.locator(".battle-confirm:not([data-battle-next]):not([data-battle-new]):not([data-battle-resume])").click()
                    response = await pending.value
                    assert response.ok, f"pulse {pulse} rejected: {response.status}"
                    result = (await response.json())["result"]
                    assert result["event"]["persisted"] and result["event"]["storage_receipt_valid"]
                    assert result["event"]["campaign_write"] is False
                    observed.append({"pulse": pulse, "choice": action,
                        "raider_action": result["event"]["raider_action"],
                        "enemy_attack": result["event"]["enemy_attack"],
                        "tovan_condition": result["snapshot"]["tovan_condition"],
                        "hilandera_condition": result["snapshot"]["hilandera_condition"],
                        "reserve": result["snapshot"]["reserve"],
                        "cues": result["event"]["body_cues"] + result["event"]["effect_cues"]})
                    if pulse == 1:
                        await page.wait_for_timeout(230)
                        await page.locator(".battle-screen").screenshot(path=str(EVIDENCE / "a20-g01-first-pulse-390px.png"))
                    if pulse == 3:
                        await page.wait_for_timeout(380)
                        pose = await page.locator("#a20-battle-canvas").get_attribute("data-tovan-pose")
                        assert pose == "strike:1", f"Tovan attack frame not visible: {pose}"
                        pixels = await page.locator("#a20-battle-canvas").evaluate("canvas => [...canvas.getContext('2d').getImageData(178, 148, 1, 1).data]")
                        expected = Image.open(PRIVATE / "mvp-assets/a20-battle-v001/tovan-unarmed-strike-atlas-v001.png").convert("RGBA").getpixel((192+170, 90))
                        # The strike's extended hand is opaque here; idle art is transparent.
                        assert expected[3] > 240 and sum(abs(a-b) for a,b in zip(expected[:3], pixels[:3])) < 35, {"expected": expected, "actual": pixels}
                        observed[-1]["visible_pose"] = pose
                        observed[-1]["attack_hand_pixel"] = {"expected": expected, "actual": pixels}
                        await page.locator(".battle-screen").screenshot(path=str(EVIDENCE / "a20-tovan-attack-390px.png"))
                    if pulse == 2:
                        saved = await page.evaluate("localStorage.getItem('nexusStudio.a20battle.session')")
                        await page.reload(wait_until="networkidle")
                        await page.locator(".battle-home-card").click()
                        await page.locator("#a20-battle-canvas").wait_for(timeout=10000)
                        assert await page.evaluate("localStorage.getItem('nexusStudio.a20battle.session')") == saved
                        resumed = await page.request.get(base + f"api/v1/battle/sessions/{saved}")
                        resumed_state = (await resumed.json())["result"]
                        assert resumed_state["snapshot"]["pulse"] == 3
                        assert resumed_state["presentation"]["body_cues"] == []
                    if pulse == 5:
                        await page.wait_for_timeout(230)
                        await page.locator(".battle-screen").screenshot(path=str(EVIDENCE / "a20-g02-heal-victory-390px.png"))
                    if pulse < len(actions):
                        next_button = page.locator("[data-battle-next]")
                        if await next_button.is_visible():
                            await next_button.click()

                await page.get_by_text("Victoria de prueba", exact=True).wait_for(timeout=8000)
                final_session = await page.evaluate("localStorage.getItem('nexusStudio.a20battle.session')")
                final_response = await page.request.get(base + f"api/v1/battle/sessions/{final_session}")
                final = (await final_response.json())["result"]
                assert final["snapshot"]["outcome"] == "victory_test"
                assert final["snapshot"]["campaign_write"] is False
                await page.locator(".battle-screen").screenshot(path=str(EVIDENCE / "a20-battle-victory-390px.png"))
                old_session = final_session
                await page.reload(wait_until="networkidle")
                await page.locator(".battle-home-card").click()
                await page.locator("[data-battle-new]").wait_for(timeout=10000)
                assert await page.evaluate("localStorage.getItem('nexusStudio.a20battle.session')") == old_session
                await page.locator("[data-battle-new]").click()
                await page.locator("[data-battle-choice=ATTACK]").wait_for(timeout=10000)
                new_session = await page.evaluate("localStorage.getItem('nexusStudio.a20battle.session')")
                assert new_session and new_session != old_session
                pixels = await page.locator("#a20-battle-canvas").evaluate("c => { const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for(let i=0;i<d.length;i+=16) if(d[i]||d[i+1]||d[i+2]) n++; return n; }")
                assert pixels > 1000, "battle canvas did not render visual content"
                await page.wait_for_timeout(300)
                video = page.video
                await context.close()
                video_path = await video.path() if video else None
                if video_path:
                    shutil.copy2(video_path, EVIDENCE / "a20-battle-real-browser.webm")
                await browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    report = {"test": "A20 multipulse browser playthrough", "isolated_database": True,
        "viewport": [390, 844], "pulses": observed, "outcome": final["snapshot"]["outcome"], "resumed_after_reload": True, "restarted_new_session": True,
        "campaign_write": final["snapshot"]["campaign_write"], "canvas_nonzero_sampled_pixels": pixels,
        "console_or_page_errors": errors, "screenshots": [
            "a20-g01-first-pulse-390px.png", "a20-tovan-attack-390px.png", "a20-g02-heal-victory-390px.png", "a20-battle-victory-390px.png"],
        "recording": "a20-battle-real-browser.webm" if (EVIDENCE / "a20-battle-real-browser.webm").is_file() else None}
    (EVIDENCE / "a20-battle-browser-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    assert not errors, errors


if __name__ == "__main__":
    asyncio.run(main())
