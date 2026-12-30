'use strict';
const { readJsonBody, sendJson, methodNotAllowed, normalizeMachineId } = require('./_common');
const { createOrder, CryptoError } = require('./_crypto');
const { recordOrderCreated } = require('./_db');
const { getGeo, visitorHash, headerValue, referrerInfo } = require('./_track');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return methodNotAllowed(res, 'POST');
  const body = await readJsonBody(req);
  if (!body) {
    return sendJson(res, 400, { ok: false, code: 'bad_request', error: 'Invalid request body.' });
  }
  const plan = String(body.plan || 'full').toLowerCase();
  if (plan !== 'full') {
    return sendJson(res, 400, { ok: false, code: 'invalid_plan', error: 'Only the Full Access plan is available.' });
  }
  const machineId = normalizeMachineId(body.machine_id);
  if (!machineId) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_machine_id',
      error: 'Enter a valid Machine ID in XXXX-XXXX-XXXX-XXXX format.'
    });
  }
  const coin = String(body.coin || '').trim().toLowerCase();
  if (!coin) {
    return sendJson(res, 400, { ok: false, code: 'invalid_coin', error: 'Choose a payment coin.' });
  }
  try {
    const order = await createOrder(coin, machineId);
    try {
      const ref = referrerInfo(req, headerValue(req, 'referer') || headerValue(req, 'referrer'));
      await recordOrderCreated(order, {
        country: getGeo(req).country || null,
        ip_hash: visitorHash(req),
        user_agent: headerValue(req, 'user-agent').slice(0, 300) || null,
        referrer: ref.referrer || null
      });
    } catch (err) {
      /* Order persistence is best-effort: the signed order token still works statelessly. */
      console.error('[checkout] order record failed: ' + (err instanceof Error ? err.message : 'unknown'));
    }
    return sendJson(res, 200, { ok: true, order });
  } catch (err) {
    if (err instanceof CryptoError) {
      if (err.status >= 500) console.error('[checkout] ' + err.code + ': ' + err.message);
      return sendJson(res, err.status, { ok: false, code: err.code, error: err.message });
    }
    console.error('[checkout] unexpected error:', err instanceof Error ? err.message : 'unknown error');
    return sendJson(res, 502, {
      ok: false,
      code: 'checkout_failed',
      error: 'Could not create the payment order right now. Please try again in a moment.'
    });
  }
};
