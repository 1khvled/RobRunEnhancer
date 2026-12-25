# RobRunEnhancer

**External ESP / wallhack + aim assist stack for ROB RUN** (Steam appid `4262460`, build `27650318`, EAC_EOS).

A kernel-assisted memory reader, a Win32 / D3D11 overlay with a WebView2 menu, and the complete reverse-engineering trail used to bring it back to life on the current game build.

> **Status:** the consolidated overlay fixes are compiled, linked and staged for instant launch. **One live match is still required** to validate the latest world-discovery / aim changes (see [Pending live validation](#pending-live-validation)). Earlier builds already rendered live ESP in a real match.

---

## Table of contents

- [Highlights](#highlights)
- [Status at a glance](#status-at-a-glance)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Build and run](#build-and-run)
- [Configuration](#configuration)
- [Diagnostics](#diagnostics)
- [Reverse-engineering highlights](#reverse-engineering-highlights)
- [Verification and evidence](#verification-and-evidence)
- [Pending live validation](#pending-live-validation)
- [Risks and scope](#risks-and-scope)
- [Documentation](#documentation)
- [Credits](#credits)

---

## Highlights

- **Kernel memory transport** - `RobRun.sys` mapped with a kdmapper-based loader, request/response ABI with batched reads, region queries and process base discovery.
- **Runtime-resolved IL2CPP classes** - obfuscated runtime class names (`pkl`, `yiu`, `orq`, `fzg`, `lgg`, ...) are mapped to clean semantic names in one alias table; fast class resolution uses cached class-object slots instead of rescanning the heap.
- **Full ESP suite** - player boxes, skeletons, head markers, names, weapons, distance, armour, health, crouch and hidden-in-object state; loot, containers, doors, dropped / vehicle loot with rarity filters; vehicle markers, chams and occupants; skinned chams; local radar.
- **Aim assist** - ten selectable joint groups, pixel FOV, hold-key activation, lock persistence, smoothing / calibration, range limit, clan / police filters, and a tri-state line-of-sight filter with automatic geometry-only fallback.
- **Resilient world discovery** - three-pass memory sweep (recent character regions -> private writable heap -> all committed readable regions), persisted validated world hint, adaptive retry cadence and a hard CPU idle guard when the game is not running.
- **WebView2 menu** - Liquid-style acrylic panel, live search, emoji navigation, configurable accent / background / opacity, persisted settings in `%APPDATA%\RobRun\RobRun.ini`.
- **Opt-in diagnostics** - zero I/O in normal operation; set `ROBRUN_DIAG=1` to stream structured READ / RENDER / AIM / scan / battle-log lines to `%APPDATA%\RobRun\overlay-diag.log`.

---

## Status at a glance

| Area | State | Notes |
| --- | --- | --- |
| Driver + mapper | Working on target machine | Mapped via kdmapper; `\\.\RobRun` created, `RingToken` stored, `rr_read` verified live |
| Offsets / aliases (build 27650318) | Working | Re-derived field-by-field against the IL2CPP dump; runtime class aliases centralised in `rr_unity.c` |
| Camera | Working | Pose from `BattleCameraModel` quaternion at `+0x60`, position at `+0x70`; decoupled from local player |
| World discovery | Hardened, compiled offline | 3-pass scan + validated `world.hint` + adaptive retries |
| ESP rendering | Verified live on earlier build | `recon/live_esp1..4.png`, `nrender=111..206`, `count=170+`, `cam=1` in live logs |
| Aim assist | Root causes fixed, compiled, pending live test | LOS tri-state + fallback; response time lowered; per-step limit raised |
| CPU usage without game | Fixed | Scanner idles when no process is attached; attach checks throttled to 1 Hz |
| Latest overlay binary | Built and staged | `vendor/RobRunExternal/build/overlay/RobRun_new.exe` (1,059,328 bytes) |
| Live match validation of latest fixes | **Pending** | Needs one elevated run of `tools/rebuild-restart.ps1` with the game open |

---

## Architecture

```text
+--------------------------- ROB RUN.exe (x64, IL2CPP) ---------------------------+
|  GameAssembly.dll + global-metadata.dat (metadata v39)                         |
|  WorldModel -> WorldEntitiesModel (roster dictionary at +0x18)                 |
|  BattleModel -> BattleEntitiesModel, BattleCameraModel, updaters               |
+---------------------------------+-----------------------------------------------+
                                  | physical memory reads (kernel)
+---------------------------------v-----------------------------------------------+
| RobRun.sys (mapped via RobRunMapper.exe / kdmapper)                             |
|   \Device\RobRun  ->  \??\RobRun  (Win32: \\.\RobRun)                            |
|   IOCTLs: READ, BATCH, BASE, REGION, DETACH, WRITE, PEB                         |
+---------------------------------+-----------------------------------------------+
                                  | DeviceIoControl
+---------------------------------v-----------------------------------------------+
| RobRun.exe overlay (Win32, x64)                                                 |
|                                                                                 |
|  scan_worker --------> world discovery (3-pass sweep / persisted hint)          |
|  battle_scan_worker --> BattleEntitiesModel, BattleUpdater, AimUpdater          |
|  los_worker ---------> static + runtime LOS geometry snapshot (tri-state)       |
|  ReadThread ---------> snapshot: poses, rigs, markers -> double buffer          |
|  RenderThread -------> D3D11/D2D transparent overlay: ESP + radar + FOV circle  |
|  input path ---------> RMB steer -> SendInput (bounded, calibrated)             |
|  WebView2 menu ------> resources/menu.html  <->  rr_config.c (BR_Config)        |
+---------------------------------------------------------------------------------+
```

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Repository layout

```text
RobRunEnhancer/
|-- README.md                     <- this file
|-- docs/                         <- deep-dive documentation
|   |-- ARCHITECTURE.md           threads, data flow, components
|   |-- OFFSETS.md                build identifiers, aliases, native + managed offsets
|   |-- ENGINEERING_LOG.md        chronological RE notes and root-cause write-ups
|   |-- TESTING.md                offline checks + live validation runbook
|   `-- STATUS.md                 current state, pending work, known caveats
|-- vendor/RobRunExternal/        <- audited upstream project (commit f05eb21) + our patches
|   |-- src/driver/               RobRun.sys kernel driver (425 lines)
|   |-- src/mapper/               kdmapper-based user-mode loader
|   |-- src/shared/rr_abi.h       shared driver <-> overlay IOCTL ABI
|   |-- src/overlay/              overlay sources (rr_game.c, rr_esp.c, rr_aim.c, rr_los*.c, ...)
|   |-- resources/                manifest, icons, menu.html, version.h
|   |-- offsets/                  generated JSON offset maps (build 26615022 + 27650318)
|   |-- scripts/                  map-driver.cmd / run.cmd
|   |-- third_party/webview2/     WebView2 SDK headers + libs
|   `-- build.ps1 / build.cmd     MSVC build entry points (All, Overlay, Driver, Mapper)
|-- tools/                        <- reconnaissance scripts, live probes, elevated helpers
|   |-- memsniff.c, memtool.c, rdprobe.c, regionprobe.c, wprobe.c, wscan.c, wscan2.c
|   |-- rebuild-restart.ps1       stop overlay -> use prebuilt exe -> relaunch with diagnostics
|   |-- map-driver-elevated.ps1   elevated mapper launch + verification
|   |-- after-reboot.ps1          post-reboot security / mapping health-check
|   |-- prep-reboot.ps1           HVCI / vulnerable-driver blocklist preparation
|   |-- _chk_*.bat                single-file compile checks (rr_game.c, rr_esp.c, rr_aim.c)
|   |-- *.py                      IL2CPP dump analysis, field/type matching, xref scripts
|   `-- STATE.md                  early working notes
|-- recon/                        <- evidence: screenshots, probe output, live diagnostic logs
|-- dump/exports.json             app/build metadata used for offset generation
```

Large generated artifacts are intentionally ignored: `dump_new/` (283 MB IL2CPP dump), `tools/*.pkl` (140 MB pickles), `recon/*.bin` (95 MB metadata), build outputs and object files. The untrusted third-party reference repo `vendor/robrun-external-reader/` is also ignored.

---

## Build and run

### Requirements

- Windows 10/11 x64, Steam copy of ROB RUN (appid `4262460`, build `27650318`).
- Visual Studio 2022 Build Tools with the Desktop C++ workload.
- WebView2 Runtime.
- Windows Driver Kit (only if rebuilding `RobRun.sys`).
- For mapping on this machine: HVCI off and the Microsoft vulnerable-driver blocklist disabled (see [Risks and scope](#risks-and-scope)).

### 1. Build

```powershell
cd vendor\RobRunExternal
.\build.cmd -Target Overlay     # fast overlay-only rebuild
.\build.cmd -Target All         # overlay + driver + mapper
.\build.cmd -Target All -Deploy # also assemble dist/
```

Outputs land in `vendor/RobRunExternal/build/{overlay,driver,mapper,memtool}`.
Quick single-file syntax checks used during development: `tools/_chk_game.bat`, `tools/_chk_esp.bat`, `tools/_chk_aim.bat`, `tools/_link_test.bat`.

### 2. Map the driver (once per boot, elevated)

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\map-driver-elevated.ps1'
```

Expected result: mapper exit `0`, `\\.\RobRun` device present, `HKLM\SYSTEM\RobRun\RingToken` written. The script writes `tools/map-driver.log`.

### 3. Run

1. Start ROB RUN through Steam.
2. Start `vendor/RobRunExternal/build/overlay/RobRun.exe` elevated (the kernel device is opened by the overlay).
3. Fast rebuild + restart with diagnostics:

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\rebuild-restart.ps1'
```

The helper stops any running overlay, swaps in a fresh `RobRun_new.exe` when it is newer than every source file (otherwise rebuilds), sets `ROBRUN_DIAG=1`, launches the overlay and logs to `tools/rebuild-restart.log`.

> The helper scripts contain the project path `C:\Users\Abdelli\Projects\RobRunEnhancer`; edit the `$root` line if you clone elsewhere.

### Hotkeys

| Key | Action |
| --- | --- |
| `Ctrl+F1` / `F1` | Toggle WebView2 menu |
| `Ctrl+Insert` / `Insert` | Toggle rendering (ESP / radar / overlay) |
| `Ctrl+End` / `End` | Exit overlay |
| Hold `RMB` (configurable) | Aim assist while the game window is focused |

Hotkeys are delivered through `WM_HOTKEY`, Raw Input, a low-level keyboard hook and a polled fallback with debouncing, so they work with the game focused.

---

## Configuration

Settings live in `%APPDATA%\RobRun\RobRun.ini`; a `RobRun.ini` next to the executable takes precedence. Every field is declared once in `src/overlay/menu_bridge.h` (`BR_SETTINGS`).

| Key | Default | Purpose |
| --- | --- | --- |
| `enabled` | 1 | Master render switch |
| `show_box`, `show_skeleton`, `show_name`, `show_head` | 1 | Player ESP elements |
| `show_armor`, `show_distance`, `show_weapon`, `show_crouch`, `show_health` | mixed | Extra player labels |
| `show_self` | 0 | Draw local player |
| `show_clan`, `show_police` | 1 | Relationship filters |
| `cham_on` | 0 | Skinned player chams |
| `max_distance`, `skel_distance` | 30000, 15000 | Draw distances (game units) |
| `radar_on`, `radar_range`, `radar_world` | 1, 150, 0 | Radar + world markers |
| `show_loot`, `show_loot_nodes`, `loot_tier_*` | 0 / 1 | Loot ESP and rarity filters |
| `show_containers`, `show_doors`, `show_dropped_loot`, `show_vehicle_loot` | 0 | World marker groups |
| `vehicle_chams`, `show_vehicle_markers`, `show_vehicle_occupants` | 0 | Vehicle ESP |
| `aa_on` | 0 | Aim assist master switch |
| `aa_key` | `0x12` (RMB) | Hold-to-aim virtual key |
| `aa_fov_px` | 150 | Acquisition radius in pixels at 1080p reference |
| `aa_smooth` | 5 | 1 = fastest, 10 = smoothest |
| `aa_aim_cal` | 100 | Mouse counts per reference pixel (100 = 1 count/px) |
| `aa_bone` | 0 | 0 head, 1 neck, 2 chest, 3 pelvis, 4 closest, 5 arms, 6 legs, 7 face, 8 hands, 9 feet |
| `aa_los_on` | 0 | Prefer targets with a clear line of sight (falls back safely) |
| `aa_dist` | 0 | Max aim distance (0 = unlimited) |
| `aa_target_clan`, `aa_target_police` | 0 | Include clan / police relationships |
| `ui_accent`, `ui_bg`, `ui_opacity` | theme | WebView2 menu theme |

Current live test profile: `aa_on=1`, `aa_smooth=5`, `aa_aim_cal=100`, `aa_fov_px=150`, `aa_key=18`, `aa_bone=0`, `aa_los_on=1`, `aa_closest_first=1`, `aa_target_clan=1`, `aa_target_police=1`.

---

## Diagnostics

Diagnostics are **opt-in**: `rr_diag` / `gdiag` return immediately unless `ROBRUN_DIAG=1` is set in the overlay's environment. When enabled they append to:

```text
%APPDATA%\RobRun\overlay-diag.log
```

`tools/rebuild-restart.ps1` enables it automatically. Useful line families:

| Prefix | Meaning |
| --- | --- |
| `INIT` / `WD` | class slots resolved (`kchar`, `kcam`, `kworld`), cached world/camera, battle/views/aim resolution |
| `HINT loaded` / `HINT saved` | persisted world hint validated against live roster, or saved on discovery |
| `WS done` | world sweep finished (regions scanned, chunks, hits, found) |
| `READ` | reader tick: pid, image base, world, discovery state, count, camera validity, FOV |
| `RENDER` | renderer tick: `nrender`, `camvalid`, aim key state, foreground / game pid, focus, menu |
| `AIM pick` / `AIM nopick` | target candidate chosen or rejected, projected error, mouse step |
| `losprobe` | LOS tri-state samples |

The validated world hint is cached at `%APPDATA%\RobRun\world.hint` (pid + world address) and re-checked against the live dictionary and character class before use.

---

## Reverse-engineering highlights

| Problem | Root cause | Fix |
| --- | --- | --- |
| World discovery stalled after a few moments | `list_regions()` included mapped read-only images; chunk cap truncated coverage; region list captured once and went stale | Accept private committed writable heap, refresh region list every sweep, 4 MB chunks, 3 passes including all committed readable regions |
| Overlay could not find world after restart | No memory of previous valid world | Persist `world.hint` after validating class word + roster dictionary + at least one live character |
| Aim never engaged | LOS always `UNKNOWN` while battle was unresolved, old filter required `CLEAR` -> every candidate dropped | LOS filter rejects only `BLOCKED`; if LOS-filtered pick fails, retry pick with geometry only |
| Aim felt slow / stepped | 8 ms gate with slow response ramp and low per-step cap | `aim_response_ms = 5 + 3 * smooth` (20 ms at smooth 5), per-step limit `max(12, 64 * cal)` |
| World scan CPU hog when game closed | Scanner kept sweeping without an attached process | Idle loop when `g_rr_pid == 0`, attach checks throttled to 1 Hz |
| Stale Unity GOM entry roots | `RR_UNITY_GOM_RVA 0x2230768` no longer resolves in long-lived processes | Fallback resolution through cached class slots, scene search and full-memory roster validation |
| Obfuscated class names | Build 27650318 renamed classes (`pkl`, `yiu`, `yim`, `fzg`, `fzy`, `orq`, `sqh`, `sqq`, `lgg`, `svj`) | Central alias table in `rr_unity.c` + alias-aware `u_is()` |
| Camera followed local player | Old camera read local chain | Pose read directly from `BattleCameraModel`: quaternion at `+0x60`, position at `+0x70` |

Full detail and evidence: [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) and [docs/OFFSETS.md](docs/OFFSETS.md).

---

## Verification and evidence

### Offline (verified)

- Every overlay source compiles clean with MSVC `/W4` - only two pre-existing `C4702` unreachable-code warnings remain in `rr_game.c`.
- Full link succeeds: `vendor/RobRunExternal/build/overlay/RobRun_new.exe` - **1,059,328 bytes**.
- Earlier live sweep probe confirmed the world is findable with the general region scan:
  `regions=4391 hits=1207 good=1 ms=7953`, `GOOD w=1f9f1b0c000 n=14 live=5`.
- Single-file checks: `tools/_chk_game.bat`, `_chk_esp.bat`, `_chk_aim.bat` exit 0.

### Live (earlier build, evidence in `recon/`)

- Wallhack / ESP rendered in a real match: `recon/live_esp1.png` ... `recon/live_esp4.png`, `recon/game_with_overlay.png`.
- Diagnostic log lines: `RENDER ... nrender=111 camvalid=0 ... focused=1`; `INIT ... gworld=24ce9603000 gcam=24cea2ae990 n=8`; `READ ... world=24ce9603000 disc=1 count=8 cam=1 fov=60.0`.
- Remote players resolved full rigs (`nbones=94 rig=1`); local player short rig (`nbones=7 rig=0`).
- Driver transport verified: `rr_read` / batch reads answer through `\\.\RobRun`.

---

## Pending live validation

The latest fixes were made while ROB RUN was closed; honest completion requires one live match:

1. Run elevated `tools/rebuild-restart.ps1` (stops old overlay, installs `RobRun_new.exe`, launches with `ROBRUN_DIAG=1`).
2. Open `%APPDATA%\RobRun\overlay-diag.log` and confirm:
   - `HINT loaded` or `WS done ... found!=0`
   - `READ ... count>0 cam=1`
   - `RENDER ... nrender>0 camvalid=1`
   - `WD ... battle/views/aim` becomes non-zero once the battle scene resolves.
3. In a match, hold RMB with the game focused:
   - `AIM pick ... dx dy step mx,my` lines show non-zero mouse steps;
   - crosshair tracks the target; tune `aa_aim_cal` / `aa_smooth` if needed.
4. Check `losprobe` values once battle resolves:
   - `CLEAR` / `UNKNOWN` -> LOS filter works as intended;
   - always `BLOCKED` despite visible target -> set `aa_los_on=0` (fallback already protects picking, but geometry can be debugged from `rr_los.c`).

Checklist and commands: [docs/TESTING.md](docs/TESTING.md). Current state: [docs/STATUS.md](docs/STATUS.md).

---

## Risks and scope

- **System security:** mapping this driver on the target machine required disabling HVCI and the Microsoft vulnerable-driver blocklist, plus Defender path/process exclusions. That is a deliberate, recorded trade-off; re-enable protections when not testing.
- **Game account:** ROB RUN uses EAC_EOS. Any cheat / kernel driver carries ban and hardware-ban risk; use only on an account and machine you are willing to lose.
- **No warranty:** this is a research / debugging project. Kernel drivers can bugcheck the machine; mapper and driver were validated on the target machine only.
- **Untrusted third-party code:** all other public RobRun repositories / binaries are treated as untrusted and were never executed. `vendor/robrun-external-reader/` remains on disk but is git-ignored and excluded from the project.
- **Build-specific:** managed offsets target ROB RUN build `27650318`. Game updates will require re-deriving offsets and runtime aliases; see [docs/OFFSETS.md](docs/OFFSETS.md).

---

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - component / thread map and data flow.
- [docs/OFFSETS.md](docs/OFFSETS.md) - build fingerprints, class aliases, managed and native offsets.
- [docs/ENGINEERING_LOG.md](docs/ENGINEERING_LOG.md) - dated findings, probes and root-cause analyses.
- [docs/TESTING.md](docs/TESTING.md) - offline checks and live validation runbook.
- [docs/STATUS.md](docs/STATUS.md) - what is done, what is pending, known caveats.
- [tools/STATE.md](tools/STATE.md) - original early-session state notes (historical).

---

## Credits

- **RobRunExternal** by BrawlsMons (commit `f05eb21`) - base driver, mapper integration, overlay, menu and offset pipeline, used as the audited upstream source.
- **kdmapper** - driver mapping framework vendored under `src/mapper/kdmapper`.
- **Il2CppDumper** - metadata / dump generation tools used during reconnaissance.
- **Microsoft WebView2 SDK** - vendored under `third_party/webview2`.