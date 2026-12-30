/* rr_esp.c - Overlay entry point, window, input and worker threads.
 *
 * The reader thread samples the game through rr_game.c and publishes
 * double-buffered snapshots. The render thread consumes the newest snapshot,
 * runs aim assist, and asks the window to repaint when the frame changes.
 * The window thread owns presentation and forwards input to the shared
 * settings in rr_config.c. menu_webview.cpp hosts the settings UI.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <mmsystem.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include <stdarg.h>

/* Optional diagnostics: enabled only when the process was started with
 * ROBRUN_DIAG=1. Normal runs do no logging I/O at all. */
static int rr_diag_on(void) {
    static int on = -1;
    if (on < 0) {
        char v[8] = {0};
        DWORD n = GetEnvironmentVariableA("ROBRUN_DIAG", v, (DWORD)sizeof(v));
        on = (n > 0 && v[0] != '0') ? 1 : 0;
    }
    return on;
}
static void rr_diag(const char* fmt, ...) {
    if (!rr_diag_on()) return;
    char path[MAX_PATH], appdata[MAX_PATH];
    DWORD n = GetEnvironmentVariableA("APPDATA", appdata, (DWORD)sizeof(appdata));
    if (n && n < sizeof(appdata))
        _snprintf_s(path, sizeof(path), _TRUNCATE, "%s\\RobRun\\overlay-diag.log", appdata);
    else
        strcpy_s(path, sizeof(path), "overlay-diag.log");
    FILE* df = NULL;
    if (fopen_s(&df, path, "a") != 0 || !df) return;
    va_list ap;
    va_start(ap, fmt);
    vfprintf(df, fmt, ap);
    va_end(ap);
    fputc('\n', df);
    fclose(df);
}

#include "menu_bridge.h"
#include "gpu.h"
#include "rr_mem.h"
#include "rr_unity.h"
#include "rr_game.h"
#include "rr_draw.h"
#include "rr_aim.h"
#include "rr_los.h"
#include "rr_license.h"
#include "robrun_offsets.h"
#include "version.h"
#include "app_resources.h"

#pragma comment(lib, "winmm.lib")

#ifndef MOD_NOREPEAT
#define MOD_NOREPEAT 0x4000
#endif

#define GAME_EXE "ROB RUN.exe"

static HWND  g_hwnd = NULL;
static int   g_sw = 0, g_sh = 0;
static volatile LONG g_quit = 0;

/* Snapshot published by the reader and consumed by the renderer. */
static CRITICAL_SECTION g_cs;
static RR_PLAYER g_buf[2][RR_MAX_PLAYERS];
static RR_CAMERA g_cam[2];
static int       g_nbuf[2];
static int       g_front = 0;
static unsigned  g_snapshot_seq;
static DWORD     g_snapshot_at;
static volatile LONG g_repaint_pending;
static volatile LONG g_present_retry;
static HANDLE    g_snapshot_event;   /* reader -> renderer wakeup */
static volatile LONG g_paint_count; /* WM_PAINT presentations, per diag second */
static volatile LONG g_paint_age;   /* snapshot age (ms) at the last paint */
static int       g_nrender = 0;
static RR_PLAYER g_render[RR_MAX_PLAYERS];
static RR_CAMERA g_rcam;

/* A focus-return event asks the reader to re-check scene pointers. */
static volatile LONG g_rescan_now = 0;

/* Hotkeys arrive through WM_HOTKEY, Raw Input, the low-level hook, and a
 * polled fallback. The physical key state and a short debounce collapse
 * duplicate deliveries into one action. */
static HHOOK g_kb_hook = NULL;
static DWORD g_hk_last[5] = { 0, 0, 0, 0, 0 };
static volatile LONG g_hk_down[5] = { 0, 0, 0, 0, 0 };

static int game_focused(void);

static void hk_action(int id) {
    BR_Config* config = br_get();
    if (id == 1) {
        /* F1 always reaches the menu; while unlicensed the activation gate
         * stays up and cannot be toggled away. */
        if (rr_license_valid()) br_request_toggle();
        else br_set_menu_visible(1);
    } else if (id == 2) {
        if (rr_license_valid()) config->enabled = !config->enabled;
    } else if (id == 3) {
        if (!rr_license_valid()) {
            br_set_menu_visible(1);
            return;
        }
        InterlockedExchange(&g_quit, 1);
        if (g_hwnd) PostMessageA(g_hwnd, WM_CLOSE, 0, 0);
    } else if (id == 4) {
        /* Auto-aim master toggle. Ignored while another application is in
         * front so a rebindable letter key can never fire while typing. */
        if (rr_license_valid() && (game_focused() || config->menu_open)) {
            config->aa_on = !config->aa_on;
            rr_draw_aim_toggle_osd(config->aa_on);
        }
    }
}

static int vk_to_id(int vk) {
    if (vk == VK_F1) return 1;
    if (vk == VK_INSERT) return 2;
    if (vk == VK_END) return 3;
    int toggle = br_get()->aa_toggle_key;
    if (toggle >= 1 && toggle <= 254 && vk == toggle) return 4;
    return 0;
}

static void hk_release(int id) {
    if (id >= 1 && id <= 4) InterlockedExchange(&g_hk_down[id], 0);
}

static void hk_deliver(int id) {
    if (id < 1 || id > 4) return;

    DWORD now = GetTickCount();
    int was_down = (int)InterlockedCompareExchange(&g_hk_down[id], 1, 0);
    DWORD previous = (DWORD)InterlockedExchange((volatile LONG*)&g_hk_last[id], (LONG)now);
    DWORD age = now - previous;

    if (was_down && age < 2000) return;
    if (age < 300) return;
    hk_action(id);
}

/* Low-level hook: catches keys while the game owns the foreground and when
 * RegisterHotKey was refused. */
static LRESULT CALLBACK kb_hook_proc(int code, WPARAM wparam, LPARAM lparam) {
    if (code == HC_ACTION && g_hwnd) {
        const KBDLLHOOKSTRUCT* key = (const KBDLLHOOKSTRUCT*)lparam;
        int id = vk_to_id((int)key->vkCode);
        if (id) {
            if (wparam == WM_KEYDOWN || wparam == WM_SYSKEYDOWN)
                PostMessageA(g_hwnd, WM_APP + 2, (WPARAM)id, 0);
            else if (wparam == WM_KEYUP || wparam == WM_SYSKEYUP)
                PostMessageA(g_hwnd, WM_APP + 3, (WPARAM)id, 0);
        }
    }
    return CallNextHookEx(NULL, code, wparam, lparam);
}

static int game_focused(void) {
    DWORD pid = 0;
    HWND foreground = GetForegroundWindow();
    if (foreground) GetWindowThreadProcessId(foreground, &pid);
    return g_rr_pid && pid == g_rr_pid;
}

typedef struct { DWORD pid; HWND window; long area; } GAME_WINDOW_SEARCH;

