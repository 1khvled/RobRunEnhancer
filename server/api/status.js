'use strict';
const { sendJson, methodNotAllowed, getFriendConfigured, getRelease } = require('./_common');
const { getPublicCoins, isCheckoutConfigured, PRICE_USD } = require('./_crypto');
const { adminConfigured } = require('./_admin');
const { dbConfigured } = require('./_db');

module.exports = async (req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') return methodNotAllowed(res, 'GET, HEAD');
  const rel = getRelease();
  const trackingConfigured = dbConfigured() && (process.env.ADMIN_SESSION_SECRET || '').trim().length >= 32;
  const body = {
    ok: true,
    service: 'robrun-enhancer',
    release: rel
      ? { version: rel.version, build: rel.build, filename: rel.filename, size: rel.size, sha256: rel.sha256 }
      : null,
    checkout: {
      configured: isCheckoutConfigured(),
      price_usd: PRICE_USD,
      coins: getPublicCoins()
    },
    friends: { configured: getFriendConfigured() },
    admin: { configured: adminConfigured() },
    tracking: { configured: trackingConfigured }
  };
  const data = Buffer.from(JSON.stringify(body));
  res.statusCode = 200;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Content-Length', String(data.length));
  res.setHeader('Cache-Control', 'no-store, max-age=0');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.end(req.method === 'HEAD' ? undefined : data);
};
