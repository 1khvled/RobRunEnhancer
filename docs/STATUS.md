# Status

Updated 2026-12-25 (latest offline changes).

## Done

| Item | State | Evidence |
| --- | --- | --- |
| Driver mapping | Done on target machine | `\\.\RobRun`, `HKLM\SYSTEM\RobRun\RingToken`, live probes |
| Memory transport | Working | `rr_read`, batch reads, region queries via `rr_mem.c` |
| Build 27650318 offsets / class aliases | Done | `src/overlay/robrun_offsets.h`, `rr_unity.c`, `offsets/*.json` |
| Camera decoupled from local player | Done | `BattleCameraModel +0x60/+0x70` |
| Fast class resolution | Done | `RR_CLS_OFF_CHAR/CAMERA/WORLD` |
| World roster discovery | Working / hardened | `world + 0x18` dictionary, 3-pass scan, persisted validated hint |
| ESP rendering | Verified live on earlier build | `recon/live_esp1..4.png`, `nrender=111..206`, `count=170+`, `cam=1` |
| LOS tri-state + fallback | Done in source, compiled | `aa_clear_path()`, retry with `clear=NULL` |
| Aim speed tuning | Done in source, compiled | 8 ms gate, `5 + 3*smooth` response, per-step clamp `max(12, 64*cal)` |
| CPU idle guard when game closed | Done in source, compiled | `scan_worker` idle + 1 Hz attach throttle; old PID 13920 killed |
| Opt-in diagnostics | Done | `ROBRUN_DIAG=1` -> `%APPDATA%\RobRun\overlay-diag.log` |
| Elevated rebuild / restart helper | Done | `tools\rebuild-restart.ps1`, uses prebuilt `RobRun_new.exe` |
| Full link | Verified | `vendor\RobRunExternal\build\overlay\RobRun_new.exe` - 1,059,328 bytes, 2026-12-25 16:07:36 |
| Private GitHub repository | Uploaded | see repo root |

## Pending (requires game open + one UAC confirmation)

1. Run elevated `tools\rebuild-restart.ps1` to stop any old overlay, install `RobRun_new.exe` as `RobRun.exe`, and relaunch with `ROBRUN_DIAG=1`.
2. Confirm in `%APPDATA%\RobRun\overlay-diag.log`:
   - `HINT loaded` or `WS done ... found!=0`
   - `READ ... count>0 cam=1`
   - `RENDER ... nrender>0 camvalid=1 focused=1`
   - `WD ... battle/views/aim` non-zero once battle resolves.
3. Hold RMB in a focused match: confirm `AIM pick ... mx,my` non-zero and crosshair tracks; tune `aa_aim_cal` / `aa_smooth` if needed.
4. Inspect `losprobe`: if LOS resolves to `BLOCKED` for visible targets, set `aa_los_on=0` and debug `rr_los*.c` separately.

## Known caveats

- `entry_roots()` legacy path via `RR_UNITY_GOM_RVA 0x2230768` fails on long-lived processes (`stage=gom`); discovery relies on fast class slots, scene search and the validated full sweep. This is by design now.
- `RobRun_new.exe` must be installed by the elevated helper (or by copying over `RobRun.exe` while overlay is stopped); `build.ps1 -Target Overlay` writes `RobRun.exe` directly.
- The helper scripts (`tools\rebuild-restart.ps1`, `map-driver-elevated.ps1`, `after-reboot.ps1`, `prep-reboot.ps1`) contain the absolute project path `C:\Users\Abdelli\Projects\RobRunEnhancer`; edit `$root` after cloning elsewhere.
- Security trade-offs made for mapping (HVCI off, vulnerable-driver blocklist off, Defender exclusions) persist on the test machine until re-enabled manually.
- RobRunExternal source modifications are uncommitted relative to upstream commit `f05eb21`, but are included in this repository as a full snapshot.

## Excluded from git on purpose

- `dump_new/` (283 MB IL2CPP dump + `script.json` 212 MB)
- `tools/types.pkl`, `tools/types2.pkl` (140 MB Python pickles)
- `recon/metadata_dec.bin`, `recon/metadata_region.bin` (95 MB)
- `vendor/robrun-external-reader/` (untrusted third-party reference repo, 293 MB)
- Build outputs (`vendor/RobRunExternal/build/`) and root `*.obj`
- `tools/*.exe`, `tools/*.zip`

Regenerate with Il2CppDumper / the scripts in `tools/` if needed.