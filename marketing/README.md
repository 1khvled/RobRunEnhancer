# Marketing assets — RobRun Enhancer

Everything needed to launch the **$21 once** crypto-checkout site organically: two finished
HyperFrames videos (source + rendered MP4), thumbnails, the full plan and the upload copy.

**Read [docs/MARKETING.md](../docs/MARKETING.md) first** — market snapshot (226k concurrent players,
881k-member Discord, competitor pricing), where the users are, 7/30-day calendars, cold-outreach
scripts, KPIs and compliance rules.

> **Status (2026-12-29):** videos rendered and verified locally; **not uploaded**. The live site is
> still the old deployment (checkout returns 503) until the real BEP20 wallet address is supplied and
> `tools/deploy-site.ps1` runs. **Deploy before publishing any video** — every video ends on
> `robrun-enhancer.vercel.app`.

---

## Rendered files (`renders/`)

| File | What it is | Verified |
| --- | --- | --- |
| `robrun-enhancer-short-1080x1920.mp4` | 30 s vertical master for YouTube Shorts / TikTok / Reels | 1080×1920, 30 fps, 30.000 s, 6,899,272 B (6.58 MB), H.264 yuv420p + AAC 48 kHz stereo; −13.3 LUFS integrated, −1.4 dBTP, 0 clipping |
| `robrun-enhancer-promo-1920x1080.mp4` | 30 s landscape master for YouTube / site / X / creator B-roll | 1920×1080, 30 fps, 30.000 s, 8,209,430 B (7.83 MB), H.264 yuv420p + AAC 48 kHz stereo; −13.3 LUFS integrated, −1.4 dBTP, 0 clipping |
| `poster-short-1080x1920.jpg`, `poster-promo-1920x1080.jpg` | Thumbnails (frame at 1.25 s) | JPEG |
| `contact-short.jpg`, `contact-promo.jpg` | 6-frame preview strips from the encoded MP4s | JPEG |

Both videos: **music + SFX + on-screen English copy, no voiceover, no gameplay footage** (the proof
beats are renders of the real overlay menu). Audio measured with `hyperframes audio` and ffprobe;
**not auditioned by ear** — listen once before uploading.

The videos share the storyline **"The receipt"** (`$30/mo × 12 = $360` vs `$21 once`). Two alternate
storylines are written up in `videos/short-21-once/STORYLINES.md`.

---

## Folder layout

```
marketing/
  README.md                  this file
  renders/                   final MP4s, posters, contact strips (committed)
  videos/
    short-21-once/           vertical 1080×1920 — HyperFrames project + STORYLINES.md, SPEC.md, REVIEW.md
    promo-landscape/         landscape 1920×1080 — HyperFrames project + STORYLINES.md, SPEC.md, REVIEW.md
```

Each video project is self-contained (HyperFrames 0.10.81, local fonts, images, music, SFX) and
ignores `.hyperframes/` (generated checks/snapshots) and `renders/` via its own `.gitignore`.

---

## Re-check and re-render

From the project folder (replace the path for the other project):

```bash
cd marketing/videos/short-21-once

# 1. Gate: lint + runtime + layout + motion + contrast + craft + audio (must be ok:true)
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" check

# 2. Look at frames before rendering (review beat sheet + seams + phone sheet)
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" snapshot --review

# 3. Optional studio preview (agent-safe background, no browser)
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" preview --background --no-open
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" preview --stop

# 4. Render the delivery master
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" render --quality delivery --fps 30 \
  -o ../../renders/robrun-enhancer-short-1080x1920.mp4

# 5. Verify
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json ../../renders/robrun-enhancer-short-1080x1920.mp4
node "C:/Users/Abdelli/.agents/skills/hyperframes/scripts/plugin-cli.mjs" audio ../../renders/robrun-enhancer-short-1080x1920.mp4 --json
```

For `promo-landscape`, swap the output name to `robrun-enhancer-promo-1920x1080.mp4`.

Notes

- The check report JSON is saved under `.hyperframes/artifacts/checks/<uuid>.json` in the project.
  On PowerShell, do not parse stdout for it (stderr/log noise mixes in) — read the saved JSON.
- Last recorded results: short `e14fae94-ae5a-4a5c-89a3-623b1f501114.json` — **ok, 0 errors, 0
  warnings** across all suites (22 contrast elements); promo `d39e4e1f-4114-445d-8e84-5f37559a4964.json`
  — **ok, 0 errors, 0 warnings** (24 contrast elements). Details in each `REVIEW.md`.
