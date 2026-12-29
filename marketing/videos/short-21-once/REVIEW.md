# REVIEW — `short-21-once`

Reviewed 2026-12-29 against HyperFrames CLI 0.10.81.

## Automated gate (`check`)

Final report: `.hyperframes/artifacts/checks/e14fae94-ae5a-4a5c-89a3-623b1f501114.json`
(generated; regenerate with `check`). Result: **`ok: true`**, exit 0.

| Suite | Errors | Warnings | Info |
| --- | --- | --- | --- |
| Lint | 0 | 0 | 0 |
| Runtime | 0 | 0 | 0 |
| Layout | 0 | 0 | 0 |
| Motion | 0 | 0 | 0 |
| Contrast | 0 | 0 | 22 elements checked |
| Craft (reading time / text floor) | 0 | 0 | 0 |
| Audio | 0 | 0 | 0 |

History of the pass (kept because it explains the layout):

- **v1** passed lint/runtime/motion/contrast/audio but had **10 layout warnings** (`outside_safe_zone` on
  the hook hero, reveal tagline, proof kickers/desc, a proof kicker, offer price and the endcard CTA),
  1 info (the hook image panel out of canvas) and **9 craft findings** (`line_unread` on four proof/offer/
  endcard lines and `text_below_floor` on the 26 px coin labels).
- **v2** rebuilt every scene on a shared left safe box (left 120, width ≤ 660, top 300, bottom ≤ 1248),
  removed negative margins, made the proof stats 34–84 px, split the endcard CTA into two timed lines
  and the offer flow into three short lines, raised coin labels to 28 px, and marked decorative
  layers/images `data-layout-ignore`. One layout warning remained (hook title at y 282, above the 300
  floor) — fixed by moving `.hk-safe` to `top: 320px`; the final report above is clean.

## Visual review (`snapshot --review` + spot frames)

Reviewed the phone contact sheet (`review-phone.jpg`, 14 beats, 6 seams) and full-size stills at
6.3 s (tension `$360` card), 13.6 s (aim proof), 16.3 s (world proof), 19.3 s (menu proof) and
23.8 s (crypto panel):

- Safe-zone compliance visually confirmed: all copy sits in the left/middle column clear of the
  TikTok right rail and bottom caption area; nothing clips off the canvas.
- Type: Russo One headlines and Chakra Petch body loaded from local woff2 (12 fonts loaded per the
  capture log); no fallback-font flashes in the stills.
- Each proof beat shows a distinct real overlay render inside a rounded frame with a visible caption,
  ghost number and progress bar; images stay inside the frame (overflow hidden).
- Colour checks: `$30/mo` red panel → dark `$360` panel → violet reveal → dark proof → violet offer A →
  dark offer B → dark trust → dark endcard. Contrast ratio passes on all 22 text elements.
- Seam strips at 2.5 / 7.5 / 10 / 20 / 25 / 27.5 s show clean hard cuts with the whoosh/impact cue on
  the same frame; no flash of empty frame between scenes.

## Rendered file

`marketing/renders/robrun-enhancer-short-1080x1920.mp4` — rendered with
`render --quality delivery --fps 30`. 900 frames captured (static dedup reused 502/900).

| Check | Result |
| --- | --- |
| ffprobe | 30.000 s, 6,899,272 bytes (6.58 MB), 1.84 Mbps; video h264 1080×1920 30/1 yuv420p 1.63 Mbps; audio AAC 48 kHz stereo 202 kbps |
| `audio <file> --json` | 30.0 s, integrated −13.3 LUFS, short-term max −9.3 LUFS, sample peak −1.4 dB, true peak −1.4 dB, **clipping 0**, warnings `[]` |
| Frame sheet from the encoded MP4 | 6 frames at 1.5 / 6.5 / 13.5 / 19 / 23 / 28.7 s render correctly (hook, tension B, aim proof, menu proof, offer B, endcard) |

## Not verified / known limits

- **Not listened to by ear.** Audio was checked by measurement only (loudness, peaks, clipping,
  stream layout) and by the HyperFrames audio audit; nobody has auditioned the mix on speakers or
  headphones yet. Do that before uploading: confirm the music/SFX balance (music 0.55, impacts 0.8).
- **No in-game footage.** The proof beats show the real overlay menu renders only, and the copy says
  `EXTERNAL OVERLAY` / `REAL OVERLAY MENU`; nothing implies gameplay capture. If real captures are
  supplied later, swap the proof images and re-check.
- **No voiceover.** No TTS was available in this environment (HeyGen not signed in, no local voice
  models); the short relies on on-screen copy + music + SFX.
- **Not uploaded anywhere.** Links point to `robrun-enhancer.vercel.app`, whose live deployment still
  serves the old Paddle-era checkout (503 `checkout_not_enabled`) until the real BEP20 wallet address
  is supplied and `tools/deploy-site.ps1` runs. **Deploy the site before publishing this video.**
- Music is CC BY 4.0 — credit **"Drift Phonk Beat By JH" by Johnnie_Holiday** is mandatory in every
  upload description (text is ready in `marketing/README.md`).
