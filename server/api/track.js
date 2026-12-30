/* Public visitor beacon: POST /api/track
 * Stores one row in rr_visits per page view (no cookies, no raw IP; the visitor
 * pseudonym is an HMAC keyed with the server secret and rotated daily).
 * Always returns 204 for accepted beacons so a tracking failure never affects the site.
 */
'use strict';

const { readJsonBody, sendJson, methodNotAllowed } = require('./_common');
const { dbConfigured, dbRequest } = require('./_db');
const {
  headerValue, getGeo, parseUserAgent, visitorHash, sanitizeText, referrerInfo
} = require('./_track');

function noContent(res) {
  res.statusCode = 204;
  res.setHeader('Cache-Control', 'no-store, max-age=0');
  res.end();
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') return methodNotAllowed(res, 'POST');
  const body = await readJsonBody(req);
  if (!body) return sendJson(res, 400, { ok: false, code: 'bad_request', error: 'Invalid request body.' });
  try {
    if (!dbConfigured()) return noContent(res);
    const ua = headerValue(req, 'user-agent').slice(0, 400);
    const parsed = parseUserAgent(ua);
    if (parsed.device === 'bot') return noContent(res);

    let p = String(body.path || '/').split('#')[0].split('?')[0];
    if (!p.startsWith('/')) p = '/' + p;
    p = p.replace(/[^A-Za-z0-9_\-./%]/g, '').slice(0, 200) || '/';
    if (p === '/admin' || p === '/admin.html' || p.startsWith('/admin/')) return noContent(res);

    const ref = referrerInfo(req, body.referrer);
    const geo = getGeo(req);
    const session = /^[A-Za-z0-9_-]{8,64}$/.test(String(body.session || '')) ? String(body.session) : null;
    const utm = body.utm && typeof body.utm === 'object' ? body.utm : {};
    const pick = (v) => sanitizeText(v, 64) || null;

    const row = {
      visitor_hash: visitorHash(req),
      session_id: session,
      path: p,
      referrer: ref.referrer || null,
      referrer_host: ref.host || null,
      country: geo.country || null,
      region: geo.region || null,
      city: geo.city || null,
      device: parsed.device,
      browser: parsed.browser,
      os: parsed.os,
      lang: sanitizeText(body.lang, 16) || null,
      utm_source: pick(utm.source),
      utm_medium: pick(utm.medium),
      utm_campaign: pick(utm.campaign),
      utm_content: pick(utm.content),
      utm_term: pick(utm.term),
      user_agent: ua || null
    };
    await dbRequest('POST', 'rr_visits', { body: row, prefer: 'return=minimal', timeout: 3000 });
    return noContent(res);
  } catch (err) {
    console.error('[track] failed: ' + (err instanceof Error ? err.message : 'unknown'));
    return noContent(res);
  }
};
