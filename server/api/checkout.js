'use strict';
const {
  PRICE_USD_CENTS,
  readJsonBody,
  sendJson,
  methodNotAllowed,
  normalizeMachineId,
  getPaddleConfig,
  paddleRequest
} = require('./_common');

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
  const cfg = getPaddleConfig();
  if (!cfg.apiKey || !cfg.clientToken) {
    console.error('[checkout] Paddle env vars are not configured');
    return sendJson(res, 503, {
      ok: false,
      code: 'billing_unconfigured',
      error: 'Checkout is not available right now. Please try again later.'
    });
  }

  const transaction = {
    items: [
      {
        quantity: 1,
        price: {
          description: 'RobRun Enhancer Full Access (one-time)',
          name: 'Full Access',
          unit_price: { amount: PRICE_USD_CENTS, currency_code: 'USD' },
          product: {
            name: 'RobRun Enhancer - Full Access',
            tax_category: 'standard',
            description: 'External ESP and aim-assist overlay for ROB RUN. One-time purchase, one Windows PC per license.'
          }
        }
      }
    ],
    currency_code: 'USD',
    custom_data: {
      product: 'robrun-enhancer',
      plan: 'full',
      machine_id: machineId
    }
  };

  const result = await paddleRequest('/transactions', { method: 'POST', body: transaction });
  if (!result.ok) {
    console.error('[checkout] Paddle POST /transactions failed:', result.status, result.code || 'error', result.detail || '');
    if (result.code === 'transaction_checkout_not_enabled') {
      return sendJson(res, 503, {
        ok: false,
        code: 'checkout_not_enabled',
        error: 'Card checkout is still being activated for this store by Paddle. Please try again shortly.'
      });
    }
    return sendJson(res, 502, {
      ok: false,
      code: 'checkout_failed',
      error: 'Could not start checkout right now. Please try again in a moment.'
    });
  }
  const tx = result.json && result.json.data;
  if (!tx || !/^txn_[a-z0-9]{26}$/.test(String(tx.id || ''))) {
    console.error('[checkout] Paddle returned no usable transaction');
    return sendJson(res, 502, {
      ok: false,
      code: 'checkout_failed',
      error: 'Could not start checkout right now. Please try again in a moment.'
    });
  }
  return sendJson(res, 200, {
    ok: true,
    transactionId: tx.id,
    checkoutUrl: (tx.checkout && tx.checkout.url) || null,
    clientToken: cfg.clientToken,
    environment: cfg.environment
  });
};
