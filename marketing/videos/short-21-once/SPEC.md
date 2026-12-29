# SPEC — `short-21-once`

Vertical short for YouTube Shorts / TikTok / Instagram Reels. This folder is the editable
HyperFrames source; the rendered file lives at
`marketing/renders/robrun-enhancer-short-1080x1920.mp4`.

## Format

| Property | Value |
| --- | --- |
| Canvas | 1080 × 1920, 30 fps, H.264 yuv420p + AAC 48 kHz stereo |
| Duration | 30.000 s (7 scenes; boundaries 0 / 2.5 / 7.5 / 10 / 20 / 25 / 27.5 / 30) |
| HyperFrames CLI | 0.10.81 (`package.json` pins it) |
| Language | English, on-screen text only (no voiceover) |
| Audio | Music bed `assets/audio/track.mp3` at 0.55, plus SFX lanes (impacts, whooshes, pops, clicks, chime) |
| Fonts | Russo One (display), Chakra Petch 500/600/700 (body) — local `assets/fonts/*.woff2` |
| Brand palette | bg `#07070f`, bg-2 `#0c0b1a`, surface `#14122a`, text `#eef0f8`, muted `#a3acc2`, primary `#7c3aed`, primary-2 `#a78bfa`, accent `#f43f5e`, accent-2 `#fb7185`, success `#34d399` |

## Safe zone (the reason for the layout)

The `check` auditor intersects the TikTok, Reels and YouTube Shorts safe zones for 9:16:

- left ≥ **120 px**, right ≤ **780 px** below y = 840 (≤ 888 above), top ≥ **300 px**, bottom ≤ **1248 px**;
- no text under 28 px (checker floor);
- on-screen lines need to stay long enough to be read — roughly `0.5 s + 0.3 s × words`, and the
  closing line ≥ 2 s.

Every scene keeps its copy inside a `.…-safe` box at `left: 120px`, width ≤ 660 px (right edge 780),
top ≥ 300 px. Glow/grid layers and the zoomed proof images are decorative and marked
`data-layout-ignore` so overflow is intentional (no scrollbars, clipped by `overflow: hidden`).

## Scene map

| # | Scene | Time | Root file | Copy (final) | Motion (GSAP, paused timeline `s-*`) |
| --- | --- | --- | --- | --- | --- |
| 1 | Hook | 0–2.5 | `compositions/hook.html` | ROB RUN CHEAT · **$21** · ONCE. · Not ~~$30 a month.~~ · LIFETIME LICENSE · ONE PC | `$21` scale-settle 1.06→1; ONCE blur-in; sub line slides; badge pops 0.42 s |
| 2 | Tension | 2.5–7.5 | `compositions/tension.html` | A (red): $30/mo · median of 27 providers · range $12–$40 per month → B (dark): RENTING IT FOR A YEAR · $360 / A YEAR. · 12 months × $30. · card "RobRun Enhancer — $21 once. No renewal." | `$30` slam, then at +2.5 s hard cut to B: `$360` slam, card pops 0.32 s, 12-cell meter fills in accent red |
| 3 | Reveal | 7.5–10 | `compositions/reveal.html` | ROBRUN ENHANCER · EXTERNAL OVERLAY · v1.3.3 · See everything. / Hit everything. | Overlay visuals render slides in from the right; logo pop; two lines land 0.22 s / 0.32 s |
| 4 | Proof | 10–20 | `compositions/proof.html` | 01 VISUALS · ESP — See everyone. Boxes, skeletons, names, distance. / 02 AIM ASSIST — Lock on. Enemy-role targeting. Hard lock. / 03 WORLD INTEL — Loot & radar. Items, keycards, drops, 2D radar. / 04 REAL OVERLAY MENU — Make it yours. Accent presets, glass, hotkeys. | 4 beats × 2.5 s. Each swaps a `.pf-beat` with `autoAlpha`, zooms its real render 1.24→1 from a chosen origin, and lands kicker/head/desc within 0.14–0.2 s |
| 5 | Offer | 20–25 | `compositions/offer.html` | A (violet, 2.5 s): NO SUBSCRIPTION. EVER. · **$21** · ONCE. LIFETIME. · ONE PC · OFFLINE RR1. LICENSE → B (dark, 2.5 s): CRYPTO CHECKOUT · NO CARD · Crypto in. License out. · USDT/USDC/BNB (BEP20) + BTC · Pay on-chain. No account. / License + download in one page. / Verified on-chain. | Price slams in, chips pop; hard cut at 22.5 s to the coin panel; coins land 0.24 s each, three flow lines at 2.86 / 2.92 / 2.98 s |
| 6 | Trust | 25–27.5 | `compositions/trust.html` | NO HYPE · **NO FAKE UNDETECTED.** · Published SHA-256 hashes · Honest about EAC risk · No account · no loader | Two headings blur-in, three checklist rows slide 0.24/0.34/0.44 s, logo seal + dashed orbit pop |
| 7 | Endcard | 27.5–30 | `compositions/endcard.html` | ROBRUN ENHANCER · `robrun-enhancer.vercel.app` · Try the live menu **free** · Lifetime license: $21. · USDT · USDC · BNB · BTC | Logo pop, URL pill pops 0.1 s, cta1/coins/cta2 land 0.24/0.32/0.38 s (closing line stays 2.1 s) |

