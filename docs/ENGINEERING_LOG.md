# Engineering Log

Chronological record of the reverse-engineering work, root causes and fixes on ROB RUN build `27650318`. Dated 2026-12-25 unless noted.

## 1. Starting point

- Upstream project `RobRunExternal` (commit `f05eb21`) had a working structure but targeted an older game build and could not find the live world on 27650318.
- Public RobRun repositories and binaries other than the audited upstream source were treated as untrusted and never executed.
- Kernel route chosen: build and map `RobRun.sys` with the bundled kdmapper loader.

## 2. Driver mapping

- First mapper attempt failed with `[-] vulnerable driver: service 0xc0000022` / `Failed to load the mapper support driver`.
- Causes: `VulnerableDriverBlocklistEnable=1` (iQIW64.SYS in `driversipolicy.p7b`) and HVCI enabled.
- Preparation (`tools/prep-reboot.ps1`, elevated):
  - `HKLM\SYSTEM\CurrentControlSet\Control\CI\Config\VulnerableDriverBlocklistEnable = 0`
  - `HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity\Enabled = 0`
  - Defender exclusions for the build directory and the mapper/overlay processes.
- After the planned reboot, `tools/after-reboot.ps1` mapped the driver successfully: `\\.\RobRun` present, `HKLM\SYSTEM\RobRun\RingToken` written.
- Transport verified with `rr_read` / batch probes (see `tools/memtool.c`, `tools/wscan*.c`).

## 3. Obfuscated build 27650318

Managed class names changed to short lowercase strings. Findings recorded in `recon/cls_a.txt`, `recon/cls_b.txt`, `recon/clsnames.txt`, `recon/anchor_map.txt`:

| Semantic class | Runtime name |
| --- | --- |
| `UnityEntry` | `pkl` |
| `Game` | `yiu` |
| `GameModel` | `yim` |
| `BattleModel` | `fzg` |
| `BattleEntitiesModel` | `fzy` |
| `BattleEntitiesUpdater` | `fzc` |
| `BattleAimTargetUpdater` | `ood` |
| `BattleCameraModel` | `orq` |
| `BattleCharacterModel` | `sqq` (also seen as `sqh` in earlier notes) |
| `WorldEntitiesModel` | `lgg` |
| `WorldModel` | `lgf` |
| `CharacterHideObjectStateModel` | `svj` |

- `rr_unity.c` gained `g_class_aliases[]` and alias-aware `u_is()` so existing code keeps using clean class names.
- Offsets were re-derived field-by-field against the new dump: automated type/order matching plus targeted disassembly (`recon/dis_*.txt`, `tools/cmp_props*.py`, `tools/align_types.py`).

## 4. Camera and roster

- Camera: pose is taken from `BattleCameraModel` (`orq`) orientation quaternion at `+0x60` and position at `+0x70`; `camera_basis_from_rot()` builds forward/right/up. Stored basis vectors at `+0x3c/+0x48/+0x54` are only fallbacks. Camera is decoupled from the local player.
- Roster: dictionary at `WorldEntitiesModel + 0x18` (`RR_OFF_WEM_BATTLE_CHARS`) with stride `0x18`. Probes confirmed live rosters, e.g. `w=1f9ecad8000 dict=1f9ec85ff00 n=11 live=7` and `w=1f9f1b0c000 n=14 live=5`.
- Local player is identified through `BattleCharacterModel + 0x260` (`PlayerBattleModel`).
- `entry_roots()` via Unity GOM at `RR_UNITY_GOM_RVA 0x2230768` became stale in long-lived processes (`stage=gom`); runtime fallbacks were added: fast class slots, scene search, and validated memory scans.

## 5. Fast class resolution

- `fast_class_base()` locates the class cache base by validating `base + RR_CLS_OFF_CHAR` (`0x02cba5d0`) as `BattleCharacterModel`; base must be 256 MB-aligned.
- `fast_resolve_scene_classes()` derives:
  - `RR_CLS_OFF_CAMERA = 0x0288fc20` -> `BattleCameraModel` class
  - `RR_CLS_OFF_WORLD = 0x02c58fb0` -> `WorldEntitiesModel` class
- Avoids repeated full heap scans for class objects.

## 6. Live ESP evidence (earlier build)

- A live match showed `count = 170..206`, `cam = 1`, `RENDER ... nrender=170..206 ... focused=1`; screenshots saved as `recon/live_esp1.png` ... `recon/live_esp4.png` and `recon/game_with_overlay.png`.
- Example log lines from `recon/overlay-diag.log`:
  - `RENDER t=41376734 nrender=111 camvalid=0 aa_on=1 aa_key=0x12 held=0 ... fgpid=12064 gamepid=12064 focused=1 menu=0 ...`
  - `INIT t=42106390 img=7ff6a9b70000 er=gom nent=0 entry=0 game=0 model=0 bmodel=0 battle=0 world=0 ercam=0 kchar=24a22cba5d0 kcam=24a2288fc20 kworld=24a22c58fb0 gworld=24ce9603000 gcam=24cea2ae990 n=8`
  - `READ t=42106390 tick=0 pid=12064 img=7ff6a9b70000 world=24ce9603000 disc=1 count=8 cam=1 fov=60.0 dead=0 gone=0`
