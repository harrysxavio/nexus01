/* RB06 experimental hardware sandbox; no game-state changes or networking.
 * BSP initialization follows Waveshare's exact-model v1.1.0 examples.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "esp_log.h"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "lvgl.h"
#include "bsp/esp-bsp.h"
#include "bsp/display.h"

#if defined(CONFIG_BSP_SD_FORMAT_ON_MOUNT_FAIL) && CONFIG_BSP_SD_FORMAT_ON_MOUNT_FAIL
#error "Sandbox must never format the SD card"
#endif

#define W 410
#define H 502
#define PIXEL_BYTES (W * H * 2)
#define SD_ROOT "/sdcard/runeboy/sandbox/"
#define ASSET_COUNT 4
static const char *TAG = "rb06";
static const char *paths[ASSET_COUNT] = {"posada_day.rgb565", "posada_night.rgb565", "tovan.rgb565", "g01.rgb565"};
static const char *names[ASSET_COUNT] = {"POSADA / DIA", "POSADA / NOCHE", "TOVAN / PILOTO", "G01 / VISTA"};
static lv_image_dsc_t images[ASSET_COUNT];
static unsigned loaded, taps;
static bool sd_ok, running;
static int64_t read_us, deadline_us, remaining_us = 25LL * 60 * 1000000;
static int asset_index;
static lv_obj_t *timer_label, *toggle_label;
static void home(void);
static void gallery(void);
static void pomodoro(void);
static void diagnostics(void);

static lv_color_t color(uint32_t rgb) { return lv_color_hex(rgb); }

/* Read once at startup, not inside a touch event. Keep descriptors and buffers
 * alive for the whole boot; missing or invalid-size assets are optional. */