static BOOL CALLBACK find_game_window(HWND window, LPARAM param) {
    GAME_WINDOW_SEARCH* search = (GAME_WINDOW_SEARCH*)param;
    DWORD pid = 0;
    RECT client;
    GetWindowThreadProcessId(window, &pid);
    if (pid != search->pid || !IsWindowVisible(window) || IsIconic(window) ||
        GetWindow(window, GW_OWNER) || !GetClientRect(window, &client))
        return TRUE;
    long width = client.right - client.left;
    long height = client.bottom - client.top;
    if (width > 100 && height > 100 && width * height > search->area) {
        search->area = width * height;
        search->window = window;
    }
    return TRUE;
}

static void sync_game_window(void) {
    if (!g_rr_pid || !g_hwnd) return;

    GAME_WINDOW_SEARCH search = { g_rr_pid, NULL, 0 };
    EnumWindows(find_game_window, (LPARAM)&search);
    if (!search.window) return;

    RECT client, overlay;
    POINT origin = { 0, 0 };
    if (!GetClientRect(search.window, &client) ||
        !ClientToScreen(search.window, &origin) ||
        !GetWindowRect(g_hwnd, &overlay))
        return;

    int width = client.right - client.left;
    int height = client.bottom - client.top;
    if (overlay.left != origin.x || overlay.top != origin.y ||
        overlay.right - overlay.left != width ||
        overlay.bottom - overlay.top != height) {
        SetWindowPos(g_hwnd, HWND_TOPMOST, origin.x, origin.y, width, height,
                     SWP_NOACTIVATE | SWP_NOOWNERZORDER);
        InvalidateRect(g_hwnd, NULL, FALSE);
    }
}

/* Mouse buttons mirrored from Raw Input. GetAsyncKeyState can keep reporting
 * a button as up while a foreground game owns the mouse through Raw Input
 * (the hold-to-aim key then never activates), so the window thread tracks
 * the button transitions carried by WM_INPUT and the render thread ORs that
 * state with the async poll. */
static volatile LONG g_mouse_raw[5]; /* LMB, RMB, MMB, XBUTTON1, XBUTTON2 */

static int raw_input_on(void) {
    RAWINPUTDEVICE devices[2];
    memset(devices, 0, sizeof(devices));
    devices[0].usUsagePage = 0x01;
    devices[0].usUsage = 0x06; /* keyboard */
    devices[0].dwFlags = RIDEV_INPUTSINK;
    devices[0].hwndTarget = g_hwnd;
    devices[1].usUsagePage = 0x01;
    devices[1].usUsage = 0x02; /* mouse */
    devices[1].dwFlags = RIDEV_INPUTSINK;
    devices[1].hwndTarget = g_hwnd;
    for (int i = 0; i < 5; ++i) {
        int vk = i == 0 ? VK_LBUTTON : i == 1 ? VK_RBUTTON :
                 i == 2 ? VK_MBUTTON : i == 3 ? VK_XBUTTON1 : VK_XBUTTON2;
        InterlockedExchange(&g_mouse_raw[i],
                            (GetAsyncKeyState(vk) & 0x8000) != 0);
    }
    return RegisterRawInputDevices(devices, 2, sizeof(devices[0])) ? 1 : 0;
}

static int raw_mouse_index(int vk) {
    switch (vk) {
    case VK_LBUTTON: return 0;
    case VK_RBUTTON: return 1;
    case VK_MBUTTON: return 2;
    case VK_XBUTTON1: return 3;
    case VK_XBUTTON2: return 4;
    default: return -1;
    }
}

static int key_held_poll(int vk) {
    int index = raw_mouse_index(vk);
    if (index >= 0 &&
        InterlockedCompareExchange(&g_mouse_raw[index], 0, 0))
        return 1;
    return (GetAsyncKeyState(vk) & 0x8000) != 0;
}

static unsigned raw_mouse_mask(void) {
    unsigned mask = 0;
    for (int i = 0; i < 5; ++i)
        if (InterlockedCompareExchange(&g_mouse_raw[i], 0, 0)) mask |= 1u << i;
    return mask;
}

static void aa_move_mouse(int dx, int dy) {
    if (!dx && !dy) return;
    INPUT input;
    memset(&input, 0, sizeof(input));
    input.type = INPUT_MOUSE;
    input.mi.dx = dx;
    input.mi.dy = dy;
    input.mi.dwFlags = MOUSEEVENTF_MOVE;
    SendInput(1, &input, sizeof(input));
}

/* Triggerbot state: one synthetic left-button edge at a time, always released
 * on target loss, focus loss, menu open or exit so the button cannot stick. */
static volatile LONG g_trigger_down = 0;

/* Currently locked aim target, published for the ESP highlight. */
static volatile LONG64 g_aa_locked_target = 0;

uint64_t rr_aim_locked_target(void) {
    return (uint64_t)InterlockedCompareExchange64(&g_aa_locked_target, 0, 0);
}

static void aa_publish_lock(uint64_t addr) {
    InterlockedExchange64(&g_aa_locked_target, (LONG64)addr);
}

static void aa_mouse_left(int down) {
    INPUT input;
    memset(&input, 0, sizeof(input));
    input.type = INPUT_MOUSE;
    input.mi.dwFlags = down ? MOUSEEVENTF_LEFTDOWN : MOUSEEVENTF_LEFTUP;
    SendInput(1, &input, sizeof(input));
}

static void aa_release_trigger(void) {
    if (InterlockedExchange(&g_trigger_down, 0))
        aa_mouse_left(0);
}

static int aa_clear_path(RR_V3 start, RR_V3 end) {
    /* Only reject targets with a confirmed blocker. While the LOS snapshot is
     * unavailable (UNKNOWN) the aim filter must not disable itself. */
    return rr_los_check(start, end) != RR_LOS_BLOCKED;
}

/* Counters folded into the once-per-second RENDER diagnostic so a live log
 * shows how many steering evaluations and actual mouse sends happened. */
static LONG g_aim_diag_evals = 0;
static LONG g_aim_diag_sends = 0;

