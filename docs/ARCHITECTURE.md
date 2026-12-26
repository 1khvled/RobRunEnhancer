# Architecture

This document describes how RobRunEnhancer is put together: the trust boundaries, the kernel transport, the overlay's threads and data flow, and the guarantees each stage provides.

## 1. System overview

```text
Steam / ROB RUN.exe (x64, IL2CPP, EAC_EOS)
        ^
        | kernel-mode memory reads (MDL-based)
+-------+----------------------------------------------------------+
| RobRun.sys  (mapped by RobRunMapper.exe / kdmapper)              |
|   \Device\RobRun  <->  \??\RobRun  (user-mode: \\.\RobRun)       |
|   IOCTL READ / WRITE / BATCH / BASE / REGION / PEB / DETACH      |
+-------+----------------------------------------------------------+
        | DeviceIoControl (rr_abi.h)
+-------v----------------------------------------------------------+
| RobRun.exe  (Win32, x64, transparent topmost overlay)            |
|                                                                  |
|  +-- scan_worker -------- class resolution, world discovery      |
|  +-- battle_scan_worker - BattleEntitiesModel / updaters / LOS   |
|  +-- los_worker -------- static + runtime geometry snapshot      |
|  +-- ReadThread -------- snapshot builder (double buffered)      |
|  +-- RenderThread ------ D3D11/D2D overlay + ESP + radar + FOV   |
|  +-- input path -------- always-on / hold -> aim step -> SendInput|
|  +-- WebView2 menu ----- resources/menu.html <-> rr_config.c     |
+------------------------------------------------------------------+
```

## 2. Driver and mapper

- `src/driver/robrun_drv.c` - kernel driver; source and binary are in this repo.
- `src/mapper/kdmapper/` - vendored kdmapper loader used by `RobRunMapper.exe`; maps the driver without a service install.
- `src/shared/rr_abi.h` - single source of truth for the wire contract.

| IOCTL | Code | Purpose |
| --- | --- | --- |
| `RR_IO_READ` | `RR_IOCTL(0x901)` | Read target process memory (up to `RR_MAX_TRANSFER` = 64 KB per call) |
| `RR_IO_BASE` | `RR_IOCTL(0x902)` | Image base of the target module |
| `RR_IO_DETACH` | `RR_IOCTL(0x903)` | Remove the DOS symbolic link |
| `RR_IO_WRITE` | `RR_IOCTL(0x904)` | Write target memory |
| `RR_IO_PEB` | `RR_IOCTL(0x905)` | Target PEB |
| `RR_IO_REGION` | `RR_IOCTL(0x906)` | One virtual-memory region descriptor |
| `RR_IO_BATCH` | `RR_IOCTL(0x907)` | Up to 64 reads in one IOCTL, reply = data followed by per-item status bytes |

Every request carries the `RingToken` written at `HKLM\SYSTEM\RobRun\RingToken` when the driver mapped. The overlay opens `\\.\RobRun`, discovers `ROB RUN.exe` PID, caches the image base and reads through `rr_mem.c` (`rr_read`, `rr_batch`, `rr_u64`, `rr_bytes`, `rr_query_region`).

## 3. Memory and Unity layers

- `rr_mem.c` - device open, attach, read/batch/region wrappers.
- `rr_unity.c` - IL2CPP object helpers: `u_is` (alias-aware), `u_class`, class-name checks, string reads, dictionary/list traversal and the central alias table `g_class_aliases` (clean class name <-> obfuscated runtime name).
- `rr_game.c` - resolves scene classes and instances; owns world discovery, snapshot building, skeleton rig reconstruction, loot / vehicle / hide-object markers and camera tracking.

### Fast class resolution

The class cache block is located by checking known slot offsets inside the `GameAssembly.dll` class region:

| Slot | Macro | Offset |
| --- | --- | --- |
| `BattleCharacterModel` class | `RR_CLS_OFF_CHAR` | `0x02cba5d0` |
| `BattleCameraModel` class | `RR_CLS_OFF_CAMERA` | `0x0288fc20` |
| `WorldEntitiesModel` class | `RR_CLS_OFF_WORLD` | `0x02c58fb0` |

`fast_class_base()` finds the 256 MB-aligned base whose slot validates as `BattleCharacterModel` (cached across ticks, validated with the alias table); `fast_resolve_scene_classes()` derives the camera and world class slots from it. This avoids repeated heap scans for class objects. The old `entry_roots()` path (`RR_UNITY_GOM_RVA 0x2230768`) is stale on long-lived processes and is only a fallback now.

