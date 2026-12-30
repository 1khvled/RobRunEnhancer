# Marketing plan — RobRun Enhancer

Written 2026-12-29. Scope: organic launch of the **$21 one-time** external overlay
(`https://robrun-enhancer.vercel.app`) — where ROB RUN players actually are, what to post,
how to reach creators and communities, and how to measure it without lying about anything.

Companion files:

- [marketing/README.md](../marketing/README.md) — rendered videos, sources, credits, upload kit
- [marketing/videos/short-21-once/SPEC.md](../marketing/videos/short-21-once/SPEC.md) — 1080×1920, 30 s
- [marketing/videos/promo-landscape/SPEC.md](../marketing/videos/promo-landscape/SPEC.md) — 1920×1080, 30 s
- [docs/COMPETITION.md](COMPETITION.md) — sourced competitor prices and feature gaps
- [docs/STATUS.md](STATUS.md) — deployment state

---

## 0. Read this first — what is blocked

| Blocker | Effect | Owner action |
| --- | --- | --- |
| **Real BEP20 wallet address (+ BTC if kept) not supplied** | The site cannot be deployed with crypto checkout; the live deployment (`dpl_2FzV12gJi7QLH7SWvwgJjJhja2Cs`) still serves the old Paddle-era checkout and returns **503 `checkout_not_enabled`** | Send the `0x…` wallet address → set it in `server/api/_crypto.js` / `secrets/deploy.env` + Vercel env → run `tools/deploy-site.ps1` → verify `/api/status` and `/api/checkout` |
| **No in-game footage** | Videos show real overlay **menu renders** only; no gameplay proof clip exists yet | Optional: capture 10–20 s of real gameplay later and cut a second proof video |
| **Videos not uploaded** | Renders exist locally in `marketing/renders/` | Upload after the site is live so every CTA lands on a working checkout |
| **No voiceover** | Videos are music + SFX + on-screen copy (no TTS was available) | Optional: add a faceless voiceover later |
| **No analytics, no coupon codes** | `site/privacy.html` promises no trackers; checkout has no referral field | Measure with Vercel function logs + wallet credits + YouTube Studio; affiliate pay is manual for now |

**Rule: do not publish any link to the checkout until the deploy is live and one real test order
has been observed on-chain.** Point everything at the home page / `demo.html` in the meantime.

---

## 1. What we are selling (and the only claims allowed)

**One-liner:** *RobRun Enhancer — the $21 once ROB RUN external overlay. No subscription, no
account, no card: pay in crypto, get an offline license for one PC and the download on the same
page. Try the real menu free before paying.*

| Proof point | Where it is shown |
| --- | --- |
| **$21 one-time, lifetime, one Windows PC**, all future updates included, one licence per PC | `pricing.html`, `faq.html`, both videos |
| **Crypto checkout**: USDT, USDC or BNB on BEP20, or BTC. On-chain verification: 3 confirmations on BSC, 1 on Bitcoin. No account, no email, no payment processor | `checkout.html`, `faq.html`, both videos |
| **Offline `RR1.` license** bound to a Machine ID (ECDSA P-256), no loader, no online key check | `faq.html`, short + promo videos |
| **Real product visibility**: live browser demo of the shipped WebView2 menu (`demo.html`), real overlay renders, published release SHA-256 (`security.html`), antivirus/SmartScreen explanations | site pages + video proof beats |
| **Price context**: survey of **27 providers** on the elitepvpers list — median **≈ $30/month** (range **$12–$40**); a year = **$360**; cheapest lifetime found **$119.99** | `compare.html`, `docs/COMPETITION.md`, videos |
| **Honest risk**: ROB RUN runs Easy Anti-Cheat; kernel-assisted external readers + synthetic input can be flagged. **No "undetected" claim.** Supported build is **27754565** (static re-derivation; not live-verified yet); after a game patch wait for a matching release | `security.html`, `faq.html`, `compare.html` |

### Hard copy rules (non-negotiable)

1. **Never write or say "undetected", "100% safe", "no ban", "anti-cheat bypass"** — not in titles,
   thumbnails, descriptions, DMs, comments or server posts.
2. **No invented social proof**: no fake reviews, order counters, "trusted by N players", fake
   status pages, or "verified seller" badges we did not earn.
