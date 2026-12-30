/* RobRun Enhancer site configuration.
 * Public values only — never put API keys, webhook secrets or signing keys here.
 */
window.ROBRUN_CONFIG = {
  brand: "RobRun Enhancer",
  gameBuild: "27754565",
  // Current customer release (metadata only; the archive is served exclusively
  // through the gated /api/download endpoint after purchase or friend unlock).
  release: {
    version: "1.4.0",
    gameBuild: "27754565",
    zipName: "RobRunEnhancer-27754565-v1.4.0.zip",
    sizeBytes: 843955,
    sha256: "3b5e83612d4404c9b5064d7d3fcc0b9f77c75a1d4c5dd7cdcf95c070184759b0"
  },
  // Public community/support links. Empty strings hide the link site-wide.
  discordUrl: "",
  supportEmail: "",
  // Plan label and price shown on pricing.html and checkout.html.
  // The serverless checkout endpoint charges the same $21 USD one-time price.
  plans: {
    full: {
      name: "Full Access",
      price: "$21",
      period: "one-time",
      tagline: "Pay once. Every feature, all updates, no subscription."
    }
  }
};
