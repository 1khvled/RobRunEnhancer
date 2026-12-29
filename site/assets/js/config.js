/* RobRun Enhancer site configuration.
 * Edit the values below, save, and reload. No build step required.
 */
window.ROBRUN_CONFIG = {
  brand: "RobRun Enhancer",
  gameBuild: "27672270",
  // Checkout / store link for the one-time Full Access plan. Leave empty while
  // the store is being set up: checkout.html will show a friendly "opening soon"
  // state.
  checkout: {
    full: ""
  },
  // Direct release archive, staged into /downloads/ at Vercel deploy time.
  downloadUrl: "downloads/RobRunEnhancer-27672270-v1.3.3.zip",
  // Public community/support links. Empty strings hide the link site-wide.
  discordUrl: "",
  supportEmail: "",
  // Plan label and price shown on pricing.html and checkout.html.
  // Keys must match the checkout keys above.
  plans: {
    full: {
      name: "Full Access",
      price: "$21",
      period: "one-time",
      tagline: "Pay once. Every feature, all updates, no subscription."
    }
  }
};
