# Testing

## 1. Offline checks (no game required)

### Single-file compile checks

```powershell
cd C:\Users\Abdelli\Projects\RobRunEnhancer
cmd /c tools\_chk_game.bat   # rr_game.c -> obj only
cmd /c tools\_chk_esp.bat    # rr_esp.c  -> obj only
cmd /c tools\_chk_aim.bat    # rr_aim.c  -> obj only
```

Expected: exit code 0. Only pre-existing `C4702` unreachable-code warnings in `rr_game.c` are tolerated.

### Full overlay build

```powershell
cd vendor\RobRunExternal
.\build.cmd -Target Overlay
```

Fails with `LNK1104` only while a running overlay holds `build\overlay\RobRun.exe`.

### Link a fresh binary without stopping the overlay

```powershell
cd C:\Users\Abdelli\Projects\RobRunEnhancer
cmd /c tools\_link_test.bat
```

Compiles `rr_game.c` and `rr_esp.c` and links `build\overlay\RobRun_new.exe` using the existing objects.

### Probe world discovery offline (game running)

```powershell
tools\wscan.exe
```

Expected output includes `GOOD w=<addr> n=<entries> live=<chars>` and a line like `regions=4391 hits=1207 good=1 ms=7953`.

## 2. Live validation runbook

### Prerequisites

- ROB RUN is open and at the main menu or in a match.
- Driver mapped this boot (`\\.\RobRun` exists, `RingToken` present). If not, run `tools\map-driver-elevated.ps1` elevated.
- No old overlay process left running (the restart script stops any `RobRun.exe`).

### Steps

1. **Restart overlay elevated with diagnostics**

   ```powershell
   Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\Abdelli\Projects\RobRunEnhancer\tools\rebuild-restart.ps1'
   ```

   Check `tools\rebuild-restart.log`: `ELEVATED ok`, overlay PID started, expected exe size / timestamp.

2. **Confirm discovery in the diagnostic log**

   ```powershell
   Get-Content "$env:APPDATA\RobRun\overlay-diag.log" -Tail 40
   ```

   Look for:

   - `HINT loaded world=... pid=... live=N` **or** `WS done ... found=[nonzero]`;
   - `READ ... pid=<game pid> world=<addr> disc=... count>0 cam=1 fov=60.0`;
   - `RENDER ... nrender>0 camvalid=1 ... focused=1` while the game is focused;
   - `WD ... battle=1 views=1 aim=1` (once a match has resolved the battle scene).

3. **Verify ESP visually**

   - Players should show boxes / skeletons / names / distances according to `%APPDATA%\RobRun\RobRun.ini`.
   - Toggle rendering with `Insert`, toggle the menu with `F1` (or `Ctrl+F1`).
   - Screenshots can be compared with `recon/live_esp*.png`.

4. **Verify aim assist**

   - Hold right mouse button (default `aa_key=0x12`) while a target is inside the FOV circle and the game window is focused.
   - Check log for `AIM pick` lines, e.g. `AIM pick ... dx= dy= step mx,my`.
   - `mx` / `my` must be non-zero when the crosshair is off target.
   - If movement overshoots / undershoots, tune `aa_aim_cal` (lower = weaker, higher = stronger) or `aa_smooth` (1 fastest .. 10 smoothest).

5. **Verify line of sight**

   - Check `losprobe` lines once battle is resolved: expect `CLEAR`, `BLOCKED` or `UNKNOWN`.
   - If every visible target reports `BLOCKED` and aim does not stick, set `aa_los_on=0` in `%APPDATA%\RobRun\RobRun.ini` and restart the overlay; the geometry code in `rr_los.c` / `rr_los_geom.c` can then be debugged separately.

6. **Verify idle behaviour**

   - Close ROB RUN.
   - Confirm overlay process CPU stays near zero:
     `Get-Process RobRun | Select-Object Id,CPU` twice a few seconds apart.
   - `overlay-diag.log` READ lines should show `pid=0 ... count=0`; no repeated `WS` sweeps.

## 3. Evidence locations

| What | Where |
| --- | --- |
| Overlay diagnostics (current) | `%APPDATA%\RobRun\overlay-diag.log` |
| World hint | `%APPDATA%\RobRun\world.hint` |
| User config | `%APPDATA%\RobRun\RobRun.ini` |
| Elevated restart transcript | `tools\rebuild-restart.log` |
| Mapper log | `tools\map-driver.log` |
| Screenshots / probe output / old live logs | `recon\` |
| Early session notes | `tools\STATE.md` |