static void aa_tick(unsigned snapshot_seq, DWORD snapshot_at) {
    (void)snapshot_seq;
    static DWORD last_eval_at;
    static DWORD last_poll_at;
    static uint64_t eval_frame_stamp;
    static int have_eval;
    static DWORD last_send_at;
    static RR_Q4 last_send_rot;
    static RR_V3 last_send_pos;
    static int have_send;
    static uint64_t locked_addr;
    static int32_t locked_id;
    static DWORD lock_seen_at;
    static int last_group;
    static DWORD trigger_at;
    static DWORD trigger_since;
    static int trigger_settled;
    static RR_AIM_STEER steer;
    static RR_AIM_PREDICT predictor;

    /* Distributed license gate: no aiming, trigger input or lock highlight
     * while the one-device license is missing, invalid or blocked. */
    if (!rr_license_valid()) {
        locked_addr = 0;
        locked_id = 0;
        last_group = -1;
        steer = (RR_AIM_STEER){ 0 };
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_eval = 0;
        have_send = 0;
        return;
    }

    BR_Config* config = br_get();
    DWORD now = timeGetTime();
    int held = config->aa_on && (config->aa_auto ||
               key_held_poll(config->aa_key));
    if (!held) {
        locked_addr = 0;
        locked_id = 0;
    }

    if (!config->enabled || !held || config->menu_open || !game_focused() ||
        !g_rcam.valid || !g_nrender) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_eval = 0;
        have_send = 0;
        return;
    }

    /* The heavy ESP reader can take tens of milliseconds per pass, so target
     * poses are sometimes a few frames old. Do not drop steering for that:
     * briefly stale targets are still actionable, and the camera is re-read
     * directly below on every evaluation. Only a stalled reader (no publish
     * for 250 ms) disables aim. */
    if ((DWORD)(now - snapshot_at) > 250) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_eval = 0;
        have_send = 0;
        return;
    }

    /* RenderThread spins around 1 ms. A new frame is detected within that
     * window; more than one poll per millisecond only burns CPU. */
    if (have_eval && now == last_poll_at) return;
    last_poll_at = now;

    /* Evaluate at most once per presented game frame. game_frame_stamp()
     * advances with the game's TimeModel clock, which is also the gate that
     * stops a second full correction from being sent while the game has not
     * yet applied the previous mouse input. If the clock is unavailable or
     * stalls, fall back to a bounded wall-clock cadence. */
    uint64_t stamp = game_frame_stamp();
    int stamp_advanced = stamp && stamp != eval_frame_stamp;
    DWORD previous_eval = last_eval_at;
    int had_eval = have_eval;
    if (have_eval) {
        DWORD since = now - last_eval_at;
        if (stamp) {
            if (!stamp_advanced && since < 20) return;
        } else if (since < 8) {
            return;
        }
        if (stamp_advanced && since < 8) return;
    }

    RR_CAMERA cam = g_rcam;
    if (!game_refresh_render_camera(&cam)) cam = g_rcam;
    have_eval = 1;
    DWORD elapsed = had_eval ? now - previous_eval : 16;
    last_eval_at = now;
    if (stamp) eval_frame_stamp = stamp;
    ++g_aim_diag_evals;

    int group = config->aa_bone;
    RECT client;
    int vw = g_sw, vh = g_sh;
    if (g_hwnd && GetClientRect(g_hwnd, &client)) {
        vw = client.right;
        vh = client.bottom;
    }
    float center_x = vw * 0.5f, center_y = vh * 0.5f;

    /* A locked target never hands over to a different player just because one
     * snapshot missed them or line of sight flickered behind cover. Hold the
     * lock through a short absence (500 ms, e.g. a torn/culled read) and
     * through a longer LOS block (2000 ms) without snapping onto whoever else
     * happens to sit near the crosshair. lock_seen_at is the last time the
     * locked player was actually picked and steered. */
    DWORD lock_age = (DWORD)(now - lock_seen_at);
    int locked_present = locked_addr &&
        rr_aim_lock_present(g_render, g_nrender, config, locked_addr, locked_id);
    int locked_dead = locked_addr && !locked_present &&
        rr_aim_lock_dead(g_render, g_nrender, locked_addr, locked_id);
    if (locked_addr && !locked_present && (locked_dead || lock_age > 500)) {
        locked_addr = 0;
        locked_id = 0;
        aa_publish_lock(0);
    } else if (locked_addr && locked_present && lock_age > 2000) {
        /* Invisible behind cover for too long: let a visible player take over. */
        locked_addr = 0;
        locked_id = 0;
        aa_publish_lock(0);
    }
    if (locked_addr && !locked_present) {
        steer = (RR_AIM_STEER){ 0 };
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_send = 0;
        static DWORD last_hold_diag;
        if (now - last_hold_diag >= 500) {
            last_hold_diag = now;
            rr_diag("AIM t=%lu lockhold reason=missing lock=%llx age=%lu",
                    (unsigned long)now, (unsigned long long)locked_addr,
                    (unsigned long)lock_age);
        }
        return;
    }

    RR_AIM_PICK pick = rr_aim_pick(g_render, g_nrender, &cam, vw, vh, config,
                                   locked_addr, locked_id,
                                   config->aa_los_on ? aa_clear_path : NULL);
    if (!pick.player && locked_addr) {
        /* The locked player is still alive in the roster but no joint passes
         * the LOS/projection test right now (walking behind cover, LOS data
         * flickering). Hold the lock instead of snapping onto whoever else
         * happens to be inside the FOV circle. */
        steer = (RR_AIM_STEER){ 0 };
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_send = 0;
        static DWORD last_block_diag;
        if (now - last_block_diag >= 500) {
            last_block_diag = now;
            rr_diag("AIM t=%lu lockhold reason=blocked lock=%llx age=%lu",
                    (unsigned long)now, (unsigned long long)locked_addr,
                    (unsigned long)lock_age);
        }
        return;
    }
    if (!pick.player && config->aa_los_on) {
        /* No lock yet and LOS excluded every candidate (or LOS data is still
         * warming up): fall back to pure screen geometry once, then lock the
         * chosen player until it really leaves. */
        pick = rr_aim_pick(g_render, g_nrender, &cam, vw, vh, config,
                           0, 0, NULL);
    }
    if (pick.player && (!locked_addr ||
        pick.player->addr != locked_addr || pick.player->id != locked_id)) {
        locked_addr = pick.player->addr;
        locked_id = pick.player->id;
        lock_seen_at = now;
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        have_send = 0;
    } else if (pick.player) {
        lock_seen_at = now;
    }
    if (!pick.player) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        have_send = 0;
        static DWORD last_fail_diag;
        if (now - last_fail_diag >= 500) {
            last_fail_diag = now;
            int los_state = rr_los_check(cam.pos, cam.pos);
            rr_diag("AIM t=%lu nopick n=%d camv=%d age=%lu grp=%d smooth=%d cal=%d losprobe=%d locked=%llx",
                    (unsigned long)now, g_nrender, cam.valid,
                    (unsigned long)(now - snapshot_at), group, config->aa_smooth,
                    config->aa_aim_cal, los_state, (unsigned long long)locked_addr);
        }
        return;
    }

    const RR_PLAYER* player = pick.player;
    int switched = locked_addr && (player->addr != locked_addr || player->id != locked_id);
    if (!locked_addr || switched || last_group != group) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        have_send = 0;
    }

    /* Match the prediction lead to the response the next step will apply at
     * this error distance. */
    float response_ms = config->aa_hard_lock
        ? 0.0f
        : rr_aim_response_ms(config->aa_smooth, pick.dx, pick.dy, cam.fov, vh);
    RR_V3 predicted;
    float psx, psy;
    if (rr_aim_predict(&predictor, player->addr, player->id, group, pick.point,
                       player->pos, snapshot_at, (unsigned)(now - snapshot_at),
                       response_ms, config->aa_predict && !player->inveh,
                       &predicted) &&
        game_w2s(&cam, &predicted, vw, vh, &psx, &psy)) {
        float pdx = psx - center_x, pdy = psy - center_y;
        if (isfinite(pdx) && isfinite(pdy) &&
            (!config->aa_los_on || aa_clear_path(cam.pos, predicted))) {
            pick.dx = pdx;
            pick.dy = pdy;
        }
    }

    locked_addr = player->addr;
    locked_id = player->id;
    last_group = group;
    aa_publish_lock(locked_addr);

    /* Never stack a second correction on the same game frame before the
     * previous SendInput is visible in the camera. A changed camera proves
     * the game consumed it (or the user moved the view); the 32 ms wall-clock
     * fallback keeps dead-input states from stalling the loop forever. */
    int in_flight = 0;
    if (have_send) {
        float dqx = cam.rot.x - last_send_rot.x, dqy = cam.rot.y - last_send_rot.y;
        float dqz = cam.rot.z - last_send_rot.z, dqw = cam.rot.w - last_send_rot.w;
        float dpx = cam.pos.x - last_send_pos.x, dpy = cam.pos.y - last_send_pos.y;
        float dpz = cam.pos.z - last_send_pos.z;
        int cam_changed = fabsf(dqx) > 1e-5f || fabsf(dqy) > 1e-5f ||
                          fabsf(dqz) > 1e-5f || fabsf(dqw) > 1e-5f ||
                          dpx * dpx + dpy * dpy + dpz * dpz > 1e-8f;
        if (!cam_changed && (DWORD)(now - last_send_at) < 32) in_flight = 1;
    }
    int mx = 0, my = 0;
    if (!in_flight) {
        rr_aim_step(&steer, pick.dx, pick.dy, cam.fov, vh, config->aa_smooth,
                    config->aa_aim_cal, elapsed,
                    key_held_poll(VK_LBUTTON),
                    config->aa_hard_lock, &mx, &my);
        if (mx || my) {
            aa_move_mouse(mx, my);
            ++g_aim_diag_sends;
            last_send_at = now;
            last_send_rot = cam.rot;
            last_send_pos = cam.pos;
            have_send = 1;
        }
    }
    {
        /* Triggerbot: click or hold only after the crosshair has settled on
         * the locked joint with clear line of sight. A physical left-button
         * hold is never duplicated, and synthetic holds are always released
         * on target loss, focus loss, menu open or exit. */
        int lmb_phys = key_held_poll(VK_LBUTTON);
        float trig_px = (float)config->aa_trig_px;
        if (trig_px < 1.0f) trig_px = 1.0f;
        if (trig_px > 20.0f) trig_px = 20.0f;
        float bound = trigger_settled ? trig_px + 1.5f : trig_px;
        float err = fmaxf(fabsf(pick.dx), fabsf(pick.dy));
        int on_target = err <= bound &&
            (!config->aa_los_on ||
             rr_los_check(cam.pos, pick.point) != RR_LOS_BLOCKED);
        int want = config->aa_trigger && on_target && !lmb_phys;
        if (!want) {
            trigger_settled = 0;
            aa_release_trigger();
        } else {
            if (!trigger_settled) {
                trigger_settled = 1;
                trigger_since = now;
            }
            DWORD delay = (DWORD)(config->aa_trig_delay < 0 ? 0 : config->aa_trig_delay);
            DWORD settled_for = now - trigger_since;
            if (config->aa_trig_hold) {
                if (!g_trigger_down && settled_for >= delay) {
                    aa_mouse_left(1);
                    InterlockedExchange(&g_trigger_down, 1);
                    trigger_at = now;
                }
            } else if (!g_trigger_down) {
                if (settled_for >= delay && now - trigger_at >= 45) {
                    aa_mouse_left(1);
                    InterlockedExchange(&g_trigger_down, 1);
                    trigger_at = now;
                }
            } else if (now - trigger_at >= 18) {
                aa_release_trigger();
                trigger_at = now;
            }
        }
    }
    {
        static DWORD last_aim_diag;
        if (now - last_aim_diag >= 200) {
            last_aim_diag = now;
            int los_state = rr_los_check(cam.pos, pick.point);
            rr_diag("AIM t=%lu pick id=%d addr=%llx dist=%.0f dx=%.1f dy=%.1f fov=%.1f dt=%lu step=%d,%d grp=%d smooth=%d cal=%d los=%d locked=%d lock=%llx trig=%d settled=%d pred=%d hard=%d age=%lu stamp=%d flight=%d",
                    (unsigned long)now, player->id, (unsigned long long)player->addr,
                    player->dist, pick.dx, pick.dy, cam.fov,
                    (unsigned long)elapsed, mx, my, group, config->aa_smooth,
                    config->aa_aim_cal, los_state, locked_addr != 0,
                    (unsigned long long)locked_addr, (int)g_trigger_down,
                    trigger_settled, config->aa_predict, config->aa_hard_lock,
                    (unsigned long)(now - snapshot_at), stamp != 0, in_flight);
        }
    }
}

