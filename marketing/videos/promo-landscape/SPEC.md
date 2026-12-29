# SPEC — `promo-landscape`

16:9 promo for YouTube, the website, X/Twitter and creator outreach. Editable HyperFrames source;
the rendered file lives at `marketing/renders/robrun-enhancer-promo-1920x1080.mp4`.

## Format

| Property | Value |
| --- | --- |
| Canvas | 1920 × 1080, 30 fps, H.264 yuv420p + AAC 48 kHz stereo |
| Duration | 30.000 s (same 7-scene structure and boundaries as the short: 0 / 2.5 / 7.5 / 10 / 20 / 25 / 27.5 / 30) |
| HyperFrames CLI | 0.10.81 (pinned in `package.json`) |
| Language | English, on-screen text only (no voiceover) |
| Audio | Identical audio map to the short: `assets/audio/track.mp3` (0.55, fade-in 0.03, fade-out 0.7) + impacts/whooshes/pops/clicks/chime on lanes 21–25 |
| Fonts | Russo One (display), Chakra Petch 500/600/700 (body) — local `assets/fonts/*.woff2` |
| Palette | `#07070f`, `#0c0b1a`, `#14122a`, `#eef0f8`, `#a3acc2`, `#7c3aed`, `#a78bfa`, `#f43f5e`, `#fb7185`, `#34d399` |

## Layout

- **Left copy column** `left: 200px`, width 660–760 px, vertically centred around y 170–330.
  Headlines 90–300 px (Russo One), kickers 32 px, body/sub-lines 34–44 px, chips 28–32 px.
- **Right window** `left: 920–960px`, width 760–800 px, rounded 24–26 px, 2 px violet/white border,
  deep shadow; holds one real overlay render per beat. Proof frames are 800 × 525 px.
- **Trust** uses a centred logo seal (`left: 1180px`, 440 px circle + 560 px dashed orbit) instead of a
  screenshot.
- **Endcard** is centred in a 1520 × 864 px box (left 200 / top 108).
- Decorative glows, grids, ghost numbers, progress bars, watermarks and zoomed renders carry
  `data-layout-ignore`; every readable element stays inside the 1920 × 1080 frame.

## Scene map

| # | Scene | Time | File | Copy | Motion highlights |
| --- | --- | --- | --- | --- | --- |
| 1 | Hook | 0–2.5 | `compositions/hook.html` | ROB RUN CHEAT · **$21** · ONCE. · Not ~~$30 a month.~~ · LIFETIME LICENSE · ONE PC · tag `v1.3.3 · build 27672270` | `$21` settles 1.06→1 with 0.5 s expo; ONCE blur-in; sub slide; badge back-out; render slides 140 px from right with 1.4° rotation |
| 2 | Tension | 2.5–7.5 | `compositions/tension.html` | A: $30/mo, median of 27 providers, range $12–$40 per month. B: RENTING IT FOR A YEAR, $360, A YEAR., 12 months × $30., card RobRun Enhancer — $21 once. No renewal. | A 0–2.5 s; cut at 2.5 s; B $360 blur-slam; card pops at +0.32 s; meter (12 cells) slides in and fills red cell-by-cell with glow |
| 3 | Reveal | 7.5–10 | `compositions/reveal.html` | ROBRUN ENHANCER · EXTERNAL OVERLAY · v1.3.3 · See everything. / Hit everything. | Logo pop; two tagline lines blur-up 0.22 / 0.32 s; visuals render slides in |
| 4 | Proof | 10–20 | `compositions/proof.html` | 01 VISUALS · ESP / See everyone. / Boxes, skeletons, names, distance. · 02 AIM ASSIST / Lock on. / Enemy-role targeting. Hard lock. · 03 WORLD INTEL / Loot & radar. / Items, keycards, drops, 2D radar. · 04 REAL OVERLAY MENU / Make it yours. / Accent presets, glass, hotkeys. | Four `.lp-beat` layers toggled by `autoAlpha` every 2.5 s; each render zooms 1.24→1 for 0.9 s from a beat-specific origin; beat 4 also slides the settings render over the colours render at 8.7 s |
| 5 | Offer | 20–25 | `compositions/offer.html` | A: NO SUBSCRIPTION. EVER. / $21 / ONCE. LIFETIME. / ONE PC · OFFLINE RR1. LICENSE. B: CRYPTO CHECKOUT · NO CARD / Crypto in. License out. / USDT USDC BNB (BEP20) BTC (BITCOIN) / Pay on-chain. No account. / License + download in one page. / Verified on-chain. | Cut at 2.5 s; price slam; bar pops; two chips pop; B: reveal render slides in, coin tiles pop 60 ms apart, three lines rise at 2.86 / 2.92 / 2.98 s |
| 6 | Trust | 25–27.5 | `compositions/trust.html` | NO HYPE · NO FAKE UNDETECTED. · Published SHA-256 hashes · Honest about EAC risk · No account · no loader | Headings blur-in; three rows slide 0.24 / 0.34 / 0.44 s; seal scales/rotates in; orbit revolves 24° |
| 7 | Endcard | 27.5–30 | `compositions/endcard.html` | ROBRUN ENHANCER · robrun-enhancer.vercel.app · Try the live menu free · Lifetime license: $21. · USDT · USDC · BNB · BTC | Logo pop, name blur-in, URL pill pop, cta1 at 0.24 s, coins 0.32 s, cta2 at 0.38 s (on screen ≈2.1 s) |

Each scene registers one paused timeline on `window.__timelines['s-…']`; `index.html` lists the seven
clips and the audio lanes and registers a paused `main` timeline seeked to 0.

## Assets

Same asset pack as the short (copied): `assets/img/overlay-{visuals,aim,world,colors,settings}.webp`,
`logo.svg`, `og.png`; `assets/fonts/`; `assets/audio/track.mp3` + `assets/audio/sfx/` (with
`CREDITS.md`). All images are renders of the shipped overlay menu, **not** gameplay capture.

## Audio and credits

- Music: **"Drift Phonk Beat By JH" by Johnnie_Holiday** — Freesound 704714, CC BY 4.0
  (`https://freesound.org/people/Johnnie_Holiday/sounds/704714`). Trimmed 10.03–40.03 s, normalised
  `loudnorm=I=-14:TP=-1.5:LRA=7` to 30.000 s. **Credit required on every upload.**
- SFX: see `assets/audio/sfx/CREDITS.md`.

## Files and re-render

```
index.html              root timeline + audio lanes
compositions/*.html     7 scenes
assets/                 img, fonts, audio
meta.json, hyperframes.json, package.json
STORYLINES.md, SPEC.md, REVIEW.md
```

`.hyperframes/` and `renders/` are generated and gitignored.

```bash
cd marketing/videos/promo-landscape
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" check
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" snapshot --review
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" render --quality delivery --fps 30 -o ../../renders/robrun-enhancer-promo-1920x1080.mp4
```

## Editing rules

- Keep readable copy in the left column (x ≥ 200, right edge ≤ 900) or the centred endcard box; the
  right window is for images only.
- Do not add claims that are not verified: no "undetected", no fake reviews/order counts, no silent
  aim, no "9 themes" (six colour presets), no universal confirmation count, no gameplay footage we
  do not have.
- Maintain the same hard-cut scene boundaries and audio cues when swapping copy so the SFX stay on
  the cut points; re-run `check` after any edit and inspect `snapshot` frames before rendering.
