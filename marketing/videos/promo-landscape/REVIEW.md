# REVIEW — `promo-landscape`

Reviewed 2026-12-29 against HyperFrames CLI 0.10.81.

## Automated gate (`check`)

Report: `.hyperframes/artifacts/checks/d39e4e1f-4114-445d-8e84-5f37559a4964.json` (generated;
regenerate with `check`). Result: **`ok: true`**, exit 0, first pass with **zero findings**.

| Suite | Errors | Warnings | Info |
| --- | --- | --- | --- |
| Lint | 0 | 0 | 0 |
| Runtime | 0 | 0 | 0 |
| Layout | 0 | 0 | 0 |
| Motion | 0 | 0 | 0 |
| Contrast | 0 | 0 | 24 elements checked |
| Craft | 0 | 0 | 0 |
| Audio | 0 | 0 | 0 |

The layout was written from the start around the safe left column and the right-hand image window,
so unlike the vertical short there was no warning-fix cycle.

## Visual review (`snapshot --review` + spot frames)

Reviewed the beat sheet (`review-beats.jpg`, 14 beats and 6 seams), the phone sheet and full-size
stills at 6.3 s (tension B), 13.6 s (aim proof), 16.3 s (world proof), 19.3 s (menu proof) and 23.8 s
(crypto offer):

- Copy column and image window never collide; all text has clear space around it and stays on canvas.
- Headlines (300 px `$21`, 320 px `$30`/`$21` offer price, 280 px `$360`) dominate the left half
  without covering the right-hand render; kickers and sub-lines remain readable at 1080p.
- Proof beats are visually distinct: each shows a different real overlay render inside an 800 × 525
  window, with a ghost `01`–`04` number, four-bar progress indicator and three levels of copy.
- Red tension panel → dark `$360` panel → violet reveal → dark proof → violet offer A → dark offer B →
  dark trust → dark endcard. Contrast passes on all 24 text elements.
- Seams at 2.5 / 7.5 / 10 / 20 / 25 / 27.5 s are clean hard cuts; no blank frames between scenes.

## Rendered file

`marketing/renders/robrun-enhancer-promo-1920x1080.mp4` — `render --quality delivery --fps 30`.

| Check | Result |
| --- | --- |
| ffprobe | 30.000 s, 8,209,430 bytes (7.83 MB), 2.19 Mbps; video h264 1920×1080 30/1 yuv420p; audio AAC 48 kHz stereo |
| `audio <file> --json` | 30.0 s, integrated −13.3 LUFS, short-term max −9.3 LUFS, sample peak −1.4 dB, true peak −1.4 dB, **clipping 0**, warnings `[]` |
| Frame sheet from the encoded MP4 | 6 frames at 1.5 / 6.5 / 13.5 / 19 / 23 / 28.7 s render correctly (hook, tension B, aim proof, menu proof, offer B, endcard) |

## Not verified / known limits

- **Not listened to by ear** — audio verified by measurement and the HyperFrames audio audit only.
- **No in-game footage** — only real overlay menu renders; the video is framed as an external
  overlay/product promo, not gameplay proof.
- **No voiceover** — music + SFX + on-screen copy only.
- **Not uploaded / not published**; the URL in the endcard points to the site whose live deployment
  still serves the old checkout (503) until the real BEP20 wallet address is configured and the site
  is deployed. Deploy first.
- **Music credit mandatory** (CC BY 4.0): "Drift Phonk Beat By JH" by Johnnie_Holiday.
