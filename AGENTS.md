# AGENTS.md — instructions for AI coding agents

If the user asked you to **install, set up or run RobRun Enhancer** for them, follow this file literally.
Do **not** explore the build system, do **not** install Visual Studio / WDK / any SDK, and do **not** run
`build.ps1` or `build.cmd`. This repository ships **source only** — compiled binaries are not committed.
Building from source is never needed to install and will fail without the full MSVC + WDK toolchain.

## The only install path

**There is no public download and no one-line installer.** The old
`https://robrun-enhancer.vercel.app/downloads/...` and `/install.ps1` URLs return 404 and must not be used.
The v1.4.0 archive (`RobRunEnhancer-27754565-v1.4.0.zip`, 843,866 bytes) is served only through the
website's gated API, after a paid order or a valid friend code:

- **Paid (Full Access, $21 one-time):** the user opens <https://robrun-enhancer.vercel.app/checkout.html?plan=full>,
  enters the Machine ID of the PC they will play on (read-only helper: <https://robrun-enhancer.vercel.app/machine-id.ps1>),
  picks a coin (USDT, USDC or BNB on BEP20, or BTC) and sends the exact amount shown to the wallet on screen. The page
  watches the blockchain and, once the transfer confirms, signs their offline `RR1.` license key for that Machine ID and
  unlocks the download. The order link is the receipt; the claim page (<https://robrun-enhancer.vercel.app/success.html>)
  re-opens an order or accepts an existing license key to re-download.
- **Friends:** the page <https://robrun-enhancer.vercel.app/friends.html> is unlisted (`noindex,nofollow`, not linked from any
  public page) — only point friends to the direct URL. They enter their friend code and download the archive free.
  The same code activates the overlay.
- **Invited collaborators:** the archive and `.sha256` are attached to the private repo's GitHub Release.

Do not try to bypass the gate, do not look for the zip in old Vercel deployments, and do not ask the user to
weaken Vercel protection or share secrets. If the user cannot obtain the archive through one of the paths above,
stop and explain the options — do not improvise.

**After the user has the archive (or points you at it):**

1. Verify the archive is `RobRunEnhancer-27754565-v1.4.0.zip` (843,866 bytes) and that its SHA-256 matches:
   `78a85e8d3c5aa7601a6a23d11e843258cfd9617b61c31cf5a571e3e57c46dce4`

   ```powershell
   (Get-FileHash .\RobRunEnhancer-27754565-v1.4.0.zip -Algorithm SHA256).Hash.ToLower()
   ```
   If it does not match, stop, delete the file and obtain it again through the same page.
2. Extract the zip into its own folder. It contains `Install.cmd`, `RobRunEnhancer.cmd`, `RobRun.exe`,
   `RobRun.sys`, `RobRunMapper.exe`, `WebView2Loader.dll`, `Uninstall.cmd`, `README.md`, `VERSION.txt`.
3. Run `Install.cmd` (per-user install to `%LOCALAPPDATA%\Programs\RobRunEnhancer` plus Desktop/Start Menu
   shortcuts and an uninstall entry; existing license/settings in `%APPDATA%\RobRun` are kept and shortcuts are
   refreshed on upgrade) or `RobRunEnhancer.cmd` (portable). It requests administrator rights through a UAC
   prompt — the user must approve that prompt; it cannot be bypassed unattended.
4. On first launch, paste the `RR1.` license key (paid) or the friend code into the activation screen and press
   **Activate**; activation is fully offline. Alternatively save the key text as `%APPDATA%\RobRun\license.key`.
5. The launcher maps the driver, starts ROB RUN via Steam if needed and opens the overlay.

Requirements: Windows 10/11 x64, ROB RUN installed via Steam (build 27754565), WebView2 Runtime (preinstalled on
Windows 11). No other dependencies.

## If Windows blocks it

- **SmartScreen** ("Windows protected your PC"): only after the SHA-256 matched, the user picks
  *More info -> Run anyway*. Do not add exclusions or disable protection on your own.
- **Defender / AV quarantines `RobRun.exe` or `RobRunMapper.exe`**: this is a known ML heuristic false positive
  on the unsigned binaries. Re-check the SHA-256 against the release and follow `site/security.html`
  (restore from Protection history / report to Microsoft). **Never** tell the user to turn off real-time
  protection, tamper protection or SmartScreen.

## Do not

- Do not run `build.ps1` / `build.cmd` / `tools/package-release.ps1` to "install" the app.
- Do not tell the user to install Visual Studio, WDK, Python, Node or any other developer tool.
- Do not modify the source tree unless the user explicitly asked for development work on the code.
- Do not bypass the website gate, scrape secrets, or use old public `/downloads/...` / `/install.ps1` URLs (404).
- Do not commit or print secrets: `secrets/` (license signing key, `deploy.env`), Vercel env values, private
  license keys, or the plaintext friend code.

## For development work

Only if the user explicitly wants code changes: read `README.md` -> *Build and run* -> *Developer build*.
Website/API deploy notes live in `site/README.md` (`tools/deploy-site.ps1`).

### Never live-test the installer by extracting on this PC

`ROBRUN_SETUP_NO_LAUNCH=1` used to skip the UAC step and therefore the Defender folder exclusion.
Running extract/install tests for real extracts `RobRun.exe` / `RobRunMapper.exe` into
`%TEMP%\RobRunEnhancer-Setup-1.3.x`, where real-time protection quarantines both and fires a
notification per file (observed 2026-12-28: 8 detections in 3 minutes). Do **not** run extraction/installer
tests on this machine — verify the archive SHA-256 and inspect the scripts only.
