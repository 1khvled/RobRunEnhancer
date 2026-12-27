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
static int       g_nrender = 0;
static RR_PLAYER g_render[RR_MAX_PLAYERS];
static RR_CAMERA g_rcam;

/* A focus-return event asks the reader to re-check scene pointers. */
static volatile LONG g_rescan_now = 0;

/* Hotkeys arrive through WM_HOTKEY, Raw Input, the low-level hook, and a
 * polled fallback. The physical key state and a short debounce collapse
 * duplicate deliveries into one action. */
static HHOOK g_kb_hook = NULL;
static DWORD g_hk_last[4] = { 0, 0, 0, 0 };
static volatile LONG g_hk_down[4] = { 0, 0, 0, 0 };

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
    }
}

static int vk_to_id(int vk) {
    if (vk == VK_F1) return 1;
    if (vk == VK_INSERT) return 2;
    if (vk == VK_END) return 3;
    return 0;
}

static void hk_release(int id) {
    if (id >= 1 && id <= 3) InterlockedExchange(&g_hk_down[id], 0);
}

static void hk_deliver(int id) {
    if (id < 1 || id > 3) return;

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

static int raw_input_on(void) {
    RAWINPUTDEVICE device;
    device.usUsagePage = 0x01;
    device.usUsage = 0x06;
    device.dwFlags = RIDEV_INPUTSINK;
    device.hwndTarget = g_hwnd;
    return RegisterRawInputDevices(&device, 1, sizeof(device)) ? 1 : 0;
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

static void aa_tick(unsigned snapshot_seq, DWORD snapshot_at) {
    static unsigned last_snapshot;
    static DWORD last_update;
    static uint64_t locked_addr;
    static int32_t locked_id;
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
        return;
    }

    BR_Config* config = br_get();
    DWORD now = timeGetTime();
    int held = config->aa_on && (config->aa_auto ||
               (GetAsyncKeyState(config->aa_key) & 0x8000));
    if (!held) {
        locked_addr = 0;
        locked_id = 0;
    }

    if (!config->enabled || !held || config->menu_open || !game_focused() ||
        !g_rcam.valid || !g_nrender || now - snapshot_at > 50) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        return;
    }

    /* Let the game apply the previous input before issuing a correction. */
    DWORD elapsed = now - last_update;
    if (snapshot_seq == last_snapshot || elapsed < 8) return;
    last_snapshot = snapshot_seq;
    last_update = now;

    int group = config->aa_bone;
    RECT client;
    int vw = g_sw, vh = g_sh;
    if (g_hwnd && GetClientRect(g_hwnd, &client)) {
        vw = client.right;
        vh = client.bottom;
    }
    float center_x = vw * 0.5f, center_y = vh * 0.5f;

    RR_AIM_PICK pick = rr_aim_pick(g_render, g_nrender, &g_rcam, vw, vh, config,
                                   locked_addr, locked_id,
                                   config->aa_los_on ? aa_clear_path : NULL);
    if (!pick.player && locked_addr) {
        /* The locked target left the snapshot, died or became invalid. */
        locked_addr = 0;
        locked_id = 0;
        aa_publish_lock(0);
        pick = rr_aim_pick(g_render, g_nrender, &g_rcam, vw, vh, config,
                           0, 0, config->aa_los_on ? aa_clear_path : NULL);
    }
    if (!pick.player && config->aa_los_on) {
        /* Never let a missing or over-conservative LOS snapshot (for example
         * one whose geometry is still warming up) leave aim assist blind:
         * fall back to the same pick based purely on screen geometry. */
        pick = rr_aim_pick(g_render, g_nrender, &g_rcam, vw, vh, config,
                           0, 0, NULL);
    }
    if (!pick.player) {
        steer = (RR_AIM_STEER){ 0 };
        trigger_settled = 0;
        rr_aim_predict_reset(&predictor);
        aa_publish_lock(0);
        aa_release_trigger();
        static DWORD last_fail_diag;
        if (now - last_fail_diag >= 500) {
            last_fail_diag = now;
            int los_state = rr_los_check(g_rcam.pos, g_rcam.pos);
            rr_diag("AIM t=%lu nopick n=%d camv=%d age=%lu grp=%d smooth=%d cal=%d losprobe=%d locked=%llx",
                    (unsigned long)now, g_nrender, g_rcam.valid,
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
    }

    /* Match the prediction lead to the response the next step will apply at
     * this error distance. */
    float response_ms = config->aa_hard_lock
        ? 0.0f
        : rr_aim_response_ms(config->aa_smooth, pick.dx, pick.dy, g_rcam.fov, vh);
    RR_V3 predicted;
    float psx, psy;
    if (rr_aim_predict(&predictor, player->addr, player->id, group, pick.point,
                       player->pos, snapshot_at, (unsigned)(now - snapshot_at),
                       response_ms, config->aa_predict && !player->inveh,
                       &predicted) &&
        game_w2s(&g_rcam, &predicted, vw, vh, &psx, &psy)) {
        float pdx = psx - center_x, pdy = psy - center_y;
        if (isfinite(pdx) && isfinite(pdy) &&
            (!config->aa_los_on || aa_clear_path(g_rcam.pos, predicted))) {
            pick.dx = pdx;
            pick.dy = pdy;
        }
    }

    locked_addr = player->addr;
    locked_id = player->id;
    last_group = group;
    aa_publish_lock(locked_addr);

    int mx, my;
    rr_aim_step(&steer, pick.dx, pick.dy, g_rcam.fov, vh, config->aa_smooth,
                config->aa_aim_cal, elapsed,
                (GetAsyncKeyState(VK_LBUTTON) & 0x8000) != 0,
                config->aa_hard_lock, &mx, &my);
    aa_move_mouse(mx, my);
    {
        /* Triggerbot: click or hold only after the crosshair has settled on
         * the locked joint with clear line of sight. A physical left-button
         * hold is never duplicated, and synthetic holds are always released
         * on target loss, focus loss, menu open or exit. */
        int lmb_phys = (GetAsyncKeyState(VK_LBUTTON) & 0x8000) != 0;
        float trig_px = (float)config->aa_trig_px;
        if (trig_px < 1.0f) trig_px = 1.0f;
        if (trig_px > 20.0f) trig_px = 20.0f;
        float bound = trigger_settled ? trig_px + 1.5f : trig_px;
        float err = fmaxf(fabsf(pick.dx), fabsf(pick.dy));
        int on_target = err <= bound &&
            (!config->aa_los_on ||
             rr_los_check(g_rcam.pos, pick.point) != RR_LOS_BLOCKED);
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
            int los_state = rr_los_check(g_rcam.pos, pick.point);
            rr_diag("AIM t=%lu pick id=%d addr=%llx dist=%.0f dx=%.1f dy=%.1f fov=%.1f dt=%lu step=%d,%d grp=%d smooth=%d cal=%d los=%d locked=%d lock=%llx trig=%d settled=%d pred=%d hard=%d",
                    (unsigned long)now, player->id, (unsigned long long)player->addr,
                    player->dist, pick.dx, pick.dy, g_rcam.fov,
                    (unsigned long)elapsed, mx, my, group, config->aa_smooth,
                    config->aa_aim_cal, los_state, locked_addr != 0,
                    (unsigned long long)locked_addr, (int)g_trigger_down,
                    trigger_settled, config->aa_predict, config->aa_hard_lock);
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
    timeBeginPeriod(1);
    int tick = 0;
    int dead_ticks = 0;
    int game_gone = 0;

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
        __try {
            count = game_snapshot(snapshot, RR_MAX_PLAYERS, &camera);
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            count = 0;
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
                rr_diag("READ t=%lu tick=%d pid=%lu img=%llx world=%llx disc=%d count=%d cam=%d fov=%.1f dead=%d gone=%d",
                        (unsigned long)dn, tick, (unsigned long)g_rr_pid,
                        (unsigned long long)rr_image_base(),
                        (unsigned long long)game_world_addr(), game_discovery_active(),
                        count, camera.valid, camera.fov, dead_ticks, game_gone);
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
    timeBeginPeriod(1);
    int f1_down = 0, insert_down = 0, end_down = 0;
    uint64_t last_signature = 0;
    DWORD last_post = 0;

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

        EnterCriticalSection(&g_cs);
        g_nrender = g_nbuf[g_front];
        memcpy(g_render, g_buf[g_front], sizeof(RR_PLAYER) * (size_t)g_nrender);
        g_rcam = g_cam[g_front];
        unsigned snapshot_seq = g_snapshot_seq;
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
                int key_down = (GetAsyncKeyState(dc->aa_key) & 0x8000) != 0;
                rr_diag("RENDER t=%lu nrender=%d camvalid=%d aa_on=%d aa_auto=%d aa_trig=%d aa_key=0x%x held=%d armed=%d async=0x%04x fgpid=%lu gamepid=%lu focused=%d menu=%d snapage=%lu aa_los=%d aa_bone=%d fovpx=%d",
                        (unsigned long)dn, g_nrender, g_rcam.valid, dc->aa_on, dc->aa_auto, dc->aa_trigger, dc->aa_key,
                        key_down, dc->aa_on && (dc->aa_auto || key_down),
                        (unsigned)(GetAsyncKeyState(dc->aa_key) & 0xFFFF),
                        (unsigned long)fgpid, (unsigned long)g_rr_pid, game_focused(),
                        dc->menu_open, (unsigned long)(dn - g_snapshot_at),
                        dc->aa_los_on, dc->aa_bone, dc->aa_fov_px);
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
        if (g_hwnd && now - last_post >= (DWORD)period &&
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
            }
        }
        return DefWindowProc(hwnd, message, wparam, lparam);
    }
    case WM_PAINT: {
        PAINTSTRUCT paint;
        static RR_PLAYER players[RR_MAX_PLAYERS];
        RR_CAMERA camera;
        int count;

        EnterCriticalSection(&g_cs);
        count = g_nrender;
        if (count < 0) count = 0;
        if (count > RR_MAX_PLAYERS) count = RR_MAX_PLAYERS;
        memcpy(players, g_render, sizeof(RR_PLAYER) * (size_t)count);
        camera = g_rcam;
        LeaveCriticalSection(&g_cs);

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
    CloseHandle(single_instance);
    return 0;
}
