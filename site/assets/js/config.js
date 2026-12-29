/* RobRun Enhancer site configuration.
 * Public values only — never put API keys, webhook secrets or signing keys here.
 */
window.ROBRUN_CONFIG = {
  brand: "RobRun Enhancer",
  gameBuild: "27672270",
  // Current customer release (metadata only; the archive is served exclusively
  // through the gated /api/download endpoint after purchase or friend unlock).
  release: {
    version: "1.3.3",
    gameBuild: "27672270",
    zipName: "RobRunEnhancer-27672270-v1.3.3.zip",
    sizeBytes: 843313,
    sha256: "570ce66084e24c65cb5dcf11224ded3fde912e0541ecca7d8a21489c2e063fe0"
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
