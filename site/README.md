# RobRun Enhancer — sales website

Static, dependency-free multi-page site for selling RobRun Enhancer. Everything is plain HTML, CSS and JavaScript — no build step, no npm install, no framework.

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Landing page: hero, highlights, features overview, how it works, pricing, FAQ, CTA |
| `features.html` | Deep dive on ESP, aim assist, triggerbot, loot intel, radar, menu and reliability |
| `pricing.html` | Single $21 one-time Full Access plan, included-features table, buying FAQ |
| `setup.html` | Requirements, one-click install and launcher, activation, controls, recommended settings, troubleshooting |
| `security.html` | Why SmartScreen/AV may warn, published SHA-256 hashes and VirusTotal links, false-positive steps, offline license explained honestly |
| `changelog.html` | Release notes per game build |
| `faq.html` | Full FAQ (basics, buying, compatibility, safety, technical) |
| `checkout.html` | Order summary + continue button that redirects to the configured store link |
| `terms.html`, `refunds.html`, `privacy.html` | Legal pages |
| `404.html` | Not-found page |

## Preview locally

From the `site/` folder:

```powershell
python -m http.server 8080
# open http://localhost:8080
```

Any static file server works. Opening `index.html` directly from disk also works, though relative `fetch` features are avoided on purpose.

## Configure `assets/js/config.js`

All product settings live in `assets/js/config.js`. Edit it and reload — no rebuild needed.

```js
window.ROBRUN_CONFIG = {
  brand: "RobRun Enhancer",
  gameBuild: "27672270",
  checkout: {
    full: ""        // direct checkout URL for Full Access ($21 one-time)
  },
  downloadUrl: "downloads/RobRunEnhancer-27672270-v1.3.0.zip", // zip + .sha256 copied in by tools/deploy-site.ps1
  discordUrl: "",   // shown in footer when non-empty
  supportEmail: "", // shown in footer and legal pages when non-empty
  plans: {
    full: {
      name: "Full Access",
      price: "$21",
      period: "one-time",
      tagline: "Pay once. Every feature, all updates, no subscription."
    }
  }
};
```

- **Checkout URL** — paste the direct product/checkout link for Full Access from your store (Gumroad, Lemon Squeezy, Payhip, Stripe Payment Link, etc.). While it is empty, `checkout.html` shows an "opening soon" notice and disables the button.
- **Download URL** — relative path to the release zip staged by `tools/deploy-site.ps1`. Every `data-link="downloadUrl"` button hides itself while the value is empty, and the script refuses to deploy if this value and the zip filename disagree.
- **Price and name** — the pricing card, checkout summary and comparison table all read from `plans.full`, so the $21 one-time price is changed in one place.
- **Support links** — footer Discord and email buttons stay hidden until `discordUrl` / `supportEmail` are set.
- `config.js` is public. Never put API secrets, store API keys or license signing keys in it.

## Connect a store (going live checklist)

1. Create one product in your store - RobRun Enhancer Full Access, $21 one-time - and attach the release archive as the product file (Gumroad, Lemon Squeezy, Payhip and similar stores can email the download link automatically). Licence keys are issued separately with `tools/license-keygen.ps1` for the buyer's Machine ID — the store does not need to generate keys.
2. Copy the product's direct checkout URL into `checkout.full` in `assets/js/config.js`. The site passes no price to the store, so the store product price is the source of truth — keep it in sync with `plans.full`.
3. Set `supportEmail` (and optionally `discordUrl`).
4. Review `terms.html`, `refunds.html` and `privacy.html` and fill in your operator/contact details where needed. They are written as a practical starting point, not legal advice.
5. Add an Open Graph share image (`assets/img/og.png`, 1200×630) and link it in the `<head>` of each page if you want rich link previews.
6. Deploy **only the `site/` folder** as a static site. Keep the `RobRunEnhancer` code repository private.

## Deploying

The site is fully static, so any host works.

- **Vercel CLI (this machine):** `tools/deploy-site.ps1` stages `site/` plus the current `release/*.zip` and `.sha256` into a temporary folder under `%TEMP%\opencode\`, runs `vercel deploy <stage> --prod --yes --project robrun-enhancer`, then deletes the staging folder. Hobby allows up to 100 MB of uploaded static source per deployment, so the zip stays out of git and is copied in only at deploy time. Set `downloadUrl` in `assets/js/config.js` to `downloads/<zip-name>` to expose the direct download link.
- **Cloudflare Pages / Netlify** — drag-and-drop the `site/` folder or connect a separate public repo containing only the site files.
- **Any shared host / VPS** — upload the contents of `site/` to your web root.

Do not connect this private repository directly to a public host that would expose the source tree or the enhancer binaries. The release zip is staged at deploy time (not committed to the private git repository) and served from `/downloads/` alongside its `.sha256` sidecar; check the published SHA-256 hashes on `security.html` before running it.

## Editing tips

- Shared header, footer and page titles are duplicated in each HTML file on purpose so the site works with JavaScript disabled. When changing navigation, update all pages.
- Styles live in `assets/css/style.css` with design tokens at the top (`:root`). Fonts are Russo One (headings) and Chakra Petch (body), loaded from Google Fonts.
- `assets/js/main.js` handles mobile navigation, scroll reveal (respects `prefers-reduced-motion`), config-driven links/prices and the checkout handoff.
- Text sizes follow a minimum 12 px metadata floor, 13 px chips/buttons and 14 px+ body/rows so the site stays readable on mobile.