3. **No gameplay claims beyond what is true**: the videos show the real menu, not gameplay.
   Features we can name honestly: ESP boxes / skeletons / names / distance, loot & container ESP,
   radar, aim assist with enemy-role targeting + hard lock + velocity prediction, triggerbot,
   6 colour presets, acrylic glass, hotkeys. We do **not** have silent aim, skin changer, freecam or
   weapon automation — if asked, say so and link `compare.html`.
4. **Do not say "3 confirmations" as a blanket rule** — BSC is 3, Bitcoin is 1.
5. **Do not say "9 themes"** — there are **six colour presets**.
6. **Never touch the personal Facebook account "Khaled Abdelli"** — brand pages only (Ethan Cole
   `1264009986803820`, سوق اليوم The Market Today `1421089964411983`), and do not create a
   personal profile for this. Discord brand account + YouTube brand channel + X account are the
   intended identities.
7. **Disclose** affiliation anywhere we post ("maker of RobRun Enhancer").
8. **Read and obey each community's rules** (Discord servers, forums, subreddits). Where promotion
   is banned, do not post it — one ban costs more than a hundred impressions.

---

## 2. Market snapshot (observed 2026-12-29)

| Fact | Value | Source |
| --- | --- | --- |
| Game | **ROB RUN** — Steam app **4262460**, free-to-play, Windows, released **Nov 4, 2026**, developer/publisher **Kefir**, in-app purchases | Steam store page |
| Players in game (snapshot) | **226,009** | Steam `ISteamUserStats/GetNumberOfCurrentPlayers` |
| Recent reviews | **73,972** reviews in the last 30 days, **47% positive → "Mixed"** | Steam store page |
| Official Discord | **881,503 members**, **271,512 online** (snapshot), invite `discord.gg/robrun` → "Rob Run: Official Server" (guild `1497210763708993576`) | Discord invite API |
| Official socials | `x.com/ROBRUNGame`, `facebook.com/robrungame`, `instagram.com/robrungame`, `vk.ru/robrungame`, `t.me/robrungame` | steam page links |
| YouTube search "ROB RUN cheat ESP aimbot" | Results list uploads **hours old** (age markers 1 h, 2 h, 3 h, 6 h, 9 h, 10 h, 15 h) → creators publish continuously and search traffic is being answered daily | YouTube search snapshot |
| Cheat funnel sites seen in results | `wolfcheats.cc` (Wolfware: "Undetected Cheats. Instant Delivery.", claims 4.9/5 across 6,000+ reviews, live status, 24/7 Discord, blog) and `atlascheats.wtf` (separate key dashboard, "unlock a key", `VERIFIED` testimonials, Discord support) | public pages, same snapshot. Claims on those sites are **not** verified by us |
| Competitor pricing | 27 providers on the elitepvpers list — **median ≈ $30/month**, range **$12–$40**; yearly **$240–$480** (median ≈ **$360**); cheapest lifetime **$119.99** (Calamari, GG Services, Nexus Disconnect); most take cards/crypto | [docs/COMPETITION.md](COMPETITION.md) |
| Reddit / TikTok | Search requests were blocked (403 / CAPTCHA) at research time | untested channels — see §4 |

**What this means**

- **Demand is proven and huge.** A 226k-concurrent F2P game with an 881k-member Discord and a mixed
  recent review score means a large, frustrated, price-sensitive audience — the exact person who
  searches "rob run cheat" after a bad session.
- **Distribution is already happening on YouTube and via funnels.** Rivals publish hourly and run
  polished storefronts. We cannot out-spend them; we can out-price them (5.7× cheaper than the
  cheapest lifetime plan, 17× cheaper than a year at $30/month) and out-honest them (real demo,
  published hashes, no fake "undetected" badge).
- **The two objections are "is it a scam?" and "is it safe from EAC?"** Crypto-only payment worsens
  the first (no card = no chargeback) and nothing can remove the second. Content must answer both
  head-on: live demo, hashes, real renders, plain-spoken EAC risk, tiny price.
- **We start from zero audience.** No reviews, no order count, no status page. The live demo and
  the price are the only two trust levers that work without social proof — lead with them.

---

## 3. Who buys and what they need to hear