/* Exit the overlay without requesting driver unload. rr_drv_close() closes
 * this client handle only; the mapped image stays resident until reboot. */
static void overlay_exit(int code) {
    aa_release_trigger();
    br_config_save();
    ExitProcess((UINT)code);
}

static DWORD WINAPI ReadThread(LPVOID unused) {
    (void)unused;
    /* Sampling feeds both ESP and aim; keep it ahead of normal-priority
     * background work on a saturated CPU while staying below the game's own
     * time-critical threads. */
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_HIGHEST);
    timeBeginPeriod(1);
    int tick = 0;
    int dead_ticks = 0;
    int game_gone = 0;
    LARGE_INTEGER qpf;
    QueryPerformanceFrequency(&qpf);
    LONGLONG snap_ticks_sum = 0, snap_ticks_max = 0;
    int snap_samples = 0;

    /* Two full player arrays do not fit comfortably on this thread's stack
     * while rig traversal is running. */
    static RR_PLAYER snapshot[RR_MAX_PLAYERS];

    for (;;) {
        if (g_rr_pid == 0) {
            static DWORD last_attach_try;
            DWORD attach_now = GetTickCount();
            if (attach_now - last_attach_try >= 1000) {
                last_attach_try = attach_now;
                if (rr_drv_open()) rr_attach(GAME_EXE);
                if (g_rr_pid) game_init();
            }
        }
        if (InterlockedCompareExchange(&g_quit, 0, 0)) break;

        RR_CAMERA camera;
        memset(&camera, 0, sizeof(camera));
        int count = 0;
        LARGE_INTEGER snap_t0, snap_t1;
        QueryPerformanceCounter(&snap_t0);
        __try {
            count = game_snapshot(snapshot, RR_MAX_PLAYERS, &camera);
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            count = 0;
        }
        QueryPerformanceCounter(&snap_t1);
        if (qpf.QuadPart > 0) {
            LONGLONG dt = snap_t1.QuadPart - snap_t0.QuadPart;
            snap_ticks_sum += dt;
            if (dt > snap_ticks_max) snap_ticks_max = dt;
            snap_samples++;
        }

        /* Re-run discovery when focus returned or the world anchor vanished.
         * A nonzero entry count alone does not prove discovery succeeded. */
        if (InterlockedExchange(&g_rescan_now, 0) && !game_discovery_active()) {
            game_init();
            count = game_snapshot(snapshot, RR_MAX_PLAYERS, &camera);
        }

        /* Check the image signature for attachment liveness. Three failed
         * checks trigger reattachment while tolerating a brief read failure. */
        if ((tick % 20) == 0) {
            uint8_t mz[2];
            uint64_t image = rr_image_base();
            if (image && rr_read(image, mz, sizeof(mz))) {
                dead_ticks = 0;
            } else if (++dead_ticks >= 3) {
                dead_ticks = 0;
                game_reattach_reset();
                if (rr_attach(GAME_EXE)) {
                    game_init();
                    count = game_snapshot(snapshot, RR_MAX_PLAYERS, &camera);
                } else {
                    g_rr_pid = 0;
                }
            }
        }

        /* Two consecutive successful process snapshots that omit the game
         * confirm that it exited. Enumeration errors do not count. */
        if ((tick % 240) == 0 && g_rr_pid) {
            if (rr_process_visible(g_rr_pid) == 0) {
                if (++game_gone >= 2) overlay_exit(0);
            } else {
                game_gone = 0;
            }
        }

        if (!game_discovery_active() && (tick % 40) == 0 &&
            (count == 0 || game_world_addr() == 0)) {
            game_init();
            count = game_snapshot(snapshot, RR_MAX_PLAYERS, &camera);
        }

        {
            static DWORD last_read_diag = 0;
            DWORD dn = GetTickCount();
            if (dn - last_read_diag >= 1000) {
                last_read_diag = dn;
                double snap_avg = 0.0, snap_max = 0.0;
                if (snap_samples > 0 && qpf.QuadPart > 0) {
                    snap_avg = (double)snap_ticks_sum * 1000.0 / (double)qpf.QuadPart / snap_samples;
                    snap_max = (double)snap_ticks_max * 1000.0 / (double)qpf.QuadPart;
                }
                rr_diag("READ t=%lu tick=%d pid=%lu img=%llx world=%llx disc=%d count=%d cam=%d fov=%.1f dead=%d gone=%d snapavg=%.1f snapmax=%.1f samples=%d",
                        (unsigned long)dn, tick, (unsigned long)g_rr_pid,
                        (unsigned long long)rr_image_base(),
                        (unsigned long long)game_world_addr(), game_discovery_active(),
                        count, camera.valid, camera.fov, dead_ticks, game_gone,
                        snap_avg, snap_max, snap_samples);
                snap_ticks_sum = 0; snap_ticks_max = 0; snap_samples = 0;
                for (int di = 0; di < count && di < 12; ++di) {
                    const RR_PLAYER* dp = &snapshot[di];
                    rr_diag("  [%d] kind=%s valid=%d local=%d dead=%d addr=%llx id=%d dist=%.0f rel=%u hidden=%d nbones=%d rig=%d loot=%d veh=%d name=%s pos=%.1f,%.1f,%.1f",
                            di, dp->is_vehicle ? "VEH" : (dp->is_loot ? "LOOT" : "PLAYER"),
                            dp->valid, dp->local, dp->dead, (unsigned long long)dp->addr,
                            dp->id, dp->dist, dp->relationships, dp->hidden_in_object,
                            dp->nbones, dp->full_rig, dp->is_loot, dp->is_vehicle,
                            dp->name, dp->pos.x, dp->pos.y, dp->pos.z);
                }
            }
        }

        EnterCriticalSection(&g_cs);
        int back = g_front ^ 1;
        memcpy(g_buf[back], snapshot, sizeof(RR_PLAYER) * (size_t)count);
        g_nbuf[back] = count;
        g_cam[back] = camera;
        g_front = back;
        ++g_snapshot_seq;
        g_snapshot_at = timeGetTime();
        LeaveCriticalSection(&g_cs);
        if (g_snapshot_event && count > 0) SetEvent(g_snapshot_event);

        tick++;

        /* A high-resolution waitable timer gives ~1 ms periods without the
         * CPU cost of a spin loop. */
        {
            static HANDLE tick_timer;
            if (!tick_timer) {
                tick_timer = CreateWaitableTimerExW(NULL, NULL, 0x00000002,
                                                    TIMER_ALL_ACCESS);
                if (!tick_timer) tick_timer = CreateWaitableTimerW(NULL, FALSE, NULL);
                LARGE_INTEGER due;
                due.QuadPart = -10000;
                SetWaitableTimer(tick_timer, &due, 1, NULL, NULL, FALSE);
            }
            WaitForSingleObject(tick_timer, 3);
        }
    }
    return 0;
}

