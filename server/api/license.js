'use strict';
const {
  readJsonBody,
  sendJson,
  methodNotAllowed,
  normalizeMachineId,
  normalizeEmail,
  paddleRequest,
  signLicense,
  getRelease
} = require('./_common');

const TXN_RE = /^txn_[a-z0-9]{26}$/;
const PAID_STATUSES = new Set(['paid', 'completed']);

module.exports = async (req, res) => {
  if (req.method !== 'POST') return methodNotAllowed(res, 'POST');
  const body = await readJsonBody(req);
  if (!body) {
    return sendJson(res, 400, { ok: false, code: 'bad_request', error: 'Invalid request body.' });
  }
  const txnId = String(body.transaction_id || body.order_id || '').trim().toLowerCase();
  if (!TXN_RE.test(txnId)) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_order',
      error: 'Enter the Paddle transaction ID from your receipt or success page (it starts with txn_).'
    });
  }
  const machineId = normalizeMachineId(body.machine_id);
  if (!machineId) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_machine_id',
      error: 'Enter a valid Machine ID in XXXX-XXXX-XXXX-XXXX format.'
    });
  }
  const email = normalizeEmail(body.email);
  if (!email) {
    return sendJson(res, 400, {
      ok: false,
      code: 'invalid_email',
      error: 'Enter the email address you used at checkout.'
    });
  }

  const result = await paddleRequest('/transactions/' + encodeURIComponent(txnId) + '?include=customer', {
    method: 'GET'
  });
  if (!result.ok) {
    if (result.status === 404) {
      return sendJson(res, 404, {
        ok: false,
        code: 'order_not_found',
        error: 'We could not find that order ID. Check the transaction ID from your receipt or success page URL.'
      });
    }
    console.error('[license] Paddle lookup failed:', result.status, result.code || 'error', result.detail || '');
    return sendJson(res, 502, {
      ok: false,
      code: 'verification_unavailable',
      error: 'Could not verify the order with Paddle right now. Please try again in a moment.'
    });
  }
  const tx = result.json && result.json.data;
  if (!tx || tx.id !== txnId) {
    return sendJson(res, 502, {
      ok: false,
      code: 'verification_failed',
      error: 'Could not verify the order with Paddle right now. Please try again in a moment.'
    });
  }
  const status = String(tx.status || '');
  if (!PAID_STATUSES.has(status)) {
    const pending = status === 'draft' || status === 'ready';
    return sendJson(res, 402, {
      ok: false,
      code: 'not_paid',
      error: pending
        ? 'That order has not been paid yet. If you just finished paying, wait a few seconds and try again.'
        : 'That order is not marked as paid, so a license cannot be issued.'
    });
  }
  const custom = tx.custom_data && typeof tx.custom_data === 'object' ? tx.custom_data : {};
  if (custom.product !== 'robrun-enhancer' || custom.plan !== 'full') {
    return sendJson(res, 400, {
      ok: false,
      code: 'wrong_product',
      error: 'That order is not a RobRun Enhancer Full Access purchase.'
    });
  }
  const boundMachine = normalizeMachineId(custom.machine_id);
  if (!boundMachine) {
    return sendJson(res, 409, {
      ok: false,
      code: 'order_unbound',
      error: 'This order was not bound to a Machine ID at checkout. Contact support with your order ID.'
    });
  }
  if (boundMachine !== machineId) {
    return sendJson(res, 409, {
      ok: false,
      code: 'machine_mismatch',
      error: 'This order is bound to a different Machine ID. Each license covers the PC whose Machine ID was entered at checkout.'
    });
  }

  let customerEmail = '';
  if (tx.customer && typeof tx.customer.email === 'string') {
    customerEmail = tx.customer.email.trim().toLowerCase();
  } else if (tx.customer_id && /^ctm_[a-z0-9]{26}$/.test(String(tx.customer_id))) {
    const customer = await paddleRequest('/customers/' + encodeURIComponent(tx.customer_id), { method: 'GET' });
    if (customer.ok && customer.json && customer.json.data && typeof customer.json.data.email === 'string') {
      customerEmail = customer.json.data.email.trim().toLowerCase();
    }
  }
  if (!customerEmail) {
    return sendJson(res, 409, {
      ok: false,
      code: 'customer_missing',
      error: 'We could not read the customer email for that order. Contact support with your order ID.'
    });
  }
  if (email !== customerEmail) {
    return sendJson(res, 403, {
      ok: false,
      code: 'email_mismatch',
      error: 'The email address does not match the email used for this order.'
    });
  }

  const totals = tx.details && tx.details.totals;
  const grandTotal = totals ? Number(totals.grand_total) : NaN;
  if (tx.currency_code !== 'USD' || !Number.isFinite(grandTotal) || grandTotal < 2100) {
    return sendJson(res, 409, {
      ok: false,
      code: 'amount_mismatch',
      error: 'This order does not match the Full Access price. Contact support with your order ID.'
    });
  }

  let token;
  try {
    token = signLicense(machineId, tx.id);
  } catch (err) {
    console.error('[license] signing failed:', err instanceof Error ? err.message : 'unknown error');
    return sendJson(res, 503, {
      ok: false,
      code: 'signing_unavailable',
      error: 'License signing is temporarily unavailable. Please try again shortly.'
    });
  }
  const rel = getRelease();
  return sendJson(res, 200, {
    ok: true,
    license: token,
    transaction_id: tx.id,
    status,
    machine_id: machineId,
    release: rel
      ? { version: rel.version, build: rel.build, filename: rel.filename, size: rel.size, sha256: rel.sha256 }
      : null
  });
};
