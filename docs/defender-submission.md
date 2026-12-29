# Microsoft Defender false-positive submission — draft (v1.3.3)

Form: <https://www.microsoft.com/en-us/wdsi/filesubmission> (sign in with any Microsoft account).

## Files and hashes (v1.3.3, rebuilt package)

Detection labels below were observed on v1.3.2 (build PC, 28 Dec 2026, signatures 1.467.206.0). Re-check the current v1.3.3 files in Defender / VirusTotal before submitting so the detection names are current.

| File | SHA-256 | Detection to report (re-check on v1.3.3) |
| --- | --- | --- |
| `RobRunMapper.exe` | `398f789a83aa55c973b52a7ef179c2050d6c98cddde01f486f603ee571c06ae4` | `Trojan:Win32/Wacatac.B!ml` |
| `RobRun.exe` | `3db3cbcfa92ad60b8c01637f0ba100e8e7d54d114ae20ddf4539624c9ec722c8` | `Program:Win32/Wacapew.C!ml` |
| `RobRun.sys` | `749b6b581cc81c240be2512080ec2d82c82f37fe616a94a5dfd5edd9eb073f03` | not flagged alone |
| `RobRunEnhancer-27672270-v1.3.3.zip` | `570ce66084e24c65cb5dcf11224ded3fde912e0541ecca7d8a21489c2e063fe0` | (whole archive, 843,313 bytes) |

## Form steps (repeat once per file)

1. Sign in, then under "Submit file as a" choose **Software developer** (software providers wanting to validate detection of their products).
2. Contact email: your email. Company name: `RobRun Enhancer`.
3. Microsoft security product: **Microsoft Defender Antivirus (Windows 11)** (or Windows 10).
4. Upload the specific file — **not the zip** (form note: archives can be deprioritised). First `RobRunMapper.exe` (extracted from the zip), then a second submission for `RobRun.exe`.
5. "What do you believe this file is?" → **Incorrectly detected as malware/malicious**.
6. Detection name: `Trojan:Win32/Wacatac.B!ml` for the mapper, `Program:Win32/Wacapew.C!ml` for the overlay (confirm names on v1.3.3 first).
7. Additional information → paste the block below (fill in your email first; the field limit is 1,900 characters).
8. Submit, then track results under **View your submissions** on the same page.

## Copy-paste "Additional information"

```text
I am the developer of RobRun Enhancer (https://robrun-enhancer.vercel.app), an unsigned Windows utility for the game ROB RUN. Release archive: RobRunEnhancer-27672270-v1.3.3.zip (SHA-256 570ce66084e24c65cb5dcf11224ded3fde912e0541ecca7d8a21489c2e063fe0).

RobRunMapper.exe (SHA-256 398f789a83aa55c973b52a7ef179c2050d6c98cddde01f486f603ee571c06ae4) is our driver loader. It maps the bundled custom kernel driver RobRun.sys (SHA-256 749b6b581cc81c240be2512080ec2d82c82f37fe616a94a5dfd5edd9eb073f03) into the kernel so the overlay can read game memory. RobRun.exe (SHA-256 3db3cbcfa92ad60b8c01637f0ba100e8e7d54d114ae20ddf4539624c9ec722c8) is the overlay itself.

The detections Trojan:Win32/Wacatac.B!ml (RobRunMapper.exe) and Program:Win32/Wacapew.C!ml (RobRun.exe) appear to be machine-learning heuristic hits on unsigned binaries (a kdmapper-style loader and a memory reader). The software does not contain malware, droppers, persistence, credential theft or ransomware. It is a game overlay / cheat tool distributed outside the Microsoft Store; we understand Microsoft may classify it as PUA or unwanted software by policy, but we ask that the specific malware heuristic detections be reviewed and, if appropriate, corrected or reclassified. The binaries are not code-signed yet.

Hashes are published at https://robrun-enhancer.vercel.app/security.html. Contact: <your-email@example.com>.
```

## Honest expectations

- `!ml` hits are machine-learning classifications; Microsoft often corrects them within 1–3 days — but it can also keep them or relabel as PUA/HackTool because the tool is a game cheat with a driver loader.
- Each new build has new SHA-256 hashes and may be re-flagged until the publisher has reputation (code signing helps — see `docs/code-signing-options.md`).
- Also submit to any third-party AV vendors that flag the files on VirusTotal (each vendor has its own false-positive form). Keep the published SHA-256 list on `security.html` in sync.