/* Hash frame inputs to skip presenting an unchanged frame. */
static uint64_t frame_signature(void) {
    uint64_t hash = 1469598103934665603ULL;
#define MIXB(v) do { uint32_t _bits; memcpy(&_bits, &(v), 4); hash ^= _bits; hash *= 1099511628211ULL; } while (0)
#define MIX(v)  do { hash ^= (uint64_t)(v); hash *= 1099511628211ULL; } while (0)

    MIX(g_nrender);
    MIXB(g_rcam.pos.x); MIXB(g_rcam.pos.y); MIXB(g_rcam.pos.z);
    MIXB(g_rcam.fwd.x); MIXB(g_rcam.fwd.y); MIXB(g_rcam.fwd.z);
    MIXB(g_rcam.right.x); MIXB(g_rcam.right.y); MIXB(g_rcam.right.z);
    MIXB(g_rcam.up.x); MIXB(g_rcam.up.y); MIXB(g_rcam.up.z); MIXB(g_rcam.fov);
    MIXB(g_rcam.rot.x); MIXB(g_rcam.rot.y); MIXB(g_rcam.rot.z); MIXB(g_rcam.rot.w);

    BR_Config* config = br_get();
    MIX(config->enabled); MIX(config->show_box); MIX(config->show_name);
    MIX(config->show_distance); MIX(config->show_head); MIX(config->show_self);
    MIX(config->show_skeleton); MIX(config->show_weapon); MIX(config->show_armor);
    MIX(config->show_crouch); MIX(config->show_health);
    MIX(config->show_vehicle_markers); MIX(config->show_vehicle_occupants);
    MIX(config->cham_on); MIX(config->radar_on); MIX(config->radar_range);
    MIX(config->radar_world); MIX(config->show_containers); MIX(config->show_doors);
    MIX(config->show_dropped_loot); MIX(config->show_vehicle_loot);
    MIX(config->line_w); MIX(config->aa_on); MIX(config->aa_fov_px);
    MIX(config->menu_open); MIX(config->max_distance); MIX(config->skel_distance);
    MIX(config->show_clan); MIX(config->show_police); MIX(config->show_loot);
    MIX(config->show_loot_nodes); MIX(config->vehicle_chams);
    MIX(config->loot_tier_none); MIX(config->loot_tier_common);
    MIX(config->loot_tier_uncommon); MIX(config->loot_tier_rare);
    MIX(config->loot_tier_epic); MIX(config->loot_tier_legendary);
    MIX(config->loot_tier_exotic);

    int limit = g_nrender;
    for (int i = 0; i < limit; ++i) {
        const RR_PLAYER* player = &g_render[i];
        MIXB(player->pos.x); MIXB(player->pos.y); MIXB(player->pos.z);
        MIXB(player->head.x); MIXB(player->head.y); MIXB(player->head.z);
        MIXB(player->dist);
        MIX(player->relationships); MIX(player->full_rig);
        if (config->radar_on && player->local) MIXB(player->rot_yaw);
        MIX(player->id); MIX(player->local); MIX(player->hidden_in_object);
        MIX(player->dead); MIX(player->armor); MIX(player->crouch);
        MIX(player->health); MIX(player->is_vehicle); MIX(player->is_loot);
        MIX(player->loot_rarity); MIX(player->occupants);
        MIX(player->occupants_known);
        if (config->vehicle_chams && player->is_vehicle) {
            MIX(player->vehicle_cham_valid);
            if (player->vehicle_cham_valid)
                for (int j = 0; j < 12; ++j) MIXB(player->vehicle_pose[j]);
        }
        if (config->cham_on) {
            MIX(player->cham_valid);
            MIX(player->cham_rig);
            if (player->cham_valid)
                for (int j = 0; j < RR_CHAM_BONES; ++j)
                    for (int k = 0; k < 12; ++k) MIXB(player->cham_skin[j][k]);
        }
        for (size_t j = 0; j < sizeof(player->name); ++j) MIX((unsigned char)player->name[j]);
        for (size_t j = 0; j < sizeof(player->weapon); ++j) MIX((unsigned char)player->weapon[j]);
        for (size_t j = 0; j < sizeof(player->role); ++j) MIX((unsigned char)player->role[j]);
        if ((config->show_skeleton || config->cham_on) &&
            player->nbones > 0 && player->nbones <= RR_MAX_BONES) {
            MIX(player->nbones);
            for (int k = 0; k < player->nbones; ++k) {
                MIXB(player->bone[k][0]);
                MIXB(player->bone[k][1]);
                MIXB(player->bone[k][2]);
            }
        }
    }
#undef MIX
#undef MIXB
    return hash;
}