## 4. World discovery

The roster lives in `WorldEntitiesModel._battleCharacters` (`world + 0x18`): a `Dictionary<int, BattleCharacterModel>`. A valid world passes three checks before it is trusted:

1. `*(uint64_t*)world == g_k_world` (class word match);
2. dictionary at `world + 0x18` passes `dict_looks_valid()` and `u_dict()` with stride `0x18`;
3. at least one entry is a valid object whose class word equals `g_k_char`.

### Persisted hint

- File: `%APPDATA%\RobRun\world.hint` (text: `pid world_hex`).
- Written on discovery (scan, entry roots, `game_init`) and when the world is lost.
- On load it is validated with the checks above against the current PID before use; a stale hint is ignored.

### Three-pass scan (`world_scan_range`)

The scan uses 4 MB chunks and `WCHUNK_MAX = 8192` chunks per pass:

| Pass | Region set | Why |
| --- | --- | --- |
| 0 | `g_inst_regions` (regions that recently produced character instances) | Fast path for known heap arenas |
| 1 | Fresh private committed writable heap (`list_regions`: `state=0x1000`, writable, `type=0x20000`) | Managed GC heap arenas |
| 2 | All committed readable regions (`list_regions_all`) | Exhaustive fallback mirroring the live probe that found the world |

`scan_worker` refreshes the region list at the start of every sweep, because the allocator creates and frees whole heap arenas. Retry cadence: 3 s while the game is foreground, 12 s in background, immediate on layout change, 2.5 s for a hinted world. When no game process is attached (`g_rr_pid == 0`) the worker sleeps instead of scanning.

## 5. Snapshots and camera

- `ReadThread` calls `game_snapshot()` into a private buffer and publishes it under `g_cs` into a double buffer (`g_buf[2]`, `g_cam[2]`, `g_nbuf[2]`), bumping `g_snapshot_seq` and stamping `g_snapshot_at`.
- `RenderThread` copies the front buffer into `g_render` / `g_rcam` and draws only from that copy.
- Camera pose is read from `BattleCameraModel` (`kjt`): orientation quaternion at `+0x20` (converted to a basis by `camera_basis_from_rot`) and world position at `+0x4C`. Stored vectors (`+0x40`, `+0x58`, `+0x64`) are only a fallback; `DistanceToFollowTarget` is at `+0x70`. CinemachineBrain FOV is at `+0x90` and raw camera position at `+0x100`. The camera is independent of the local player.
- `RR_PLAYER` carries reconstructed skeleton joints, bone groups (head / neck / chest / pelvis), cham skin matrices, relationship flags, role / weapon / name, loot and vehicle metadata. `RR_MAX_PLAYERS` = 320.

## 6. Rendering (ESP / wallhack)

- `rr_esp.c` - window creation, message loop, hotkeys, raw input, render/read thread orchestration, D3D presenter calls, overlay FOV circle and debug diagnostics.
- `rr_draw.c` - ESP primitives: snap lines, boxes, health/armour bars, skeletons, names, weapons, distance, hidden-state labels, loot / container / door / vehicle markers, radar.
- `gpu.cpp` - D3D11 + Direct2D/DirectWrite/DirectComposition rendering surface (transparent, layered, click-through, topmost, no-activate).
- `rr_cham_model.c`, `rr_vehicle_cham_model.c`, `rr_cham_*.h` - precomputed skinned mesh / bone models used for chams.

The overlay window is created with `WS_EX_NOREDIRECTIONBITMAP | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE | WS_EX_TOPMOST | WS_EX_TOOLWINDOW`; it does not take focus and does not intercept mouse input.

## 7. Aim assistance

- `rr_aim.c`:
  - `rr_aim_point` / `rr_aim_visible_point` project candidate joints and choose among a joint group;
  - `rr_aim_pick` applies FOV radius, range limit, relationship filters, lock persistence and optional LOS predicate;
  - `rr_aim_step` converts projected pixel error to bounded mouse counts with sensitivity, FOV, resolution scaling, smoothing window and calibration (`cal = 100` means 1 count per reference pixel at 1080p / 60 deg vertical FOV);
  - `rr_aim_motion_point` compensates target motion between samples.