**Primary segment — the paying cheater:** plays ROB RUN on PC, already bought or considered a
$20–$40/month menu, hates renewals, wants ESP + aim assist + radar now. Hears about us on YouTube
search/Shorts, TikTok, a Discord server or a forum thread. Needs: "is it real?", "is it safe to
pay?", "is it worth $21?".

**Secondary segments**

- **The curious / cheap test:** saw a cheat video, hesitant to spend $30/month, would try a $21
  lifetime tool. Converts on the free live menu → price comparison → checkout.
- **Creators:** small ROB RUN YouTube/TikTok channels that need content and an offer to link. They
  want a free key, something ready to show, and a cut.
- **Resellers / community owners:** run cheat shops, "Rob Run" servers or trading groups and sell
  multiple menus. They want margin without building or supporting a product — and a product that
  needs **no loader, no account, no support load** is easy for them to resell.

---

## 4. Where the users are — ranked channels

Effort = hours/week. Cost in USD unless noted. *Expected* = honest, unproven estimate until measured.

| # | Channel | Effort | Cost | Why / how | Risks |
| --- | --- | --- | --- | --- | --- |
| 1 | **YouTube Shorts + search-led uploads** (own channel) | 3–5 h/wk | **$0** | Rival uploads answer "ROB RUN cheat" queries **within hours**; we already have a 30 s vertical master and a 16:9 master. Upload the short as a Short, the promo as a video; repeat weekly with new hooks (see §7) | YouTube may age-restrict/monetization-limit cheat content; no ads planned; avoid banned words in titles |
| 2 | **TikTok + Instagram Reels cross-post** | 1 h/wk | **$0** | Same 9:16 file, zero extra production; #robrun #robruncheat #gaming #fyp; post as brand account | Platform guidelines may suppress/remove cheat-promo content; keep copy factual, no "undetected" |
| 3 | **Creator outreach (cold DMs)** | 3–4 h/wk | **$10–15/video or $5/sale** | ROB RUN videos are uploaded daily by small channels. Offer a free lifetime key + the ready 30 s clip + flat fee or per-sale bonus. This borrows existing audiences instead of waiting for SEO | Reply rates start low (assume 5–15%); never spam the same creator twice a day; track in a sheet |
| 4 | **Cheat / gaming Discord servers** (not the official game server) | 2 h/wk | **$0** | Many ROB RUN channels run own servers; small cheat-community & region servers exist. Open our own support server too (announcements only, no order data). Be a member, give real answers where rules allow, only post promo in promo channels | **Do not advertise in the official ROB RUN Discord** (881k) — game servers ban cheat promo, expect a ban; follow each server's rules |
| 5 | **Forums: elitepvpers, MPGH, OwnedCore, exotic forums** | 2 h/wk | **$0–$30** (seller upgrades optional) | elitepvpers is where the 27-provider list lives and where buyers compare "legit or scam" lists. A clean thread with demo, price, hashes, screenshots and support answers is high-intent traffic | New accounts get restricted; read rules on advertising; build post history first; expect vetting questions |
| 6 | **Google long-tail SEO** | 2 h once, then passive | **$0** | `compare.html`, `demo.html`, `features.html`, `security.html`, `faq.html` already target "ROB RUN cheat price / ESP / undetected risk". Add Search Console, submit `sitemap.xml`, keep titles keyword-first (already done in the last pass). Write 3–4 future articles if needed (see §14) | Slow (weeks–months); new domain takes time |
| 7 | **Reseller / storefront partnerships** | 1 h/wk | **$5/order** | Shops like the funnel sites already sell multiple games; pitch RobRun as a zero-support, zero-loader product they can list at $21 (or bundle). No accounts or loaders means nothing for them to support | No referral/coupon system yet → track manually by time/name; only work with honest shops (we cannot control their claims) |
| 8 | **Reddit** | 1 h/wk | **$0** | Untested: search was blocked. Use Reddit search to find ROB RUN threads and any sub whose rules allow tool promotion; answer questions honestly with disclosure. Avoid links unless allowed | Sub rules often ban cheat promotion; a ban is permanent per sub; low priority until verified |
| 9 | **X / Twitter** (`x.com` brand account) | 0.5 h/wk | **$0** | Post the 30 s clip + a screenshot + one number ("$21 once vs $360/yr median"). Follow ROB RUN creators and reply helpfully | Small reach for now; brand account only |
| 10 | **Paid ads** | — | — | **Do not start yet**: no card processing, ad platforms restrict cheat software, no landing conversion data | Revisit only after 20+ organic orders |