static int key_pressed(int vk, int* was_down) {
    int down = (GetAsyncKeyState(vk) & 0x8000) != 0;
    int pressed = down && !*was_down;
    *was_down = down;
    return pressed;
}

static DWORD WINAPI RenderThread(LPVOID unused) {
    (void)unused;
    /* Keeps the per-frame aim evaluation prompt without outranking the
     * game's own time-critical threads. */
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_ABOVE_NORMAL);
    timeBeginPeriod(1);
    int f1_down = 0, insert_down = 0, end_down = 0;
    int toggle_down = 0, toggle_vk = 0;
    uint64_t last_signature = 0;
    DWORD last_post = 0;
    unsigned render_seq = 0;

    for (;;) {
        if (InterlockedCompareExchange(&g_quit, 0, 0)) break;

        if (key_pressed(VK_F1, &f1_down)) hk_deliver(1);
        else if (!f1_down) hk_release(1);
        if (key_pressed(VK_INSERT, &insert_down)) hk_deliver(2);
        else if (!insert_down) hk_release(2);
        if (key_pressed(VK_END, &end_down)) {
            hk_deliver(3);
            break;
        } else if (!end_down) {
            hk_release(3);
        }
        {
            int current_toggle = br_get()->aa_toggle_key;
            if (current_toggle != toggle_vk) {
                toggle_vk = current_toggle;
                toggle_down = 0;
            }
            if (toggle_vk >= 1 && toggle_vk <= 254 && toggle_vk != VK_F1 &&
                toggle_vk != VK_INSERT && toggle_vk != VK_END &&
                key_pressed(toggle_vk, &toggle_down)) {
                hk_deliver(4);
            } else if (!toggle_down) {
                hk_release(4);
            }
        }

        /* Copy the published snapshot only when the reader produced a new
         * one. Copying the whole player array every millisecond mostly
         * duplicated unchanged poses and stole CPU from aim/reader work. */
        int new_snapshot = 0;
        EnterCriticalSection(&g_cs);
        unsigned snapshot_seq = g_snapshot_seq;
        if (snapshot_seq != render_seq || g_nrender == 0) {
            g_nrender = g_nbuf[g_front];
            if (g_nrender < 0) g_nrender = 0;
            if (g_nrender > RR_MAX_PLAYERS) g_nrender = RR_MAX_PLAYERS;
            memcpy(g_render, g_buf[g_front], sizeof(RR_PLAYER) * (size_t)g_nrender);
            g_rcam = g_cam[g_front];
            render_seq = snapshot_seq;
            new_snapshot = 1;
        }
        DWORD snapshot_at = g_snapshot_at;
        LeaveCriticalSection(&g_cs);

        {
            static DWORD last_render_diag = 0;
            DWORD dn = GetTickCount();
            if (dn - last_render_diag >= 1000) {
                last_render_diag = dn;
                HWND fgw = GetForegroundWindow();
                DWORD fgpid = 0;
                if (fgw) GetWindowThreadProcessId(fgw, &fgpid);
                BR_Config* dc = br_get();
                int key_down = key_held_poll(dc->aa_key);
                rr_diag("RENDER t=%lu nrender=%d camvalid=%d aa_on=%d aa_auto=%d aa_trig=%d aa_key=0x%x aa_toggle=0x%x aa_enemy=%d held=%d armed=%d async=0x%04x raw=0x%02x fgpid=%lu gamepid=%lu focused=%d menu=%d snapage=%lu aa_los=%d aa_bone=%d fovpx=%d aa_eval=%ld aa_send=%ld paints=%ld paintage=%ld",
                        (unsigned long)dn, g_nrender, g_rcam.valid, dc->aa_on, dc->aa_auto, dc->aa_trigger, dc->aa_key,
                        dc->aa_toggle_key, dc->aa_enemy_only,
                        key_down, dc->aa_on && (dc->aa_auto || key_down),
                        (unsigned)(GetAsyncKeyState(dc->aa_key) & 0xFFFF),
                        (unsigned)raw_mouse_mask(),
                        (unsigned long)fgpid, (unsigned long)g_rr_pid, game_focused(),
                        dc->menu_open, (unsigned long)(dn - g_snapshot_at),
                        dc->aa_los_on, dc->aa_bone, dc->aa_fov_px,
                        g_aim_diag_evals, g_aim_diag_sends,
                        (long)InterlockedExchange(&g_paint_count, 0),
                        (long)InterlockedCompareExchange(&g_paint_age, 0, 0));
                g_aim_diag_evals = 0;
                g_aim_diag_sends = 0;
            }
        }

        __try {
            aa_tick(snapshot_seq, snapshot_at);
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            /* A bad game read must not terminate the overlay. */
        }

        BR_Config* config = br_get();
        DWORD now = timeGetTime();
        int period = config->menu_open ? 16 : 1;
        if (g_nrender == 0) period = 200;
        int sig_due = new_snapshot || config->menu_open || !last_post ||
                      now - last_post > 500 ||
                      InterlockedCompareExchange(&g_present_retry, 0, 0);
        if (g_hwnd && sig_due && now - last_post >= (DWORD)period &&
            !InterlockedCompareExchange(&g_repaint_pending, 0, 0)) {
            uint64_t signature = frame_signature();
            if ((signature != last_signature || now - last_post > 500 ||
                 InterlockedCompareExchange(&g_present_retry, 0, 0)) &&
                gpu_frame_ready()) {
                InterlockedExchange(&g_repaint_pending, 1);
                if (PostMessageA(g_hwnd, WM_APP + 1, 0, 0)) {
                    last_signature = signature;
                    last_post = now;
                } else {
                    InterlockedExchange(&g_repaint_pending, 0);
                }
            }
        }
        /* The reader signals this event right after publishing a non-empty
         * snapshot, so the next copy/repaint starts within microseconds
         * instead of waiting out a 1 ms sleep. */
        if (g_snapshot_event)
            WaitForSingleObject(g_snapshot_event, g_nrender > 0 ? 2 : 48);
        else
            Sleep(g_nrender > 0 ? 1 : 48);
    }
    return 0;
}