The root `index.html` only sequences the seven clips (`data-composition-src`, `data-start`,
`data-duration`) and the audio lanes. Every scene registers one paused timeline in
`window.__timelines['s-…']`; the root timeline is paused and seeked to 0.

## Audio map (root `index.html`)

| Lane | Track index | Cues |
| --- | --- | --- |
| Music | 20 | `assets/audio/track.mp3` 0–30 s, volume 0.55, fade-in 0.03 s, fade-out 0.7 s |
| Impacts | 21 | `impact-bass-1` at 0.03 / 7.5 / 20, `impact-bass-2` at 27.5 |
| Whooshes | 22 | `whoosh` / `whoosh-short` at scene and beat cuts: 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 22.5, 25 |
| Pops | 23 | `pop` on key landings: 0.42, 5.32, 7.72, 10.12, 12.62, 15.12, 17.62, 20.16, 25.24 |
| Clicks | 24 | `click` at 18.72 (menu beat), 22.9 (crypto panel), 27.64 (URL pill) |
| Chime | 25 | `chime` 27.86–29.96, volume 0.38, fade-out 0.5 s |

Music: **"Drift Phonk Beat By JH" by Johnnie_Holiday** (Freesound 704714, CC BY 4.0,
`https://freesound.org/people/Johnnie_Holiday/sounds/704714`). Original 51.3 s, 96.1 BPM, was
−6.5 LUFS and clipping; trimmed to 10.03–40.03 s and normalised with
`loudnorm=I=-14:TP=-1.5:LRA=7` to a 30.000 s bed. Credit is required on every upload (see
`marketing/README.md` → Credits). SFX credits are in `assets/audio/sfx/CREDITS.md`.

## Assets

- `assets/img/overlay-visuals.webp`, `overlay-aim.webp`, `overlay-world.webp`, `overlay-colors.webp`,
  `overlay-settings.webp` — renders of the shipped overlay menu from `site/assets/img/` (real UI, not
  gameplay; no in-game footage is used or implied).
- `assets/img/logo.svg`, `assets/img/og.png` — site brand assets.
- `assets/fonts/` — OFL fonts copied from the site.
- `assets/audio/` — music bed + vendored CC0/CC-BY SFX from `media-use/audio/assets/sfx`.

## Files

```
index.html              root timeline + audio lanes
compositions/*.html     7 scenes (template + CSS + GSAP timeline)
assets/                 img, fonts, audio (track.mp3 + sfx/)
meta.json, hyperframes.json, package.json
STORYLINES.md, SPEC.md, REVIEW.md
```

`.hyperframes/` (checks, snapshots, caches) and `renders/` are generated and gitignored.

## Re-check and re-render

Run from this folder with the HyperFrames launcher (pin 0.10.81; see `AGENTS.md`):

```bash
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" check
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" snapshot --review
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" render --quality delivery --fps 30 -o ../../renders/robrun-enhancer-short-1080x1920.mp4
```

Equivalent with the pinned npm CLI: `npx --yes hyperframes@0.10.81 check` / `render`.

## Editing rules

- Keep every text block inside the safe box (`left: 120px`, width ≤ 660 px, top ≥ 300 px, bottom ≤ 1248 px).
  Do not put copy on the right half unless it is above y = 840 and stays inside x ≤ 888.
- Minimum on-screen text: 28 px; body copy 34–36 px; headlines 84 px (Russo One) where space allows.
- Never invent claims: no "undetected", no fake reviews/order counts, no "9 themes", no "3 confirmations
  for every coin" (BSC is 3, BTC is 1), no gameplay footage we do not have.
- All text must be readable for at least `0.5 s + 0.3 s × words`; keep closing lines visible ≥ 2 s.
- Do not tween `.clip` roots; animate inner elements. Scene switches use `tl.set(..., {autoAlpha})`.
