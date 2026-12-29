# Competition study — ROB RUN cheat market

Surveyed 2026-12-29 against public product pages and the community provider list on elitepvpers.
Purpose: position **RobRun Enhancer** honestly against what ROB RUN players can buy elsewhere,
publish the comparison on the site, and decide what to build next.

Sources (public pages, point-in-time; competitors change prices at will):

- Calamari — `calamari.lol/products/rob-run-external`
- Baam — `baam.solutions/shop/baam-robrun`
- GS23 Services — `gs23.com/store/product/437-rob-run-gs23/`
- GG Services — `ggservices.xyz/dma-chairs/robrun-external`
- Nexus Cheats (reseller: Ancient / Disconnect / Krush) — `nexuscheat.cc/shop/rob-run/`
- Divine — `divinegg.com/en/product/rob-run-external`
- elitepvpers — "Unofficial List of Legit / Scam Rob Run Cheats Providers" (27 providers, Nov 2026)
- Our own feature set — `vendor/RobRunExternal/resources/menu.html`, `site/features.html`

## Price landscape

| Provider | Cheapest pass | Weekly | Monthly | Lifetime / long |
| --- | --- | --- | --- | --- |
| **RobRun Enhancer** | **$21 one-time** | — | — (no subscription) | **$21 (never expires)** |
| Calamari | $4.99 / day | $17.99 / week | $34.99 | $119.99 lifetime |
| Baam | €5 / day | €10 / week | €20 | none (time pauses when build down — FairPass) |
| GS23 Services | €4.99 / day | €14.99 / week | €29.99 | €99.99 / year |
| GG Services | $6.99 / day | $14.99 / week | $28.99 | $119.99 lifetime |
| Nexus — Ancient | €3.39–3.99 / day | €14.99 / 7d | €29.99 / 30d | none |
| Nexus — Disconnect | €4.24–4.99 / day | €17.99 / 7d | €34.99 / 30d | €119.99 lifetime |
| Divine | $6 (lowest term) | — | not listed | not listed |
| elitepvpers list (27 providers) | — | — | median ≈ $30 (range $12–$40) | rare; DMA $16–30/mo, AI aimbot $60 first / $44 after |

Typical one-year cost of a subscription menu: **$240–$480** (median ≈ $360). Our one-time price is **$21**.
Cheapest lifetime found: **$119.99** (Calamari, GG Services, Nexus Disconnect) — 5.7× our price.
Payment methods: most take cards and/or crypto; GG Services adds 3.5% + $0.30 on cards; Nexus takes
card / Apple Pay / Google Pay / crypto. We are crypto-only (USDT, USDC, BNB on BEP20 + BTC), no card fees, no KYC.

## What competitors offer that we do not

| Gap | Where seen | Notes |
| --- | --- | --- |
| Silent aim | Calamari, Baam, GG Services, most elitepvpers menus | Redirects bullet paths; our aim assist moves the mouse, it does not rewrite shots |
| Skin changer / custom models | Calamari, Baam, GG Services | Client-side cosmetics; out of scope so far |
| Freecam, FOV zoom, skybox / fog / ambient / battle mode | Calamari, Baam, GG Services | Camera and world-effect tools |
| No-recoil / no-spread / instant reload / weapon automation | Baam, GS23, most menus | Weapon-level automation |
| Base / workbench / bodybag ESP | Calamari, GG Services | Deeper world ESP beyond our loot, containers, doors, drops, vehicles, radar |
| Lobby viewer / player list | Calamari, GG Services | Lobby intelligence screen |
| Per-role ESP settings | Calamari | Separate visuals per role |
| Card payments | Baam, GS23, GG Services, Nexus, Divine | Some with card surcharges |
| Daily passes | all of the above | Low-commitment trials |
| Live "status" page / Discord tickets | Divine, Baam, Nexus | Support and status communication |
| Reviews / testimonials | Divine, GS23 (55k+ orders claimed) | Social proof |
| Extras (spoofer, autofarm, autoloot, hit sounds, tracers, auto heal, auto plates) | Nexus, elitepvpers lists, Baam | Long feature lists |

## Where we beat them