static LRESULT CALLBACK OverlayProc(HWND hwnd, UINT message, WPARAM wparam, LPARAM lparam) {
    switch (message) {
    case WM_TIMER:
        if (wparam == 18) sync_game_window();
        return 0;
    case WM_DESTROY:
        PostQuitMessage(0);
        return 0;
    case WM_ERASEBKGND:
        return 1;
    case WM_ACTIVATE:
    case WM_SETFOCUS:
        InterlockedExchange(&g_rescan_now, 1);
        return 0;
    case WM_MOUSEACTIVATE:
        return MA_NOACTIVATE;
    case WM_NCHITTEST:
        return HTTRANSPARENT;
    case WM_APP + 1:
        InvalidateRect(hwnd, NULL, FALSE);
        /* Paint in this dispatch instead of yielding to the message queue;
         * the frame is already selected and waiting for presentation. */
        UpdateWindow(hwnd);
        return 0;
    case WM_HOTKEY:
        hk_deliver((int)wparam);
        return 0;
    case WM_APP + 2:
        hk_deliver((int)wparam);
        return 0;
    case WM_APP + 3:
        hk_release((int)wparam);
        return 0;
    case WM_INPUT: {
        static BYTE buffer[128];
        UINT size = sizeof(buffer);
        if (GetRawInputData((HRAWINPUT)lparam, RID_INPUT, buffer, &size,
                            sizeof(RAWINPUTHEADER)) != (UINT)-1) {
            RAWINPUT* input = (RAWINPUT*)buffer;
            if (input->header.dwType == RIM_TYPEKEYBOARD) {
                const RAWKEYBOARD* key = &input->data.keyboard;
                int id = vk_to_id((int)key->VKey);
                if (id && (key->Flags & RI_KEY_BREAK)) hk_release(id);
                else if (id) hk_deliver(id);
            } else if (input->header.dwType == RIM_TYPEMOUSE) {
                const RAWMOUSE* mouse = &input->data.mouse;
                USHORT flags = mouse->usButtonFlags;
                static const struct { USHORT down, up; int index; } map[] = {
                    { RI_MOUSE_LEFT_BUTTON_DOWN,   RI_MOUSE_LEFT_BUTTON_UP,   0 },
                    { RI_MOUSE_RIGHT_BUTTON_DOWN,  RI_MOUSE_RIGHT_BUTTON_UP,  1 },
                    { RI_MOUSE_MIDDLE_BUTTON_DOWN, RI_MOUSE_MIDDLE_BUTTON_UP, 2 },
                    { RI_MOUSE_BUTTON_4_DOWN,      RI_MOUSE_BUTTON_4_UP,      3 },
                    { RI_MOUSE_BUTTON_5_DOWN,      RI_MOUSE_BUTTON_5_UP,      4 },
                };
                for (size_t i = 0; i < sizeof(map) / sizeof(map[0]); ++i) {
                    if (flags & map[i].down)
                        InterlockedExchange(&g_mouse_raw[map[i].index], 1);
                    if (flags & map[i].up)
                        InterlockedExchange(&g_mouse_raw[map[i].index], 0);
                }
            }
        }
        return DefWindowProc(hwnd, message, wparam, lparam);
    }
    case WM_PAINT: {
        PAINTSTRUCT paint;
        static RR_PLAYER players[RR_MAX_PLAYERS];
        RR_CAMERA camera;
        int count;

        /* Present the newest published snapshot rather than RenderThread's
         * copy from up to a loop earlier. Fall back to that copy if the
         * newest snapshot has no valid camera yet. */
        EnterCriticalSection(&g_cs);
        count = g_nbuf[g_front];
        if (count < 0) count = 0;
        if (count > RR_MAX_PLAYERS) count = RR_MAX_PLAYERS;
        camera = g_cam[g_front];
        if (count > 0 && !camera.valid) {
            /* Transient camera miss: present the last complete frame. */
            camera = g_rcam;
            count = g_nrender;
            if (count < 0) count = 0;
            if (count > RR_MAX_PLAYERS) count = RR_MAX_PLAYERS;
            memcpy(players, g_render, sizeof(RR_PLAYER) * (size_t)count);
        } else {
            if (count == 0 && !camera.valid) camera = g_rcam;
            memcpy(players, g_buf[g_front], sizeof(RR_PLAYER) * (size_t)count);
        }
        DWORD snapshot_at = g_snapshot_at;
        LeaveCriticalSection(&g_cs);
        InterlockedIncrement(&g_paint_count);
        InterlockedExchange(&g_paint_age, (LONG)(GetTickCount() - snapshot_at));

        BeginPaint(hwnd, &paint);
        RECT client;
        GetClientRect(hwnd, &client);
        int width = client.right - client.left;
        int height = client.bottom - client.top;

        if (!rr_license_valid()) {
            EndPaint(hwnd, &paint);
            InterlockedExchange(&g_repaint_pending, 0);
            return 0;
        }
        if (width > 0 && height > 0) {
            if (!gpu_ready() && !gpu_init(hwnd, width, height)) {
                MessageBoxA(NULL, "The graphics backend (D3D11/DComp) is unavailable.",
                            "RobRun", MB_ICONERROR);
                EndPaint(hwnd, &paint);
                InterlockedExchange(&g_repaint_pending, 0);
                return 0;
            }
            gpu_size(width, height);
            game_refresh_render_camera(&camera);

            __try {
                gpu_begin();
                __try {
                    draw_esp(players, count, &camera, width, height);
                } __except (EXCEPTION_EXECUTE_HANDLER) {
                    /* Keep the presentation path alive if a snapshot is bad. */
                }
                InterlockedExchange(&g_present_retry, !gpu_present());
            } __except (EXCEPTION_EXECUTE_HANDLER) {
                InterlockedExchange(&g_present_retry, 1);
            }
        }

        EndPaint(hwnd, &paint);
        InterlockedExchange(&g_repaint_pending, 0);
        return 0;
    }
    default:
        break;
    }
    return DefWindowProc(hwnd, message, wparam, lparam);
}