static void load_assets(void)
{
    int64_t start = esp_timer_get_time();
    for (int i = 0; i < ASSET_COUNT; ++i) {
        char path[128];
        snprintf(path, sizeof(path), "%s%s", SD_ROOT, paths[i]);
        FILE *f = fopen(path, "rb");
        if (!f) { ESP_LOGW(TAG, "Missing %s", path); continue; }
        uint8_t *buf = heap_caps_malloc(PIXEL_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
        if (!buf) { fclose(f); ESP_LOGW(TAG, "PSRAM allocation failed"); continue; }
        size_t n = fread(buf, 1, PIXEL_BYTES, f);
        int extra = fgetc(f);
        bool ok = n == PIXEL_BYTES && extra == EOF && !ferror(f);
        fclose(f);
        if (!ok) { heap_caps_free(buf); ESP_LOGW(TAG, "Invalid size: %s", path); continue; }
        images[i].header.magic = LV_IMAGE_HEADER_MAGIC;
        images[i].header.cf = LV_COLOR_FORMAT_RGB565;
        images[i].header.w = W;
        images[i].header.h = H;
        images[i].header.stride = W * 2;
        images[i].data_size = PIXEL_BYTES;
        images[i].data = buf;
        ++loaded;
    }
    read_us = esp_timer_get_time() - start;
    ESP_LOGI(TAG, "Assets loaded: %u; preload %lld us", loaded, (long long)read_us);
}

/* All functions below run within LVGL's task or while holding the BSP lock. */
static lv_obj_t *screen(const char *title)
{
    timer_label = NULL;
    toggle_label = NULL;
    lv_obj_t *s = lv_screen_active();
    lv_obj_clean(s);
    lv_obj_remove_flag(s, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_style_bg_color(s, color(0x101a14), 0);
    lv_obj_set_style_bg_opa(s, LV_OPA_COVER, 0);
    lv_obj_t *label = lv_label_create(s);
    lv_label_set_text(label, title);
    lv_obj_set_style_text_color(label, color(0xd3cc9d), 0);
    lv_obj_set_style_text_font(label, &lv_font_montserrat_28, 0);
    lv_obj_align(label, LV_ALIGN_TOP_MID, 0, 35);
    return s;
}

static lv_obj_t *button(lv_obj_t *parent, const char *text, int x, int y, int w, int h,
                        lv_event_cb_t cb)
{
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_set_size(b, w, h);
    lv_obj_set_pos(b, x, y);
    lv_obj_set_style_bg_color(b, color(0x304536), 0);
    lv_obj_set_style_bg_color(b, color(0x658151), LV_STATE_PRESSED);
    lv_obj_set_style_radius(b, 14, 0);
    lv_obj_t *label = lv_label_create(b);
    lv_label_set_text(label, text);
    lv_obj_set_style_text_font(label, &lv_font_montserrat_20, 0);
    lv_obj_set_style_text_color(label, color(0xf0ead1), 0);
    lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_center(label);
    lv_obj_add_event_cb(b, cb, LV_EVENT_CLICKED, NULL);
    return label;
}

static void to_home(lv_event_t *e) { (void)e; ++taps; home(); }
static void to_maps(lv_event_t *e) { (void)e; ++taps; asset_index = 0; gallery(); }
static void to_raider(lv_event_t *e) { (void)e; ++taps; asset_index = 2; gallery(); }
static void to_timer(lv_event_t *e) { (void)e; ++taps; pomodoro(); }
static void to_diag(lv_event_t *e) { (void)e; ++taps; diagnostics(); }

static void home(void)
{
    lv_obj_t *s = screen("RUNE-BOY");
    button(s, "ESCENAS", 32, 105, 166, 116, to_maps);
    button(s, "RAIDER", 212, 105, 166, 116, to_raider);
    button(s, "POMODORO", 32, 237, 166, 116, to_timer);
    button(s, "ESTADO", 212, 237, 166, 116, to_diag);
    lv_obj_t *l = lv_label_create(s);
    lv_label_set_text_fmt(l, "SANDBOX 0.1 | SD %s", sd_ok ? "OK" : "NO");
    lv_obj_set_style_text_color(l, color(0x9cba96), 0);
    lv_obj_set_style_text_font(l, &lv_font_montserrat_20, 0);
    lv_obj_align(l, LV_ALIGN_TOP_MID, 0, 395);
}

static void next_asset(lv_event_t *e)
{
    (void)e; ++taps;
    asset_index = (asset_index + 1) % ASSET_COUNT;
    gallery();
}

static void gallery(void)
{
    lv_obj_t *s = screen(names[asset_index]);
    if (images[asset_index].data) {
        lv_obj_t *img = lv_image_create(s);
        lv_image_set_src(img, &images[asset_index]);
        lv_obj_set_pos(img, 0, 0);
        lv_obj_move_background(img);
    } else {
        lv_obj_t *l = lv_label_create(s);
        lv_label_set_text_fmt(l, "Recurso no disponible:\n%s", paths[asset_index]);
        lv_obj_set_width(l, 350);
        lv_obj_set_style_text_align(l, LV_TEXT_ALIGN_CENTER, 0);
        lv_obj_set_style_text_color(l, color(0xe6c98f), 0);
        lv_obj_align(l, LV_ALIGN_CENTER, 0, 0);
    }
    /* Opaque labels in the safe area, avoid text over uncertain contrast. */
    lv_obj_t *title = lv_obj_get_child(s, images[asset_index].data ? 1 : 0);
    lv_obj_set_style_bg_color(title, color(0x101a14), 0);
    lv_obj_set_style_bg_opa(title, LV_OPA_COVER, 0);
    lv_obj_set_style_pad_all(title, 6, 0);
    button(s, "INICIO", 32, 365, 166, 96, to_home);
    button(s, "SIGUIENTE", 212, 365, 166, 96, next_asset);
}

static int64_t time_left(void)
{
    if (running) {
        int64_t left = deadline_us - esp_timer_get_time();
        if (left <= 0) { running = false; remaining_us = 0; }
        else return left;
    }
    return remaining_us;
}

static void refresh_timer(lv_timer_t *t)
{
    (void)t;
    unsigned sec = (unsigned)((time_left() + 999999) / 1000000);
    if (timer_label) {
        char str[16];
        snprintf(str, sizeof(str), "%02u:%02u", sec / 60, sec % 60);
        if (strcmp(lv_label_get_text(timer_label), str) != 0) lv_label_set_text(timer_label, str);
    }
    if (toggle_label) {
        const char *caption = running ? "PAUSA" : sec ? "INICIAR" : "FINALIZADO";
        if (strcmp(lv_label_get_text(toggle_label), caption) != 0) lv_label_set_text(toggle_label, caption);
    }
}

static void toggle(lv_event_t *e)
{
    (void)e; ++taps;
    int64_t left = time_left();
    if (running) { remaining_us = left; running = false; }
    else if (left > 0) { deadline_us = esp_timer_get_time() + left; running = true; }
    refresh_timer(NULL);
}

static void reset(lv_event_t *e)
{
    (void)e; ++taps;
    running = false;
    remaining_us = 25LL * 60 * 1000000;
    refresh_timer(NULL);
}

static void pomodoro(void)
{
    lv_obj_t *s = screen("POMODORO");
    timer_label = lv_label_create(s);
    lv_obj_set_style_text_font(timer_label, &lv_font_montserrat_48, 0);
    lv_obj_set_style_text_color(timer_label, color(0xd3cc9d), 0);
    lv_obj_align(timer_label, LV_ALIGN_TOP_MID, 0, 128);
    toggle_label = button(s, "INICIAR", 32, 230, 166, 108, toggle);
    button(s, "REINICIAR", 212, 230, 166, 108, reset);
    button(s, "INICIO", 120, 360, 170, 96, to_home);
    refresh_timer(NULL);
}

static void diagnostics(void)
{
    lv_obj_t *s = screen("ESTADO");
    lv_obj_t *l = lv_label_create(s);
    lv_obj_set_style_text_font(l, &lv_font_montserrat_24, 0);
    lv_obj_set_style_text_color(l, color(0xd3cc9d), 0);
    lv_label_set_text_fmt(l,
        "MicroSD: %s\nRecursos: %u/%u\nCarga total: %u ms\nPSRAM libre: %u KiB\nRAM interna: %u KiB\nPulsaciones: %u",
        sd_ok ? "OK" : "NO", loaded, (unsigned)ASSET_COUNT, (unsigned)(read_us / 1000),
        (unsigned)(heap_caps_get_free_size(MALLOC_CAP_SPIRAM) / 1024),
        (unsigned)(heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT) / 1024),
        taps);
    lv_obj_align(l, LV_ALIGN_TOP_MID, 0, 112);
    button(s, "INICIO", 120, 360, 170, 96, to_home);
}

void app_main(void)
{
    /* Do not assume board GPIO assignments; use the exact vendor BSP. */
    if (!bsp_display_start()) { ESP_LOGE(TAG, "Display init failed"); return; }
    bsp_display_backlight_on();
    sd_ok = bsp_sdcard_mount() == ESP_OK;
    if (sd_ok) load_assets();
    else ESP_LOGW(TAG, "SD unavailable; continuing without assets");
    bsp_display_lock(0);
    home();
    lv_timer_create(refresh_timer, 250, NULL);
    bsp_display_unlock();
}
