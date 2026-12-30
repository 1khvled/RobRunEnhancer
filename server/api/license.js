'use strict';
const {
  readJsonBody,
  sendJson,
  methodNotAllowed,
  verifyJsonToken,
  signLicense,
  getRelease
} = require('./_common');
const { TOKEN_PREFIX, validateOrderPayload, checkOrder, CryptoError } = require('./_crypto');
const { recordOrderStatus, issueLicenseForOrder } = require('./_db');

function parseOpts(body) {
  const opts = {};
  const toInt = (value) => {
    if (typeof value === 'number' && Number.isInteger(value) && value >= 0 && value <= 1e10) return value;
    if (typeof value === 'string' && /^\d{1,10}$/.test(value)) return Number(value);
    return null;
  };
  const cursor = toInt(body.cursor);
  if (cursor !== null) opts.cursor = cursor;
  const history = toInt(body.history);
  if (history !== null) opts.history = history;
  if (typeof body.tx === 'string' && /^0x[0-9a-fA-F]{64}$/.test(body.tx)) opts.tx = body.tx.toLowerCase();
  return opts;
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') return methodNotAllowed(res, 'POST');
  const body = await readJsonBody(req);
  if (!body) {
    return sendJson(res, 400, { ok: false, code: 'bad_request', error: 'Invalid request body.' });
  }
  const token = typeof body.order === 'string' ? body.order.trim() : '';
  if (!token || token.length > 4096) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_order',
      error: 'Missing or invalid payment order. Start a new order on the checkout page.'
    });
  }
  const payload = verifyJsonToken(TOKEN_PREFIX, token);
  if (!payload || !validateOrderPayload(payload)) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_order',
      error: 'This payment order is not valid. Start a new order on the checkout page.'
    });
  }

  let result;
  try {
    result = await checkOrder(payload, parseOpts(body));
  } catch (err) {
    if (err instanceof CryptoError) {
      if (err.status >= 500) console.error('[license] ' + err.code + ': ' + err.message);
      return sendJson(res, err.status, { ok: false, code: err.code, error: err.message });
    }
    console.error('[license] order check failed:', err instanceof Error ? err.message : 'unknown error');
    return sendJson(res, 502, {
      ok: false,
      code: 'verification_unavailable',
      error: 'Could not reach the blockchain right now. Retrying...'
    });
  }

  /* Persist the latest on-chain status (best effort; never blocks the stateless flow). */
  try {
    await recordOrderStatus(payload, result, token);
  } catch (err) {
    console.error('[license] order record failed: ' + (err instanceof Error ? err.message : 'unknown'));
  }

  if (result.state !== 'confirmed') {
    return sendJson(res, 200, { ok: true, ...result });
  }

  /* Confirmed: reuse the stored license for this order if there is one, otherwise
   * sign + persist it. If the DB is unavailable, sign statelessly as before. */
  let license = null;
  try {
    const issued = await issueLicenseForOrder(payload, result.txid, result.tx_ref);
    if (issued && issued.license) license = issued.license;
  } catch (err) {
    console.error('[license] order license issue failed: ' + (err instanceof Error ? err.message : 'unknown'));
  }
  if (!license) {
    try {
      license = signLicense(payload.mc, result.tx_ref);
    } catch (err) {
      console.error('[license] signing failed:', err instanceof Error ? err.message : 'unknown error');
      return sendJson(res, 503, {
        ok: false,
        code: 'signing_unavailable',
        error: 'License signing is temporarily unavailable. Please try again shortly.'
      });
    }
  }
  const rel = getRelease();
  return sendJson(res, 200, {
    ok: true,
    ...result,
    license,
    machine_id: payload.mc,
    release: rel
      ? { version: rel.version, build: rel.build, filename: rel.filename, size: rel.size, sha256: rel.sha256 }
      : null
  });
};
