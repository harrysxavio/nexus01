# RB06 — RUNE-BOY Sandbox v0.1 (experimental)
Owner explicitly authorized a basic physical-test firmware on 2026-12-01.
This is a narrow exception to the preproduction gate, not approval of G0–G2,
production firmware, rules, backend or IA. RB05 remains bestiary/NPCs.
No merge to main until review. No hardware or build validation is claimed here.

## Scope
- Native LVGL menu with large buttons, static Posada day/night and Tovan technical pilot / G01 reference preview from SD.
- Offline 25-minute monotonic Pomodoro: start, pause, reset, keeps running while navigating (not across reboot).
- Diagnostic page: SD mount, valid asset count, total preload time, heap/PSRAM and UI click count.
- Missing SD or assets should not prevent the menu. No SD formatting, no SD writes from firmware.
- Not a real clock, story engine, animation player, ability assignment, persistence or FPS/physical latency measurement.

## Build
Use ESP-IDF v5.5.5 PowerShell. BSP 2.0.0 and LVGL 9.5.0 based on the official
Waveshare exact-board v1.1.0 example. No manual pin assignment. 32 MiB flash
and 8 MiB octal PSRAM measured on owner board. Temporary 8 MiB factory app
partition; not a production layout. First build resolves dependencies.
From repository root:
    cd firmware/sandbox
    idf.py set-target esp32s3
    idf.py build
Only after successful build, review sdkconfig, partition table and backup:
    idf.py -p COM3 flash
Do not erase all flash, burn eFuses or change security settings.
Flash replaces existing app/bootloader/partition table. Owner has a verified
32 MiB backup outside repository; recovery was tested via esptool write-flash.
Never publish that backup.

## Asset preparation
Download individual files from the owner's Drive, using the current approved/pilot
paths (private Drive IDs deliberately excluded from public repo):
- environments/posada/posada-dia-410x502.png
- environments/posada/posada-noche-410x502.png
- characters/ursak/bambu/tovan/sprites/base-v014.png (technical pilot)
- effects/v002/G01/G01_posada_dia.png (visual reference, not gameplay).
Place in a clean temporary input directory. Prepare with ordinary Python plus Pillow:
    python -m pip install Pillow
    python prepare_assets.py --source C:\Users\harry\RUNEBOY\sandbox-assets --sd D:\
Check that D: is RUNEBOY FAT32 first. Output runeboy/sandbox/*.rgb565; 411640 bytes each.
Source images stay unchanged. Tovan is shown at nearest-neighbor 2x on neutral background.
G01 is only a static preview, not a cast or final compatibility validation.
Power down before inserting/removing SD. Reboot to reload assets.

## Manual test (all pending)
1. Compile: save terminal log, exact dependencies.lock and size; verify 32MB header.
2. Boot with SD absent: menu and Pomodoro should still work; no reset loop.
3. Boot with SD inserted: 4/4 resources, check orientation, RGB565 colors and clipping.
4. Tap each menu and navigation button 10 times; note missed taps and subjective lag.
   For actual touch-to-photon latency record slow-motion video; no simulated metric.
5. Start timer, switch pages, pause, reset; verify elapsed seconds against stopwatch.
6. Verify memory and load time, report values; test repeated navigation.
7. Restore original firmware if required; retain no claims of production readiness.
Next: real RTC, motion pilot from valid atlas + duration/pivot manifest, asset loading
outside render path, FPS instrumentation, narrative page reader with approved text,
audio and Wi-Fi diagnostics. No need for new art for this first version.

## References
https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-2.06/tree/v1.1.0/examples/esp-idf
https://components.espressif.com/components/waveshare/esp32_s3_touch_amoled_2_06/versions/2.0.0/readme
Project: docs/UX.md, docs/COMPANION_V012.md, docs/HARDWARE_CONNECTIVITY.md,
design/environments/POSADA_V001.md, design/characters/ursak/bambu/tovan/README.md,
design/effects/RB04_V002.md. Approvals are artistic only.
