# RobRun Enhancer

**External ESP, aim assist and triggerbot overlay for ROB RUN.**

Current release: **v1.4.0** · Supported ROB RUN build: **27754565** (Steam appid 4262460)

> Build 27754565 support in v1.4.0 was re-derived statically from the updated game metadata and has not been live-tested in a running match yet. Test it in a lobby first and report anything that looks wrong.

> RobRun Enhancer is an independent third-party project and is not affiliated with, endorsed by or associated with ROB RUN, its developers or Valve Corporation / Steam. Use of third-party software carries risk — play on an account you can afford to lose.

---

## What's included

- **Player ESP** — boxes, skeletons, head markers, names, held weapon, distance, armor, chams, crouch state and health text. Each marker is its own toggle, with options for your own character, clan members and police coworkers.
- **Aim assist** — ten selectable joint groups, an FOV circle, automatic *always active* mode (no key hold) or a bindable hold key (keyboard or mouse buttons, including RMB, tracked through Raw Input so holds still register while the game owns the mouse), an **AUTO-AIM ON/OFF button and rebindable toggle hotkey (F2 by default)**, **hard lock (instant snap, default on)** that stays locked on the acquired target until it dies or leaves validity, rate-normalised 3D velocity prediction for strafing / zigzagging / jumping targets, a 0.25 px dead-zone, smoothing and calibration for soft-assist mode, range limit, visibility filter and **enemy-role targeting by default** (a cop locks robbers, a robber locks cops; citizens, hubbers, clan friends and police coworkers are skipped).
- **Triggerbot (auto fire)** — optional companion to aim assist. It only clicks once the crosshair has settled within 3 px of the target joint with clear line of sight, uses short controlled pulses, never fires while you hold the left mouse button, and always releases on target loss, focus loss, menu open or exit.
- **Loot & world intel** — loose ground items, resource loot nodes, storage containers and safes, doors & keycard access, dropped loot and vehicle loot, with seven rarity filter tiers.
- **Vehicles & radar** — vehicle markers, occupant labels, vehicle chams and a local radar (25–500 m) with optional world markers.
- **Glass WebView2 menu** — live search, five themed pages, accent / background colour pickers, opacity and UI scale (80–120%), named theme presets, 15 colour slots, profile Save INI / Reload / Reset defaults and automatic saving.
- **One-click installer & launcher** — `Install.cmd` installs per-user with Desktop and Start Menu shortcuts plus a Windows uninstall entry; `RobRunEnhancer.cmd` elevates once, maps the driver automatically, starts ROB RUN through Steam if needed and launches the overlay.
- **Reliability** — stale-lock recovery when a target disappears, automatic world re-discovery after scene changes, focus-aware safety and zero idle load when ROB RUN is not running.

RobRun Enhancer does **not** predict or control the roulette mini-game or any other server-side outcome — the roulette is server-authoritative, with no client-side RNG involved.

---

## Requirements

- Windows 10 or Windows 11, 64-bit.
- ROB RUN on Steam (appid 4262460), game build **27754565**.
- Administrator approval **once per Windows session** for the launcher, which maps the driver for you.
- Microsoft Edge WebView2 Runtime (preinstalled on Windows 11 and current Windows 10; free from Microsoft if missing).
- No Visual Studio, SDK or build tools are needed to run the release.

---

## Quick start

1. **Extract** the release archive into its own folder (not inside the zip, not in a synced cloud folder).
2. **Install (recommended)** — double-click `Install.cmd`. It copies RobRun Enhancer to `%LOCALAPPDATA%\Programs\RobRunEnhancer`, adds Desktop and Start Menu shortcuts and registers an uninstall entry, then launches the game. Prefer a portable folder? Skip this step and run `RobRunEnhancer.cmd` directly from the extracted folder.
3. **Approve the admin prompt** — `RobRunEnhancer.cmd` checks whether the driver is already mapped, maps `RobRun.sys` if needed, starts ROB RUN through Steam if it is not already running (waiting for `ROB RUN.exe` to appear) and then starts the overlay.
4. **Play** — wait until you are in the lobby or a match, then press `F1` to open the menu. Aim assist is on by default; press `F2` (rebindable) or the **AUTO-AIM** button in the menu to switch it on or off at any time.

After a Windows reboot, run the **RobRun Enhancer** shortcut (or `RobRunEnhancer.cmd`) again — it re-maps the driver automatically. The manual scripts `map-driver.cmd` and `run.cmd` remain available if you prefer the individual steps.

### Controls