static void cli_write(const char* text) {
    /* Launchers/scripts often redirect stdout to a file or pipe. In that case
     * the inherited handle is already the right target and no console is
     * attached; writing to it must not depend on AttachConsole succeeding. */
    HANDLE redirected = GetStdHandle(STD_OUTPUT_HANDLE);
    if (redirected && redirected != INVALID_HANDLE_VALUE) {
        DWORD type = GetFileType(redirected);
        if (type == FILE_TYPE_DISK || type == FILE_TYPE_PIPE) {
            DWORD written = 0;
            WriteFile(redirected, text, (DWORD)strlen(text), &written, NULL);
            return;
        }
    }

    BOOL attached = AttachConsole(ATTACH_PARENT_PROCESS);
    if (!attached && GetLastError() != ERROR_ACCESS_DENIED) return;

    HANDLE output = GetStdHandle(STD_OUTPUT_HANDLE);
    int close_output = 0;
    if (!output || output == INVALID_HANDLE_VALUE) {
        output = CreateFileW(L"CONOUT$", GENERIC_WRITE, FILE_SHARE_WRITE,
                             NULL, OPEN_EXISTING, 0, NULL);
        close_output = 1;
    }
    if (output && output != INVALID_HANDLE_VALUE) {
        DWORD written = 0;
        WriteFile(output, text, (DWORD)strlen(text), &written, NULL);
        if (close_output) CloseHandle(output);
    }
    if (attached) FreeConsole();
}

static int print_version(void) {
    cli_write(RR_PRODUCT_NAME " " RR_VERSION_STRING "\r\n");
    return 0;
}

static int print_machine_code(void) {
    char line[96];
    snprintf(line, sizeof(line), "%s\r\n", rr_license_machine_code());
    cli_write(line);
    return 0;
}

static int print_license_status(void) {
    RR_LICENSE_INFO info;
    rr_license_info(&info);
    char line[320];
    snprintf(line, sizeof(line), "RobRun license: %s\r\nMachine ID: %s\r\n",
             rr_license_status_key(info.status), info.machine);
    cli_write(line);
    return info.valid ? 0 : 3;
}

/* Used by the launcher to decide whether RobRun.sys still has to be mapped.
 * Exit code 0 means the device and session key are ready for a session. */
static int check_driver(void) {
    int ready = rr_drv_open() != 0;
    if (ready) rr_drv_close();
    cli_write(ready ? "RobRun driver: ready\r\n" : "RobRun driver: not mapped\r\n");
    return ready ? 0 : 2;
}

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR command_line, int show) {
    (void)previous;
    (void)command_line;
    (void)show;

    if (wcsstr(GetCommandLineW(), L"--version"))
        return print_version();
    if (wcsstr(GetCommandLineW(), L"--driver-check"))
        return check_driver();
    if (wcsstr(GetCommandLineW(), L"--machine-code"))
        return print_machine_code();
    if (wcsstr(GetCommandLineW(), L"--license-status"))
        return print_license_status();

    HANDLE single_instance = CreateMutexW(NULL, TRUE, L"Local\\RobRunOverlay");
    if (!single_instance) return 0;
    if (GetLastError() == ERROR_ALREADY_EXISTS) {
        CloseHandle(single_instance);
        return 0;
    }

    g_sw = GetSystemMetrics(SM_CXSCREEN);
    g_sh = GetSystemMetrics(SM_CYSCREEN);

    InitializeCriticalSection(&g_cs);
    g_snapshot_event = CreateEventW(NULL, FALSE, FALSE, NULL);
    br_get();
    br_config_load();

    if (!rr_attach(GAME_EXE)) {
        MessageBoxA(NULL, "ROB RUN is not running.", "RobRun", MB_ICONERROR);
        return 1;
    }
    if (!rr_drv_open()) {
        MessageBoxA(NULL, "The kernel backend is unavailable. Map RobRun.sys with RobRunMapper.exe first.",
                    "RobRun", MB_ICONERROR);
        return 2;
    }

    rr_license_init();
    /* Unlicensed copies start with the activation gate open and the overlay
     * paused; activating from the menu unlocks everything immediately. */
    br_set_menu_visible(rr_license_valid() ? 0 : 1);
    br_start_menu();

    WNDCLASSA window_class;
    memset(&window_class, 0, sizeof(window_class));
    window_class.lpfnWndProc = OverlayProc;
    window_class.hInstance = instance;
    window_class.lpszClassName = "RobRunOverlay";
    window_class.hCursor = LoadCursor(NULL, IDC_ARROW);
    window_class.hIcon = LoadIconW(instance, MAKEINTRESOURCEW(IDI_APP_ICON));
    RegisterClassA(&window_class);

    g_hwnd = CreateWindowExA(
        WS_EX_NOREDIRECTIONBITMAP | WS_EX_LAYERED | WS_EX_TRANSPARENT |
        WS_EX_NOACTIVATE | WS_EX_TOPMOST | WS_EX_TOOLWINDOW,
        "RobRunOverlay", "RobRun", WS_POPUP | WS_VISIBLE, 0, 0, g_sw, g_sh,
        NULL, NULL, instance, NULL);
    if (!g_hwnd) {
        br_stop_menu();
        rr_drv_close();
        return 4;
    }

    SetLayeredWindowAttributes(g_hwnd, 0, 255, LWA_ALPHA);

    RegisterHotKey(g_hwnd, 1, MOD_CONTROL | MOD_NOREPEAT, VK_F1);
    RegisterHotKey(g_hwnd, 2, MOD_CONTROL | MOD_NOREPEAT, VK_INSERT);
    RegisterHotKey(g_hwnd, 3, MOD_CONTROL | MOD_NOREPEAT, VK_END);
    RegisterHotKey(g_hwnd, 4, MOD_CONTROL | MOD_NOREPEAT, (UINT)br_get()->aa_toggle_key);
    g_kb_hook = SetWindowsHookExW(WH_KEYBOARD_LL, kb_hook_proc,
                                  GetModuleHandleW(NULL), 0);
    sync_game_window();
    SetTimer(g_hwnd, 18, 500, NULL);
    raw_input_on();

    rr_los_start();
    CreateThread(NULL, 0, ReadThread, NULL, 0, NULL);
    CreateThread(NULL, 0, RenderThread, NULL, 0, NULL);

    MSG message;
    while (GetMessage(&message, NULL, 0, 0)) {
        TranslateMessage(&message);
        DispatchMessage(&message);
    }

    InterlockedExchange(&g_quit, 1);
    br_stop_menu();
    br_config_save();
    rr_los_stop();
    rr_drv_close();

    if (g_kb_hook) UnhookWindowsHookEx(g_kb_hook);
    UnregisterHotKey(g_hwnd, 1);
    UnregisterHotKey(g_hwnd, 2);
    UnregisterHotKey(g_hwnd, 3);
    UnregisterHotKey(g_hwnd, 4);
    CloseHandle(single_instance);
    return 0;
}
