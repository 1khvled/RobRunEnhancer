# RobRun Enhancer — sales website

Static, dependency-free multi-page site for selling RobRun Enhancer. Everything is plain HTML, CSS and JavaScript — no build step, no npm install, no framework.

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Landing page: hero, highlights, features overview, how it works, pricing, FAQ, CTA |
| `features.html` | Deep dive on ESP, aim assist, triggerbot, loot intel, radar, menu and reliability |
| `pricing.html` | Single $21 one-time Full Access plan, included-features table, buying FAQ |
| `setup.html` | Requirements, one-click install and launcher, controls, recommended settings, troubleshooting |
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
- **Price and name** — the pricing card, checkout summary and comparison table all read from `plans.full`, so the $21 one-time price is changed in one place.
- **Support links** — footer Discord and email buttons stay hidden until `discordUrl` / `supportEmail` are set.
- `config.js` is public. Never put API secrets, store API keys or license signing keys in it.

## Connect a store (going live checklist)

1. Create one product in your store — RobRun Enhancer Full Access, $21 one-time — and attach the release archive as the product file. Prefer a store that generates licence keys and emails the download link automatically (for example Gumroad, Lemon Squeezy or Payhip).
2. Copy the product's direct checkout URL into `checkout.full` in `assets/js/config.js`. The site passes no price to the store, so the store product price is the source of truth — keep it in sync with `plans.full`.
3. Set `supportEmail` (and optionally `discordUrl`).
4. Review `terms.html`, `refunds.html` and `privacy.html` and fill in your operator/contact details where needed. They are written as a practical starting point, not legal advice.
5. Add an Open Graph share image (`assets/img/og.png`, 1200×630) and link it in the `<head>` of each page if you want rich link previews.
6. Deploy **only the `site/` folder** as a static site. Keep the `RobRunEnhancer` code repository private.

## Deploying

The site is fully static, so any host works.

- **Vercel CLI** (already installed on this machine): open a terminal in `site/` and run `vercel --prod`. Choose the default static preset; no build command or output directory is needed.
- **Cloudflare Pages / Netlify** — drag-and-drop the `site/` folder or connect a separate public repo containing only the site files.
- **Any shared host / VPS** — upload the contents of `site/` to your web root.

Do not connect this private repository directly to a public host that would expose the source tree or the enhancer binaries. The release zip should only be attached to the store product, not committed to the website.

## Editing tips

- Shared header, footer and page titles are duplicated in each HTML file on purpose so the site works with JavaScript disabled. When changing navigation, update all pages.
- Styles live in `assets/css/style.css` with design tokens at the top (`:root`). Fonts are Russo One (headings) and Chakra Petch (body), loaded from Google Fonts.
- `assets/js/main.js` handles mobile navigation, scroll reveal (respects `prefers-reduced-motion`), config-driven links/prices and the checkout handoff.
- Text sizes follow a minimum 12 px metadata floor, 13 px chips/buttons and 14 px+ body/rows so the site stays readable on mobile.