**Channel priority for the first two weeks:** YouTube Shorts + TikTok cross-post + creator DMs.
Everything else is support.

---

## 5. Funnel and conversion assets

```
Short / video / DM / forum thread
        │
        ▼
robrun-enhancer.vercel.app  (index.html: hero "$21 once. Not $30 a month." + live demo section)
        │  ──► demo.html      try the real overlay menu, free, no signup   ← the #1 trust step
        │  ──► compare.html   $21 vs 27 providers, open gaps, FAQ          ← the #2 trust step
        │  ──► security.html  hashes + honest EAC risk
        ▼
pricing.html → checkout.html?plan=full
        │   enter Machine ID (machine-id.ps1 helper) → pick USDT / USDC / BNB (BEP20) or BTC
        │   send exact amount within 30 min → page polls chain
        ▼
confirmed (3 conf. BSC / 1 conf. BTC) → RR1. license signed for that Machine ID + download unlocked
        │
        ▼
success.html?order=…  (receipt / re-download later)  → setup → F1 menu
```

**What is already built for conversion**

- Hero price contradiction, live-menu CTA, comparison section and sourced stats on the home page.
- Interactive real menu demo (no mock screenshots) — the strongest asset we have.
- `compare.html` with sourced prices and the rows where we lose (silent aim, cosmetics, daily passes).
- `security.html` with the exact SHA-256 and plain EAC/antivirus explanations.
- `faq.html` covering Machine ID, confirmations, refunds, updates, one-PC rule.
- `checkout.html` crypto flow with QR, 30-minute payment window, automatic unlock, order link receipt.
- **Videos** — `marketing/renders/robrun-enhancer-short-1080x1920.mp4` (Shorts/TikTok/Reels) and
  `marketing/renders/robrun-enhancer-promo-1920x1080.mp4` (YouTube/site/creator B-roll).

**Gaps to fix when traffic starts (>50 visits/day)**

1. **Attribution**: no analytics/coupons. Add a lightweight first-party page counter or Vercel Web
   Analytics only if `privacy.html` is updated to match; add a "how did you find us?" optional line in
   the checkout success page; keep a wallet ledger (date, amount, coin, tx) and count orders = receipts.
2. **Referral tracking for creators**: either a manual "tell the creator code" honour system first,
   or add an optional `?ref=` field stored in the order token later.
3. **Real reviews**: collect screenshots/quotes only from **real paid buyers** who consent; never
   fabricate. Until then, keep saying "no reviews yet — try the free menu".
4. **Optional status note**: "supported build: 27754565" on the site — honest, not an "undetected" light.

---

## 6. Pricing and promo budget

- **Price: $21 once** — no discounts planned for launch. A discount on a $21 lifetime product
  signals low value and undercuts the "cheaper than one month of a $30 menu" story.