- After rendering, delete the project's `.hyperframes/` folder (cache and artifacts, can be hundreds
  of MB) and make sure no `preview` process or headless Chrome is left running.
- Editing rules (safe zones, minimum text size, allowed claims) are in each project's `SPEC.md`.

---

## Upload kit

**Vertical master → YouTube Shorts, TikTok, Instagram Reels**

- **Title:** `$21 once vs $30 a month — ROB RUN overlay`
- **Caption / description:**

  ```text
  ROB RUN cheat market: median ~$30/month (27 providers, range $12–$40) = $360/year.
  RobRun Enhancer Full Access: $21 once, lifetime, one PC. External overlay — ESP, aim assist,
  world intel, real menu you can try free in your browser.
  Crypto only (USDT / USDC / BNB on BEP20, or BTC). No account, no subscription.
  No fake "undetected" claims: ROB RUN runs Easy Anti-Cheat — read the risks and the published
  SHA-256 on the site before buying. Supported build: 27672270.
  Try the live menu free: https://robrun-enhancer.vercel.app/demo.html
  Price comparison: https://robrun-enhancer.vercel.app/compare.html
  Music: "Drift Phonk Beat By JH" by Johnnie_Holiday — https://freesound.org/people/Johnnie_Holiday/sounds/704714 (CC BY 4.0)
  ```

- **Hashtags:** `#robrun #robruncheat #robrunenhancer #gaming #pcgaming`

**Landscape master → YouTube (unlisted until deploy, then public), site hero, X**

- **Title:** `ROB RUN external overlay — $21 once, no subscription (real menu, no fake "undetected")`
- **Description:** same body as above, plus chapters:
  `0:00 $30/month vs $21 once · 0:07 What it is · 0:10 ESP, aim assist, world intel, menu · 0:20 Price and crypto checkout · 0:25 Risk and hashes · 0:27 Try the menu + price`
- **Pinned comment (both):** `Live menu demo (free, no signup): https://robrun-enhancer.vercel.app/demo.html — $21 once ignores the renewal trap; EAC risk explained on the site.`

Copy-paste descriptions, hook variants, creator brief and DM templates live in
[docs/MARKETING.md](../docs/MARKETING.md) §7–§8.

---

## Pre-publish checklist

- [ ] Site deployed with the real wallet; `/api/status` and a real on-chain test order confirmed
- [ ] `demo.html` and `compare.html` load on the live domain
- [ ] Both MP4s auditioned with headphones (music vs SFX balance)
- [ ] **Music credit present** in every description (CC BY 4.0 requires attribution)
- [ ] No "undetected" / "no ban" wording in title, description, thumbnail or replies
- [ ] Brand accounts only (never the personal Facebook account "Khaled Abdelli")
- [ ] Uploaded as Shorts (vertical) and long-form (landscape); posters set as thumbnails where supported

---

## Credits and licences

- **Music:** "Drift Phonk Beat By JH" by **Johnnie_Holiday** — Freesound sound 704714,
  <https://freesound.org/people/Johnnie_Holiday/sounds/704714>, licensed **CC BY 4.0**
  (<https://creativecommons.org/licenses/by/4.0/>). Edited: trimmed from the original 51.3 s to
  10.03–40.03 s, loudness-normalised (`loudnorm=I=-14:TP=-1.5:LRA=7`), 0.04 s fade-in / 0.8 s fade-out.
  Attribution is **required** wherever the videos are published.
- **SFX:** vendored from the local `media-use` pack — see `videos/*/assets/audio/sfx/CREDITS.md`.
- **Fonts:** Russo One and Chakra Petch (SIL Open Font License), copied from the site assets.
- **Images:** renders of the shipped RobRun Enhancer WebView2 menu + logo (`site/assets/img/`), made
  for this project.
- **Tooling:** HyperFrames CLI 0.10.81 (HTML + GSAP → MP4), FFmpeg/FFprobe.

---

## Not done yet

- Videos are **not uploaded** to any platform, and no outreach has been sent.
- No in-game gameplay footage (only menu renders) and no voiceover.
- No referral/coupon tracking (checkout is stateless) and no site analytics (privacy page promises
  none) — measurement plan is in `docs/MARKETING.md` §11.