| Key | Action |
| --- | --- |
| `F1` | Open or close the settings menu |
| `Insert` | Toggle the overlay (ESP + aim assist + triggerbot) on or off |
| `F2` | Toggle auto-aim on or off (rebindable in the Aim section; only fires while the game or menu is focused) |
| `End` | Save settings and exit |
| `Ctrl` + `F1` / `Insert` / `F2` / `End` | Backup hotkeys if another app captures the plain key |

> **Display mode:** borderless windowed (or fullscreen windowed) is recommended. Exclusive fullscreen can hide the overlay on some setups.

Command-line helpers (all print and exit immediately without starting the overlay): `RobRun.exe --version` prints the version; `RobRun.exe --driver-check` verifies the mapped driver (exit 0 when ready, used by the launcher); `RobRun.exe --machine-code` prints your 16-character Machine ID; `RobRun.exe --license-status` prints the current license status (exit 0 when active).

### Licensing & activation (offline, one PC)

On first launch the menu shows a **Machine ID** (`XXXX-XXXX-XXXX-XXXX`) derived locally from your Windows Machine GUID, SMBIOS UUID and system-volume serial. The same ID is shown by `RobRun.exe --machine-code` and by the read-only `machine-id.ps1` helper on the website.

- **Full Access (paid):** enter your Machine ID on the [checkout page](https://robrun-enhancer.vercel.app/checkout.html?plan=full) before paying ($21 one-time via Paddle). Right after payment the success page verifies the order, signs a `license.key` bound to that Machine ID and unlocks the installer download. Paste the `RR1.` key into the activation screen and press **Activate** — or place the file at `%APPDATA%\RobRun\license.key` or beside `RobRun.exe`.
- **Friends:** paste the friend code you were given into the same activation screen, or download the installer from the friends page with the same code.

The overlay verifies an ECDSA P-256 signature against its embedded public key and checks that the Machine ID matches this PC. Activation never needs an internet connection and sends nothing anywhere; sharing a license key across PCs does not work. Deleting `license.key` locks the overlay until you paste it again. A Windows reinstall, motherboard/SMBIOS change or new system disk can change the Machine ID — contact support with your order ID and the new ID for a reissue.

> **Security honesty:** RobRun Enhancer is unsigned and includes a kernel memory-read driver. Windows SmartScreen and antivirus engines may warn about the download or the mapper/driver. Always check the SHA-256 hashes in `VERSION.txt` and on the Security page before running anything; see the site's Security & antivirus page for the exact checks and false-positive reporting steps. Client-side license hardening is best effort, not uncrackable DRM.

---

## Recommended settings

| Setting | Recommended | Notes |
| --- | --- | --- |
| Aim assist active | **On** | Master switch for aim assist and triggerbot |
| Enemy roles only (skip citizens) | **On** | A cop targets robbers, a robber targets cops; citizens, hubbers and teammates are ignored |
| Hard lock (instant snap) | **On** | Holds the acquired target with a single-step snap; turn off for smoothed soft assist |
| Velocity prediction | **On** | Leads strafing, zigzagging and jumping targets using the current snapshot rate |
| Always active (no key hold) | **On** | Armed whenever ROB RUN is focused; turn off to use a hold key (Alt by default) |
| Visible only (LOS check) | **On** | Prefers targets you can see; falls back safely while LOS data loads |
| Target joint group | **Head** | Try Neck & shoulders or Chest & spine for a softer feel |
| FOV radius | **300 px** | 250–300 px works well for most players |
| Smoothing | **2** | Used only with hard lock off; 1 is fastest, 10 is softest |
| Calibration | **100** | Raise or lower until the crosshair settles without drifting past the joint |
| Triggerbot (auto fire) | **Off at first** | Fires real shots once enabled — try it when you are happy with the aim feel |

Settings save automatically to `%APPDATA%\RobRun\RobRun.ini`. If a `RobRun.ini` file sits beside `RobRun.exe`, that portable file takes priority. The **Settings** page in the menu shows the active config path, lets you apply named theme presets, changes the menu scale, and offers **Save INI**, **Reload** and a two-click **Reset defaults**.

### Menu theme keys

You can also edit these directly in `RobRun.ini` or from the Colours and Settings pages:

| Key | Meaning | Default |
| --- | --- | --- |
| `ui_accent` | Accent colour (`0xRRGGBB`) | `0x4C8DFF` |
| `ui_bg` | Menu background colour (`0xRRGGBB`) | `0x0A0E16` |
| `ui_opacity` | Menu opacity, 20–100 | `82` |
| `ui_scale` | Menu UI scale, 80–120 | `100` |

Colour slots 1 and 2 default to Bone skeleton (`0x56A8FF`) and Head marker (`0x56A8FF`).

---

## Files in this folder

| File | Purpose |
| --- | --- |
| `RobRun.exe` | Overlay, ESP, aim assist, triggerbot and WebView2 menu |
| `RobRun.sys` | Kernel memory-read driver |
| `RobRunMapper.exe` | Maps the driver for the current Windows session |
| `WebView2Loader.dll` | WebView2 runtime loader |
| `RobRun.ico` | Application and shortcut icon |
| `Install.cmd` | One-click per-user installer (copies files, creates shortcuts and uninstall entry, launches) |
| `RobRunEnhancer.cmd` | One-click launcher (elevates, maps driver if needed, starts ROB RUN through Steam, starts the overlay) |
| `Uninstall.cmd` | Removes shortcuts, install folder, uninstall entry and (optionally) saved settings |
| `map-driver.cmd` | Manual fallback: right-click → Run as administrator to map the driver |
| `run.cmd` | Manual fallback: starts the overlay (delegates to the launcher) |
| `VERSION.txt` | Release version, game build and SHA-256 hashes |
| `README.md` | This guide |

---

## Troubleshooting

- **Driver mapping failed** — approve the administrator prompt from `RobRunEnhancer.cmd` and make sure `RobRun.sys`, `RobRunMapper.exe` and `RobRun.exe` are in the same folder. Run `map-driver.cmd` as administrator to see the mapper output. If your antivirus quarantined `RobRunMapper.exe` or `RobRun.sys`, restore them or exclude the folder, close other tools that use kernel drivers, reboot and try again.
- **Launcher does not start the game** — make sure Steam is running and ROB RUN is installed (appid 4262460). Start ROB RUN once manually from Steam, then run `RobRunEnhancer.cmd` again.
- **Menu is blank or does not open** — install or repair the Microsoft Edge WebView2 Runtime, then restart the overlay. Make sure `F1` is not captured by another app. If the menu looks too large or small, change the scale on the Settings page.
- **No ESP boxes** — press `Insert` to make sure the overlay is enabled, confirm your game is build 27754565 and try borderless windowed mode. Open and close the menu (`F1`) once or restart the overlay while already in the lobby.
- **Aim assist is on but the mouse does not move** — ROB RUN must be the focused window and the menu closed. Make sure a target is inside the FOV circle and not filtered out by your target restrictions. If *Always active* is off, hold your bound key.
- **Game updated** — offsets change with game patches. Check the store page or site changelog for the supported build and download a matching release when available.
- **Uninstall** — run `Uninstall.cmd` from the Start Menu folder or Windows Settings → Installed apps → RobRun Enhancer. It stops the overlay, removes the shortcuts, install folder and uninstall entry, and asks whether to delete `%APPDATA%\RobRun`. If you ran the launcher from a portable folder, just delete that folder. The mapped driver disappears after the next reboot.

---

## Release hardening

Best-effort protection against casual reverse engineering — not a guarantee against a determined analyst:

- The embedded menu markup (`menu.html`) is XOR-obfuscated and packed into a generated resource (`menu.dat`) at build time, never shipped as plain HTML in the binary.
- Release builds contain no PDB paths, source file names or plaintext menu markup.
- The offline license public key is embedded obfuscated, tokens are verified with Windows CNG (ECDSA P-256 / SHA-256), and an anti-debug check runs during activation. These measures raise the cost of casual copying; they are best effort and not a guarantee against a determined reverse engineer.
- The application icon and version resource are embedded; the overlay runs elevated through its manifest as before.

---

## For developers (building from source)

Source lives in the private `RobRunEnhancer` repository. Building the release requires Visual Studio 2022 Build Tools with the Desktop development with C++ workload and Windows Driver Kit 10.0.26100.0 (driver target only).

```powershell
# Build overlay, driver and mapper, then assemble dist/
.\build.ps1 -Target All -Deploy
```

Outputs:

- `build/overlay/RobRun.exe`
- `build/driver/RobRun.sys`
- `build/mapper/RobRunMapper.exe`
- `dist/` — runtime files, launcher scripts, icon and this README

The build packs `resources/menu.html` into `resources/menu.dat` (XOR with a key split between `build.ps1` and `src/overlay/menu_webview.cpp`) before compiling resources. `menu.dat` is generated and git-ignored; edit `menu.html` only.

Offsets for the supported game build are generated into `src/overlay/robrun_offsets.h` and `src/overlay/robrun_sdk_offsets.h` (reports in `offsets/`). Regenerate them after a game patch.

---

## Support

Support contact details are provided on the website where you purchased your licence. Please include your order ID, your Machine ID if it is a licensing question, and a clear description (plus `overlay-diag.log` if you enabled diagnostics with `ROBRUN_DIAG=1`) so we can help quickly. For hash checks, SmartScreen and antivirus guidance, see the **Security & antivirus** page on the website.