- **Creator offer (recommended):** free Full Access licence key for the creator's own PC (never a
  public key), the rendered 30 s clip as B-roll, plus **$15 flat per published video** that mentions
  the site and uses our link, **or $5 per paid order** attributable to them (manual, buyer mentions
  the creator's name in a DM/receipt). Pick one per creator, cap launch budget at **$150–$300** total.
- **Reseller offer:** $5 per order from their audience, paid weekly on proof (tx/order link), or
  they set their own bundle price; we do not white-label (no order DB to reconcile for it).
- **Friends page** (`friends.html`, unlisted): direct URL only for personal friends — never posted
  publicly, never in outreach.
- **Refunds:** digital sale, final once downloaded; if our product is broken, support fixes or makes
  it right (already on `refunds.html`). Do not promise refunds we do not give.

---

## 7. Content engine

**Master assets (created):**

- `marketing/renders/robrun-enhancer-short-1080x1920.mp4` — 30 s, 1080×1920, "The receipt"
- `marketing/renders/robrun-enhancer-promo-1920x1080.mp4` — 30 s, 1920×1080, same story re-composed
- `marketing/renders/poster-short-1080x1920.jpg`, `poster-promo-1920x1080.jpg` — thumbnails
- `marketing/renders/contact-short.jpg`, `contact-promo.jpg` — 6-frame preview strips
- Source projects: `marketing/videos/short-21-once/`, `marketing/videos/promo-landscape/`

**Upload copy — Shorts/TikTok/Reels (vertical master)**

- Title: `$21 once vs $30 a month — ROB RUN overlay`
- Description:
  ```text
  ROB RUN cheat market: median ~$30/month (27 providers, range $12–$40) = $360/year.
  RobRun Enhancer Full Access: $21 once, lifetime, one PC. External overlay — ESP, aim assist,
  world intel, real menu you can try free in your browser.
  Crypto only (USDT / USDC / BNB on BEP20, or BTC). No account, no subscription.
  No fake "undetected" claims: ROB RUN runs Easy Anti-Cheat — read the risks and the published
  SHA-256 on the site before buying. Supported build: 27754565 (update is static-only until live-tested).
  Try the live menu free: https://robrun-enhancer.vercel.app/demo.html
  Price comparison: https://robrun-enhancer.vercel.app/compare.html
  Music: "Drift Phonk Beat By JH" by Johnnie_Holiday — https://freesound.org/people/Johnnie_Holiday/sounds/704714 (CC BY 4.0)
  ```
- Hashtags: `#robrun #robruncheat #robrunenhancer #gaming #pcgaming #shorts`

**Upload copy — YouTube long-form / unlisted (16:9 master)**

- Title: `ROB RUN external overlay — $21 once, no subscription (real menu, no fake "undetected")`
- Description: same body as above; add chapters:
  `0:00 $30/month vs $21 once`, `0:07 What it is`, `0:10 ESP, aim assist, world intel, menu`,
  `0:20 Price and crypto checkout`, `0:25 Risk and hashes`, `0:27 Try the menu + price`.
- Visibility: **unlisted** until the site is live, then public.

**10 hooks / variants to post over the first month** (re-cut 15 s from the same scenes; no new
footage needed):

1. The receipt ($21 once vs $360/yr) — the master cut.
2. "$30 a month × 12 = $360. Or $21 once." (tension scenes only)
3. "The ROB RUN cheat market, by the numbers" (27 providers, median $30, range $12–$40 — comparison page as the star).
4. "What the $21 actually looks like" (proof beats only — ESP → aim → world → menu).
5. "Real menu, no gameplay, no fake 'undetected'" (trust scene + live demo mention).
6. "You can try the menu free before paying" (endcard + demo screen capture of `demo.html`).
7. "No account. No loader. No subscription." (offer scene + setup page).
8. "Why we don't say 'undetected'" (talking-point text video; screenshot of compare FAQ; risk honest).
9. "Crypto checkout in 30 seconds" (coins → checkout flow → license, using real page capture when live).
10. "One PC. Offline license. $21." (license scene; explain Machine ID + offline activation).

**Cadence:** 2 Shorts/week (cross-posted to TikTok + Reels) for 4 weeks = 8 posts; 1 creator DM
batch (10–15 creators) twice a week; 1 forum/community post/week where rules allow. Keep a tracker
spreadsheet: date, channel, URL, views at 24 h / 7 d, profile clicks, DMs, orders mentioned.

---

## 8. Cold outreach kit

Use the brand identity (YouTube channel named **RobRun Enhancer**, X @ handle chosen at signup).
Never DM from the personal Facebook account. Send from YouTube/TikTok DM or email; personalize
the first line with something real from their video. Keep it short; no attachments unless asked.

### 8.1 Creator DM — YouTube / TikTok (first contact)

> Subject / first line: saw your ROB RUN video from [time/date]
>
> Hey [name] — I build **RobRun Enhancer**, a new ROB RUN external overlay (ESP + aim assist +
> radar + menu). It's $21 once, one PC, no subscription, crypto checkout only.
>
> I'm not here to ask for a shoutout for free stuff in return: I'll send you a **free lifetime
> license** to try on your own PC (never share the key), plus a ready-made **30 s vertical clip**
> you can post as-is if you like it. If you publish a video that links the site, I pay **$15 flat**,
> or **$5 per sale** — whichever you prefer.
>
> I'm being straight about one thing: ROB RUN runs Easy Anti-Cheat and I do **not** claim
> "undetected". What I do claim is real: the $21 price, the offline license, published SHA-256
> hashes, and a live browser demo of the actual menu you can open right now:
> https://robrun-enhancer.vercel.app/demo.html
>
> Want me to send the key and the clip? — [name], RobRun Enhancer (affiliated — my product)

### 8.2 Follow-up (after 3–4 days, once only)

> Hey [name] — following up once on the free lifetime key + 30 s clip for RobRun Enhancer
> ($21 once, no subscription). If it's not for your channel, no problem — just say stop and I
> won't message again. Quick link to the menu demo if you want to poke at it first:
> https://robrun-enhancer.vercel.app/demo.html

### 8.3 Community owner / Discord admin / small cheat shop (partner pitch)

> Hey [name] — I make **RobRun Enhancer**, a $21 one-time ROB RUN external overlay. It's
> **crypto-only, no accounts, no loader, no online key check**: buyers pay on-chain, get an offline
> license, download instantly. Zero support tickets for you.
>
> For [server/shop name] I'd offer **$5 per paid order** from your audience (paid weekly on proof),
> plus a free key for you to verify. Happy to be listed alongside other tools or bundled — you keep
> your own pricing. If you want to see what buyers get, the actual menu runs in the browser:
> https://robrun-enhancer.vercel.app/demo.html
>
> Not asking to post anywhere that bans promo — if promo isn't allowed, tell me where it is and
> I'll stick to it.

### 8.4 Forum / community thread (elitepvpers, MPGH, OwnedCore, etc. — only where rules allow)

> **Title:** RobRun Enhancer — $21 once ROB RUN external overlay (ESP, aim assist, radar) — no
> subscription, crypto checkout
>
> **Body:** I'm the developer. ROB RUN cheat menus cost a median ~$30/month across the 27 providers
> on the elitepvpers list ($12–$40 range); this is one-time **$21**, one Windows PC, lifetime, all
> updates included. What's inside: ESP (boxes, skeletons, names, distance, weapons, armour), loot /
> container / door / vehicle ESP with rarity filters, 2D radar, aim assist (enemy-role targeting,
> hard lock, 3D velocity prediction, tri-state LOS), triggerbot, 6 colour presets, acrylic menu,
> rebindable hotkeys.
>
> Payment: USDT / USDC / BNB on BEP20, or BTC. On-chain verification (3 confirmations on BSC,
> 1 on Bitcoin) → offline `RR1.` license for your Machine ID + download, all on one page. No
> account, no loader, no email.
>
> Honest limits: we are **not** claiming undetected. ROB RUN runs EAC; a kernel-assisted external
> reader and synthetic input can be flagged — read `security.html` first. We also don't have silent
> aim, skin changers or freecam; the full comparison (including where competitors win) is public:
> https://robrun-enhancer.vercel.app/compare.html
>
> Try the real menu free (no signup): https://robrun-enhancer.vercel.app/demo.html
> Release v1.4.0 (build 27754565) SHA-256: `3b5e8361…70184759b0` — full hash on security page.
> Questions welcome in this thread; I answer everything.

### 8.5 Reply to "where do I get a ROB RUN cheat" posts (only where promo/help replies are allowed)

Keep it useful first, never a naked link: answer the question (prices to expect, subscription
traps, EAC risk) and disclose that you made RobRun Enhancer; link `compare.html` (source-backed)
before linking the checkout.

### 8.6 Creator brief (send with the free key and clip)

- **Say:** "$21 once, lifetime, one PC"; "no subscription, no account, no loader"; "pay in USDT,
  USDC, BNB (BEP20) or BTC"; "try the real menu free in the browser"; "EAC can ban, no one can
  promise undetected — hashes are published".
- **Do not say:** undetected, safe, no ban, 9 themes, "works after every patch", "3 confirmations"
  for BTC, or show gameplay you did not record with the product yourself.
- **Clip:** `robrun-enhancer-short-1080x1920.mp4` (30 s) — post as-is or cut at a scene boundary.
- **Link:** `https://robrun-enhancer.vercel.app/demo.html` (or home page) — until deploy, tell
  them to hold.

### 8.7 Objection-handling answers

| Objection | Answer (short) |
| --- | --- |
| "Is it undetected?" | "No one can promise that. ROB RUN runs EAC; a kernel-assisted reader and synthetic input can be flagged. We publish the SHA-256 and explain the risk instead of selling an 'undetected' badge." |
| "Only $21? What's the catch?" | "It's one PC, lifetime, crypto only, no card processor, no accounts or loaders to pay for. The same survey shows the cheapest lifetime elsewhere at $119.99 and subscriptions median ~$30/month." |
| "Crypto only?" | "Yes — USDT, USDC, BNB on BEP20 or BTC. Pay the exact amount shown; the page watches the chain (3 confirmations on BSC, 1 on Bitcoin) and unlocks the license + download." |
| "Will it work after the next patch?" | "v1.4.0 targets build 27754565 (static re-derivation — test it in a lobby first). If ROB RUN patches, wait for a matching release — all future updates are included in the one-time price." |
| "Can I share it with a friend?" | "One license = one Windows PC tied to a Machine ID. There's an unlisted friends page with a separate code — ask me directly, not for public posting." |
| "Is there silent aim / skin changer?" | "No. Honest feature list and side-by-side gaps are on `compare.html`." |

---

## 9. 7-day launch calendar (all dates relative to D0 = deploy live)

| Day | Action | Output |
| --- | --- | --- |
| **D-1** | Deploy site with real wallet (`tools/deploy-site.ps1`), verify `/api/status`, `/api/checkout` (order token), `demo.html`, `compare.html`, `sitemap.xml`; do one real $21 test order to yourself if possible (or lowest-cost coin) to confirm end-to-end license + download | Working checkout, proof screenshot of the flow |
| **D0** | Make both videos public/unlisted→public; upload vertical master to YouTube Shorts, TikTok, Reels; pin the demo link; set site as channel link | 1 short × 3 platforms, 1 long-form |
| **D1** | Build creator list from YouTube search "ROB RUN cheat", "ROB RUN esp", "ROB RUN aimbot" and TikTok results: 40 channels, last 30 days, note size/contact | Creator tracker (40 rows) |
| **D2** | Send first DM batch (15 creators) with personalized first line; attach nothing | 15 DMs sent |
| **D3** | Post on 1–2 forums where rules allow (elitepvpers thread + one more); create/open brand support Discord (announcements + FAQ channels, link to demo) | 2 threads, Discord live |
| **D4** | Second Short: "What the $21 actually looks like" (proof-only cut) — cross-post | 1 short × 3 |
| **D5** | Follow up on D2 non-answers once; send batch 2 (15 creators) | 15 new DMs + follow-ups |
| **D6** | Review numbers (views, DMs, demo traffic from Vercel logs, wallet credits); answer every forum reply; write down 3 lessons | Week-1 report |

---

## 10. 30-day calendar

| Week | Content (2 Shorts + cross-posts) | Outreach | Community / SEO |
| --- | --- | --- | --- |
| **W1** (D0–D6) | Master "$21 once"; proof-only "What $21 looks like" | Creator list 40; 30 DMs; 1 follow-up round | Launch threads; search-intent review |
| **W2** | "The market by the numbers" (27 providers / $360 yr); "Real menu, try it free" (demo screen capture) | Creators 31–60; 2 reseller/shop pitches; respond to creator replies with keys + clip | Support server FAQ filled; Reddit search (only where rules allow) |
| **W3** | "No undetected claims — here's why" (trust + hashes); "No account, no loader" (offer + setup) | Follow up with creators who posted; pay flat fees promptly; ask 2 friendly creators for a link in description | Compare/price SEO check (Search Console); update competitor prices if moved |
| **W4** | "Crypto checkout in 30 seconds"; "One PC, offline license" | Creator batch 31–60; 3 reseller pitches; collect real buyer quotes (consented) | Month report; plan next month from measured channel data; add privacy-safe analytics if blocked |

**30-day targets (first pass, unproven — replace with real numbers after 2 weeks):**

- 8 short videos published × 3 platforms; 2 long-form YouTube uploads.
- 60 creator DMs + 20 follow-ups → **5–10 replies**, **2–4 published creator videos** (or 1–2
  working relationships).
- 1–2 forum threads kept alive; 1 support Discord with a handful of real members.
- **100–1,000 video views** per platform total in month 1 (organic cold start; the hook average is
  unknown until posted).
- **5–25 paid orders** in month 1 if one creator with 10k+ views picks it up; 0–5 if only search
  traffic arrives. Revenue **$105–$525**. (Set expectations low: no audience exists today.)

---

## 11. KPIs and how to measure them (no trackers on site)

| Stage | Metric | Where to read it |
| --- | --- | --- |
| Content | uploads/week, views 24 h / 7 d, avg view duration, CTR, followers | YouTube Studio, TikTok Studio |
| Demand | search impressions for "rob run cheat", "rob run esp" etc. | Google Search Console |
| Site | requests to `/`, `/demo.html`, `/compare.html`, `/checkout.html`, and API hits on `/api/checkout`, `/api/license`, `/api/download` | Vercel deployment logs (raw, manual) |
| Orders | orders = confirmed on-chain payments / $21; coin mix; time to confirm | Wallet explorer + `success.html?order=…` reports |
| Outreach | DMs sent → replies → keys delivered → published videos → orders mentioned | tracker sheet |
| Community | Discord members, forum thread replies/views | Discord, forum |
| Trust | real buyer quotes collected, support issues opened/resolved | support inbox |

**Rule for reporting:** only quote numbers you can measure. Never display order counts, user
counts, view counts or reviews on the site unless they are real and current.

---

## 12. Compliance, risks and honesty

- **Easy Anti-Cheat**: any account using the tool can be banned. Say it plainly in every description
  and reply. Never promise safety; never market to kids.
- **YouTube/TikTok/Discord/platform rules**: cheat promotion can be age-restricted, demonetized or
  removed; advertising a cheat may violate the platform's terms and the game's terms. Use brand
  accounts only, expect takedowns, keep copies of all assets locally, do not buy ads.
- **No personal Facebook**: never post/browse/login as "Khaled Abdelli". Only brand pages
  (Ethan Cole / سوق اليوم) or the new brand identities used for RobRun Enhancer.
- **Refunds/support**: sales are final once downloaded (per `refunds.html`); answer support honestly
  and reissue keys for changed Machine IDs as the FAQ promises (need the order/tx proof).
- **Data**: the site collects nothing; order tokens live in the buyer's link. Do not start
  collecting emails or order databases without updating `privacy.html`.
- **Crypto**: prices are shown in USD-equivalent crypto amounts; do not give investment advice, no
  token/airdrop gimmicks. Wallet address is a deposit address only.
- **Legal/ToS of outreach**: read server/forum rules; no scraped-mass DMs, no bot spam; one
  follow-up max; honour "stop".

---

## 13. Open items / backlog (in order)

1. **Wallet + deploy** (blocker for everything) — BEP20 `0x…` address, optional BTC address →
   deploy → test a real order end-to-end → screenshots for the site/creators.
2. **Confirm the mix by ear** — audition both MP4s with headphones before upload; adjust
   music/SFX volumes in `index.html` if the SFX feel loud/quiet (`data-volume` lanes).
3. **Optional gameplay capture** — 10–20 s of real overlay-on-gameplay (if the user can record
   it) for a second proof video; never fake it.
4. **Affiliate tracking** — optional `?ref=` param or coupon-style box on checkout (requires
   contract change in stateless order token; small backend change).
5. **Privacy-compatible analytics** — only if `privacy.html` is updated truthfully.
6. **Search Console + sitemap submission**, verify rich results (JSON-LD already in pages).
7. **Collect real reviews** once ≥5 buyers consent; add a "supported build: 27754565" note.
8. **Re-check competitor prices quarterly** (next 2027-03) and update `compare.html` + the videos
   if the median moves.

---

## 14. Asset index

| File | What it is |
| --- | --- |
| `marketing/renders/robrun-enhancer-short-1080x1920.mp4` | 30 s vertical master (1080×1920, 30 fps, H.264/AAC) |
| `marketing/renders/robrun-enhancer-promo-1920x1080.mp4` | 30 s landscape master (1920×1080, 30 fps) |
| `marketing/renders/poster-short-1080x1920.jpg` / `poster-promo-1920x1080.jpg` | Thumbnails (frame at 1.25 s) |
| `marketing/renders/contact-short.jpg` / `contact-promo.jpg` | 6-frame preview strips from the final MP4s |
| `marketing/videos/short-21-once/` | HyperFrames source + STORYLINES / SPEC / REVIEW |
| `marketing/videos/promo-landscape/` | HyperFrames source + STORYLINES / SPEC / REVIEW |
| `marketing/README.md` | How to preview/re-render, upload kit, credits |
| `docs/COMPETITION.md` | Sourced market and price survey |
