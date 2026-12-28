# Code signing options for RobRun Enhancer — research (28 Dec 2026)

Goal: reduce SmartScreen "unknown publisher" warnings and antivirus distrust of `RobRun.exe` and `RobRunMapper.exe`.
Reality check first: **code signing is not a guaranteed fix for the Defender ML detections** (`Trojan:Win32/Wacatac.B!ml` / `Program:Win32/Wacapew.C!ml`). Signing proves who published the file; Defender still evaluates behaviour, and a kdmapper-style driver loader plus a memory reader matches a high-risk profile. Signing + false-positive submission + the documented folder exclusion is the practical combination.

## Options compared (sources fetched 28 Dec 2026)

| Option | Price | Availability | SmartScreen | Notes |
| --- | --- | --- | --- | --- |
| **Azure Artifact Signing** (formerly Trusted Signing) | Basic **$9.99/mo** (5,000 signatures/mo, $0.005 after); Premium $99.99/mo | Public Trust orgs: USA, Canada, EU, UK, Australia, NZ, Japan, South Korea, Singapore, Switzerland, Norway, Israel. **Individuals: USA/Canada only** | Reputation builds over time, no instant bypass | No hardware token; CI/CD friendly; identity validation in portal |
| **OV certificate** (SSL.com, Certum, DigiCert, Sectigo, …) | SSL.com OV **$129/yr** (1 yr; $116.10/yr 2 yr; $109.65/yr 3 yr); Certum Standard from **€169–€209**; typical $150–300/yr | **Worldwide**; OV is org-validated (business/entity needed); SSL.com also sells **IV (individual)** with no business entity | Reputation builds over time | June 2023 CA/B rules require key on hardware token or HSM; cloud signing (SSL.com eSigner, Certum in the Cloud) avoids a USB token |
| **EV certificate** | SSL.com EV **$349/yr** (1 yr) down to $149/yr (5 yr); Certum EV from €359–€379; typical $400+/yr | Worldwide; SSL.com EV Sole Proprietor allows individuals without a company | **No longer instant bypass since 2024** (same as OV) | Only real reason: kernel-mode driver signing / enterprise expectations |
| Self-signed / no signature | Free | — | Blocked / strong warnings | Self-signed only for local testing |

Key sources:
- Microsoft Learn, "Code signing options for Windows app developers" (updated 2026-11-10): EV no longer bypasses SmartScreen; OV $150–300/yr; Azure Artifact Signing ~$9.99/mo with the geographic limits; self-signed unsuitable; SignPath Foundation free for qualifying open source. <https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options>
- Azure Artifact Signing pricing: <https://azure.microsoft.com/en-us/pricing/details/artifact-signing/> and quickstart prerequisites (country list): <https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart>
- SSL.com OV/EV/IV product pages: <https://www.ssl.com/products/software-integrity/code-signing/> (prices shown: OV $129/yr, EV $349/yr 1 yr, YubiKey +$379, eSigner cloud signing optional; IV for individuals).
- Certum shop: <https://shop.certum.eu/code-signing.html> (Standard in the Cloud from €209 gross, set from €169, EV from €379 / €359, Open Source €49 — open-source licence only).

## What applies to you (Algeria-based individual)

- **Azure Artifact Signing is not available** for an individual in Algeria (US/Canada only for individuals; public-trust orgs limited to the countries listed). Not worth pursuing unless you have a company registered in an eligible country.
- **OV (organisation) is not an option without a registered legal entity.** The realistic individual routes are:
  - **SSL.com IV Code Signing** — individual-validated, "no business registration required", personal name on the installer, hardware token or eSigner cloud signing. Price on their configure page.
  - **Certum Standard Code Signing** (Poland/EU CA) — accepts individual applicants in many countries; cheapest in-cloud option from €139–€209; check eligibility for Algeria during checkout.
  - **EV Sole Proprietor** (SSL.com) — individual EV; not needed for SmartScreen since 2024, only if you later want kernel-mode driver signing.
- Cost of entry: roughly **$130–€250/year** plus cloud-signing/token fees (a YubiKey is +$379 at SSL.com; cloud HSM signing is usually cheaper).
- **Privacy trade-off:** a certificate puts your verified legal name (and address for OV/EV) in the file signature, publicly visible on every copy of the binary. For a game-cheat product distributed publicly, think about whether you want your real identity attached.

## How signing would be wired in (if you buy a cert)

1. Buy an individual/OV code-signing cert with **cloud signing** (SSL.com eSigner or Certum Simply Sign/Cloud) — no USB token to lose; validation takes ~2–5 business days (ID + selfie + sometimes phone call).
2. Sign these release binaries with `signtool` and a trusted timestamp (e.g. `http://timestamp.digicert.com`):
   - `RobRun.exe`
   - `RobRunMapper.exe`
   - `WebView2Loader.dll` (optional, Microsoft-signed already? it is distributable; skip unless needed)
3. Do **not** bother with the kernel driver `.sys`: it is mapped with kdmapper, not installed through Windows' driver store, so Microsoft attestation/WHQL signing does not apply and would not stop kdmapper heuristics. (An EV cert is only required if you ever switch to an installable driver — and HVCI/vulnerable-driver blocklist would still apply.)
4. Update `tools/package-release.ps1` flow: sign after build, before zipping; repackage, update `VERSION.txt` + `config.js` + `security.html` hashes, redeploy, and publish a GitHub Release.
5. Keep the **same certificate/publisher identity** across releases so SmartScreen reputation accumulates. Expect SmartScreen prompts to continue until a few hundred clean downloads.
6. Defender: signing may reduce or change the heuristic, but submit each new build to WDSI (`docs/defender-submission.md`) and keep the folder-exclusion instructions on the site.

## Recommendation

1. Do the **free** things first: keep the SHA-256 page, keep the per-folder exclusion steps, and submit `RobRunMapper.exe` / `RobRun.exe` to WDSI as a false positive. If Microsoft clears the `!ml` detections, the main pain disappears for free.
2. Only pay for a cert if detections persist after the Microsoft submission or you want the publisher name to show in UAC/SmartScreen. For an individual outside the US/Canada, the cheapest realistic path is **Certum Standard in the Cloud (~€139–€209)** or **SSL.com IV** — and treat it as a reputation/legitimacy investment, not a guarantee against Defender.
