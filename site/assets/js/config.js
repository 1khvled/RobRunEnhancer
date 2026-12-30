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
    sizeBytes: 843866,
    sha256: "78a85e8d3c5aa7601a6a23d11e843258cfd9617b61c31cf5a571e3e57c46dce4"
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