1. **Price**: $21 once vs $20–$40/month (median ≈ $30) and $119.99+ lifetime. 17× cheaper than a year of a typical menu.
2. **No subscription machinery**: no account, no loader, no member panel, no expiry, no online key check. Offline `RR1.` license signed for one PC's Machine ID.
3. **Autonomous crypto checkout**: pay on-chain, the page watches BSC / Bitcoin and issues the license and installer download the moment the transfer confirms. No email delivery, no waiting for a seller, no manual confirmation.
4. **Honest security posture**: published release SHA-256, explained antivirus/SmartScreen warnings, no fake "undetected" badge. Competitors advertise "undetected" live status pages that nobody can back with certainty under Easy Anti-Cheat.
5. **Real product visibility**: live interactive demo of the shipped overlay menu in the browser (`demo.html`, iframe of the real `menu.html` with a mocked bridge), and every gallery image is rendered from the shipped UI — not a mock-up.
6. **Published price comparison with sources and open gaps** (`compare.html`): builds trust and targets "rob run cheat" comparison searches.
7. **Feature depth where it counts**: enemy-role auto targeting (cop↔robber), hard lock, sticky lock, 3D velocity prediction, tri-state LOS, triggerbot delay/radius, 10 joint groups, six color presets, tactical radar with world markers, per-rarity loot filters — competitive with the ESP/aim core of any menu here.

## What shipped on the site (this pass)

- `site/compare.html` — full comparison page: $21 vs market stats, cost-over-time table, head-to-head table including rows we lose, "where others go further" list, provider price survey, comparison FAQ + `FAQPage` JSON-LD.
- `site/demo.html` + `site/menu-demo.html` — live interactive preview of the real overlay menu (mock `chrome.webview` bridge, local-only changes, reset button, noindex on the raw frame).
- `site/index.html` — new hero CTA "Try the live menu", live demo section (`#demo`), value/comparison section (`#value`) with market stats, keyword title/description, `SoftwareApplication` + `FAQPage` JSON-LD.
- `site/pricing.html` — "$21 once vs $20–$40 a month" callout linking comparison and demo, keyword title/description, `Product` JSON-LD.
- Navigation "Compare" link + footer "Live demo" / "Compare prices" site-wide; `sitemap.xml`; `robots.txt` sitemap line; keyword titles/descriptions on features, faq, setup.
- CSS for value stats, comparison table highlights, demo shell (body text ≥ 14 px, metadata ≥ 12 px).

## Positioning

- **Core pitch**: "$21 once. Not $30 a month." — lowest-risk way to get the essential ROB RUN ESP + aim assist + radar suite.
- **Who we are for**: players who want the core visual/aim toolkit and hate subscriptions, accounts and loaders.
- **Who we are not for**: players who need silent aim, skin changers, freecam/weather tools or weapon automation every month — say so plainly on `compare.html` and let them buy a $30/month menu.
- **Trust rule**: never invent reviews, order counts, "undetected" guarantees or fake live status. Keep claims verifiable (hashes, shipped-UI screenshots, working live demo).

## Deliberate non-goals / decisions

- No fake "undetected" badge or live status page until there is real evidence to show; under Easy Anti-Cheat no third party can promise safety.
- No fabricated testimonials or order counts.
- Card checkout stays out until a processor is actually approved; crypto remains the only payment path.

## Roadmap candidates (not built)

Ranked by what the market study suggests would close real gaps:

1. Per-role ESP visibility and a compact lobby/player list panel (menu-only, no extra driver work if the roster is already read).
2. Base / workbench / container markers beyond current containers/doors (needs offsets for those entities).
3. No-recoil / no-spread research if it can be done without kernel-side input injection.
4. Optional public status note driven by the supported build number (honest "supported build: 27672270", not an "undetected" light).
5. Real Discord/support channel and user-submitted reviews once there are actual customers to quote.

## Maintenance

- Re-check competitor prices and features quarterly (next: 2027-03). Update `site/compare.html`, this file and `docs/STATUS.md` together.
- Whenever we add a feature that closes a gap above, move the row from "where others go further" to the positive comparison on `site/compare.html` and `site/features.html`.