- Remote players resolved full rigs (`nbones=94 rig=1`); local player short rig (`nbones=7 rig=0`).

## 7. World discovery failure on the new overlay build

Symptoms: new scan logic found characters in live probes but the overlay stayed blind (`world=0`, `count=0`).

Root causes found:

1. `list_regions()` accepted mapped read-only image/file regions, so heap scans wasted time / coverage on gigabytes of mappings and could skip relevant arenas.
2. `world_scan_range()` capped chunks at 1024, truncating coverage of the ~2 GB private heap.
3. The region list was captured once at startup; the allocator creates and frees whole heap arenas, so it went stale.
4. No memory of previously validated world after overlay restart.

Fixes:

- `list_regions_mode()` restricts to committed private writable heap (`state == 0x1000`, `protect & 0xCC`, `type == 0x20000`).
- Added `list_regions_all()` fallback (committed readable regions).
- `world_scan_range()` refreshes regions every sweep, uses 4 MB chunks and `WCHUNK_MAX = 8192`, with three passes:
  1. `g_inst_regions` (recent character regions),
  2. private writable heap,
  3. all committed readable regions.
- Live probe (`tools/wscan.exe`) confirmed: `regions=4391 hits=1207 good=1 ms=7953`, `GOOD w=1f9f1b0c000 n=14 live=5`.
- Persisted hint `%APPDATA%\RobRun\world.hint`: written on discovery (scan / entry roots / `game_init`) and world loss; validated on load (PID match, class word, dictionary, at least one live character). `HINT loaded world=... pid=... live=...`.
- `scan_worker` retry cadence: 3 s foreground, 12 s background, immediate on layout change, 2.5 s with hint; nap 500 ms when world+cache exist or game is foreground, 4 s otherwise. After world discovery calls `cache_from_world()` instead of `instance_scan(0, 0)`.

## 8. Aim assist never engaged

Symptoms: holding RMB with targets on screen produced no mouse movement.

Root cause: with `aa_los_on=1` and battle not yet resolved, `rr_los_check()` always returned `RR_LOS_UNKNOWN`; old `aa_clear_path()` required `RR_LOS_CLEAR`, so every candidate was filtered out.

Fixes:

- `aa_clear_path()` now returns `rr_los_check(start, end) != RR_LOS_BLOCKED` (UNKNOWN is accepted).
- `aa_tick()` retries `rr_aim_pick` with `clear = NULL` if the LOS-filtered pick returns no player, so missing or false-BLOCKED LOS cannot blind aiming.
- Snapshot gate reduced from 20 ms to 8 ms.
- Response time function: `aim_response_ms(smooth) = 5 + 3 * clamp(smooth, 1, 10)` -> 20 ms at `smooth=5` (previously slower).
- Per-step mouse clamp: `max(12, 64 * calib)` (raised from smaller cap).
- Added `AIM pick` / `AIM nopick` diagnostics with projected error and mouse step for live tuning.

## 9. CPU spin when game is closed

Symptoms: Windows key / Alt+Tab unresponsive after closing the game; overlay process consuming ~3.5 CPU-seconds per 2 s (over 4,100 CPU-seconds accumulated) on a 4-core machine, starving Explorer.

Root causes:

- The old hidden overlay was built before the idle guard; `scan_worker` kept sweeping when `g_rr_pid == 0`.
- ReadThread attempted `rr_attach` / init every iteration without throttling.

Fixes:

- `scan_worker`: `if (!g_rr_pid) { Sleep(1000); continue; }`.
- ReadThread: attach attempts throttled to once per second.
- Old overlay process was killed via elevated helper; background CPU freed.

## 10. Diagnostics hygiene

- `rr_diag` / `gdiag` now no-op unless `ROBRUN_DIAG=1`.
- Log path moved to `%APPDATA%\RobRun\overlay-diag.log`; the old `recon\overlay-diag.log` is no longer written by the overlay.
- `tools/rebuild-restart.ps1` sets `ROBRUN_DIAG=1`, stops any old overlay, swaps in `RobRun_new.exe` when newer than all source files (otherwise rebuilds), launches, and logs to `tools/rebuild-restart.log`.
- `tools/_link_test.bat` compiles `rr_game.c` + `rr_esp.c` and links `RobRun_new.exe` without touching the locked/running overlay.

## 11. Current build state

- Overlay sources compile clean (MSVC `/W4`); only two pre-existing `C4702` warnings at `rr_game.c:1411` and `rr_game.c:1241`.
- Full link succeeded: `vendor/RobRunExternal/build/overlay/RobRun_new.exe`, 1,059,328 bytes, 2026-12-25 16:07:36.
- Not yet live-tested with the game open. See [STATUS.md](STATUS.md) and [TESTING.md](TESTING.md).