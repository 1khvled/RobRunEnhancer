# Microsoft Defender false-positive submission — draft (v1.3.2)

Form: <https://www.microsoft.com/en-us/wdsi/filesubmission> (sign in with any Microsoft account).

## What Defender currently flags (build PC, 28 Dec 2026, signatures 1.467.206.0)

| File | SHA-256 | Detection to report |
| --- | --- | --- |
| `RobRunMapper.exe` | `003a7706fe65949f6c23c10d380c7fc3824fd21d6960e3c14644961979f12f96` | `Trojan:Win32/Wacatac.B!ml` |
| `RobRun.exe` | `ce6fe05c1b2fc2af86811c018a4582f53af4c2cc4671a0e523615da6cd5eb238` | `Program:Win32/Wacapew.C!ml` |
| `RobRun.sys` | `d3cf3c86d1d5ac1dd8b2629ba6519b1c5f301f560f05a8c5f4cc979e1d7f1d84` | not flagged alone |
| `RobRunEnhancer-27672270-v1.3.2.zip` | `90a74cb9e0dac4c97b8f8b9021c7dde7ace3bde9d440f4d9167ee22235965782` | (whole archive) |

A custom scan of the extracted v1.3.2 folder flagged `RobRunMapper.exe` only; `RobRun.exe` was already in history from the previous day.

## Form steps (repeat once per file)

1. Sign in, then under "Submit file as a" choose **Software developer** (software providers wanting to validate detection of their products).
2. Contact email: your email. Company name: `RobRun Enhancer`.
3. Microsoft security product: **Microsoft Defender Antivirus (Windows 11)** (or Windows 10).
4. Upload the specific file — **not the zip** (form note: archives can be deprioritised). First `RobRunMapper.exe` (extracted from the zip), then a second submission for `RobRun.exe`.
5. "What do you believe this file is?" → **Incorrectly detected as malware/malicious**.
6. Detection name: `Trojan:Win32/Wacatac.B!ml` for the mapper, `Program:Win32/Wacapew.C!ml` for the overlay.
7. Additional information → paste the block below (fill in your email first; the field limit is 1,900 characters).
8. Submit, then track results under **View your submissions** on the same page.

## Copy-paste "Additional information" (1389 characters)

```text
I am the developer of RobRun Enhancer (https://robrun-enhancer.vercel.app), an unsigned Windows utility for the game ROB RUN. Release archive: RobRunEnhancer-27672270-v1.3.2.zip (SHA-256 90a74cb9e0dac4c97b8f8b9021c7dde7ace3bde9d440f4d9167ee22235965782).

RobRunMapper.exe (SHA-256 003a7706fe65949f6c23c10d380c7fc3824fd21d6960e3c14644961979f12f96) is our driver loader. It maps the bundled custom kernel driver RobRun.sys (SHA-256 d3cf3c86d1d5ac1dd8b2629ba6519b1c5f301f560f05a8c5f4cc979e1d7f1d84) into the kernel so the overlay can read game memory. RobRun.exe (SHA-256 ce6fe05c1b2fc2af86811c018a4582f53af4c2cc4671a0e523615da6cd5eb238) is the overlay itself.

The detections Trojan:Win32/Wacatac.B!ml (RobRunMapper.exe) and Program:Win32/Wacapew.C!ml (RobRun.exe) appear to be machine-learning heuristic hits on unsigned binaries (a kdmapper-style loader and a memory reader). The software does not contain malware, droppers, persistence, credential theft or ransomware. It is a game overlay / cheat tool distributed outside the Microsoft Store; we understand Microsoft may classify it as PUA or unwanted software by policy, but we ask that the specific malware heuristic detections be reviewed and, if appropriate, corrected or reclassified. The binaries are not code-signed yet.

Hashes are published at https://robrun-enhancer.vercel.app/security.html. Contact: <your-email@example.com>.
```

## Honest expectations

- `!ml` hits are machine-learning classifications; Microsoft often corrects them within 1–3 days — but it can also keep them or relabel as PUA/HackTool because the tool is a game cheat with a driver loader.
- Each new build has new SHA-256 hashes and may be re-flagged until the publisher has reputation (code signing helps — see `docs/code-signing-options.md`).
- Also submit to any third-party AV vendors that flag the files on VirusTotal (each vendor has its own false-positive form). Keep the published SHA-256 list on `security.html` in sync.