- `rr_esp.c` `aa_tick`:
  - runs when `aa_on` is set and either `aa_auto` is on (default 1: always active, no key hold) or the hold key (`aa_key`) is down, while the game owns the foreground, the camera is valid and the snapshot is fresh (`<= 50 ms`);
  - snapshot gate 8 ms; per-target lock keyed by address + entity id;
  - first pick uses the LOS predicate when `aa_los_on`; if nothing is picked, it retries the same pick with `clear = NULL` so a missing / over-conservative LOS snapshot cannot blind the aim assist;
  - mouse motion is injected with `SendInput` via `aa_move_mouse`.
- Response time: `aim_response_ms(smooth) = 2 + 2 * clamp(smooth, 1, 10)` (4..22 ms; 6 ms at the default `smooth=2`). Dead-zone 0.25 px. Per-step clamp: `max(24, 180 * calib)`.

## 8. Line of sight

- `rr_los_geom.c` - static geometry trace (`rr_los_static_trace`).
- `rr_los_runtime.c` - runtime trace (`rr_los_runtime_trace`).
- `rr_los_capture.c` - captures geometry / collision data from `PhysicsSceneModel` related objects.
- `rr_los.c` - `los_worker` keeps a `g_static` snapshot (valid 5 s) and `g_runtime` snapshot (valid 600 ms) keyed by world id; `rr_los_check(start, end)` returns one of:

| Result | Meaning | Aim filter behaviour |
| --- | --- | --- |
| `RR_LOS_CLEAR` | Both traces report no blocker | Accept |
| `RR_LOS_UNKNOWN` | Snapshot missing or stale (battle not resolved) | Accept |
| `RR_LOS_BLOCKED` | Static or runtime trace found a blocker | Reject (unless fallback geometry-only pick is needed) |

The LOS filter in `aa_clear_path()` is therefore `rr_los_check(start, end) != RR_LOS_BLOCKED`.

## 9. Menu, configuration and diagnostics

- `menu_bridge.h` - `BR_SETTINGS` schema (single declaration of every field, default, min/max), `BR_Config` layout, colour count, bridge API.
- `rr_config.c` - load/save `%APPDATA%\RobRun\RobRun.ini` (executable-local `RobRun.ini` takes precedence), validation, defaults.
- `menu_webview.cpp` + `resources/menu.html` - WebView2 host and Liquid-style UI (acrylic, search, emoji nav, accent/background/opacity).
- `rr_hiding.c` - hidden-in-object state (occupant / hide object tracking).
- `rr_pose_gate.h`, `rr_rig_map.h`, `rr_body_joints.h` - pose sanity and skeleton mapping helpers.
- Diagnostics: `rr_diag` / `gdiag` are no-ops unless `ROBRUN_DIAG=1`; output goes to `%APPDATA%\RobRun\overlay-diag.log`.

## 10. Safety mechanisms in the overlay

| Risk | Guard |
| --- | --- |
| Stale world pointer after object recycling | Class word, dictionary validity and live character check before accepting world / hint |
| Heap layout changes | Region list refreshed every sweep; 3-pass scan including all committed readable regions |
| Game closed | `scan_worker` idles when `g_rr_pid == 0`; attach attempts throttled to 1 Hz |
| Missing LOS data | Tri-state LOS accepts `UNKNOWN`; aim retries with geometry-only pick if LOS-filtered pick is empty |
| Overlay focus stealing | `WS_EX_NOACTIVATE | WS_EX_TRANSPARENT` layered window; hotkeys via hook + raw input + polling |
| Stale process addresses after game relaunch | `game_reattach_reset()` clears anchors; PID validation of hint |

## 11. Roulette mini-game (analysis note)

The roulette UI is a presenter layer over the network replication framework; the client does not roll outcomes.

- Bet/cancel buttons create `met` command objects (`icf` / `ifg`, built in `nvr.nva / nvz / nvl.MoveNext`) and send them through the `pcm` -> `pfg` connection (`pfy.djop` / `djoh` -> `meu`).
- Table/round state arrives as a replicated composite data provider `brq : jja` (`jjf<int>`, `jjh<xlv>`, `jjh<long>`); `zxl.xwye` (BattleEntitiesModel) wraps it in `ybd` + `nbg`.
- `nbf.xkzw` derives the wheel spin deterministically from replicated `ytor` / `ytol` / `ytoz` and calls `nbc.domz` to set the pocket angle and animator state.
- No roulette class calls any random-number API (RNG cross-reference scan). Client-side edits only affect local display.

Full evidence: [roulette-analysis.md](roulette-analysis.md).