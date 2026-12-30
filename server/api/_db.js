/* Supabase (PostgREST) data layer for the RobRun Enhancer storefront.
 * Tables: rr_orders, rr_licenses, rr_visits, rr_events (see server/db/schema.sql).
 * Server-only: reads SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY from env; the key is
 * never sent to the browser. Every write helper is defensive: if the DB is missing or
 * unreachable the stateless crypto checkout, license signing and downloads keep working.
 */
'use strict';

const { signLicense } = require('./_common');

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function getDbConfig() {
  const url = (process.env.SUPABASE_URL || '').trim().replace(/\/+$/, '');
  const key = (process.env.SUPABASE_SERVICE_ROLE_KEY || '').trim();
  if (!url || !key) return null;
  if (!/^https:\/\/[a-z0-9-]+\.supabase\.co$/i.test(url)) return null;
  return { url, key };
}

function dbConfigured() {
  return Boolean(getDbConfig());
}

function errText(err) {
  return err instanceof Error ? err.message : String(err);
}

async function dbRequest(method, pathAndQuery, opts) {
  const cfg = getDbConfig();
  if (!cfg) {
    const e = new Error('db_not_configured');
    e.code = 'db_not_configured';
    throw e;
  }
  const options = opts || {};
  const headers = {
    apikey: cfg.key,
    Authorization: 'Bearer ' + cfg.key,
    Accept: 'application/json'
  };
  if (options.body !== undefined) headers['Content-Type'] = 'application/json';
  if (options.prefer) headers.Prefer = options.prefer;
  const res = await fetch(cfg.url + '/rest/v1/' + pathAndQuery, {
    method,
    headers,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    signal: AbortSignal.timeout(options.timeout || 5000)
  });
  const text = await res.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch (err) { data = null; }
  }
  if (!res.ok) {
    const detail = data && (data.message || data.error || data.hint || data.code);
    const e = new Error('db_' + res.status + (detail ? ': ' + String(detail).slice(0, 200) : ''));
    e.status = res.status;
    e.contentRange = res.headers.get('content-range') || '';
    e.code = 'db_error';
    throw e;
  }
  return { data, headers: res.headers, status: res.status };
}

function parseTotalFromRange(cr) {
  if (cr && cr.indexOf('/') >= 0) {
    const tail = cr.split('/')[1];
    if (/^\d+$/.test(tail)) return Number(tail);
  }
  return null;
}

async function dbSelect(table, query, opts) {
  try {
    const res = await dbRequest('GET', table + (query ? '?' + query : ''), {
      prefer: 'count=exact',
      timeout: (opts && opts.timeout) || 5000
    });
    return {
      rows: Array.isArray(res.data) ? res.data : [],
      total: parseTotalFromRange(res.headers.get('content-range'))
    };
  } catch (err) {
    /* PostgREST answers 416 when offset is past the last row; treat as an empty page. */
    if (err && err.status === 416) {
      return { rows: [], total: parseTotalFromRange(err.contentRange || '') };
    }
    throw err;
  }
}

async function dbRpc(fn, args) {
  const res = await dbRequest('POST', 'rpc/' + fn, { body: args || {}, timeout: 6000 });
  return res.data;
}

function isoFromSec(sec) {
  const n = Number(sec);
  return Number.isFinite(n) && n > 0 ? new Date(n * 1000).toISOString() : null;
}

async function recordEvent(type, fields) {
  try {
    if (!dbConfigured()) return;
    const f = fields || {};
    const meta = f.meta && typeof f.meta === 'object' && !Array.isArray(f.meta) ? f.meta : {};
    await dbRequest('POST', 'rr_events', {
      timeout: 2500,
      prefer: 'return=minimal',
      body: {
        type: String(type).slice(0, 48),
        path: f.path ? String(f.path).slice(0, 200) : null,
        visitor_hash: f.visitor_hash || null,
        session_id: f.session_id || null,
        order_id: f.order_id || null,
        license_id: UUID_RE.test(String(f.license_id || '')) ? f.license_id : null,
        machine_id: f.machine_id || null,
        coin: f.coin || null,
        amount: f.amount || null,
        meta
      }
    });
  } catch (err) {
    console.error('[db] event ' + type + ' failed: ' + errText(err));
  }
}

/* Store a newly created checkout order (idempotent on the 16-hex order id). */
async function recordOrderCreated(order, extra) {
  try {
    if (!dbConfigured() || !order || typeof order.id !== 'string') return false;
    const x = extra || {};
    const row = {
      id: order.id,
      token: String(order.token || ''),
      coin: order.coin,
      network: order.network || null,
      amount: String(order.amount),
      amount_units: String(order.amount_units),
      rate: order.rate !== undefined && order.rate !== null ? String(order.rate) : null,
      usd_cents: Math.round(Number(order.usd || 21) * 100),
      address: order.address,
      machine_id: order.machine_id,
      state: 'waiting',
      confirmations: 0,
      required_confirmations: Number(order.confirmations_required) || 3,
      expires_at: isoFromSec(order.expires_at),
      grace_until: isoFromSec(order.grace_until),
      country: x.country || null,
      ip_hash: x.ip_hash || null,
      user_agent: x.user_agent || null,
      referrer: x.referrer || null
    };
    await dbRequest('POST', 'rr_orders?on_conflict=id', {
      body: row,
      prefer: 'resolution=ignore-duplicates,return=minimal',
      timeout: 3500
    });
    await recordEvent('order_created', {
      order_id: order.id,
      machine_id: order.machine_id,
      coin: order.coin,
      amount: String(order.amount),
      path: '/checkout'
    });
    return true;
  } catch (err) {
    console.error('[db] recordOrderCreated failed: ' + errText(err));
    return false;
  }
}

/* Update an order with the latest on-chain check result; logs state-transition events. */
async function recordOrderStatus(payload, result, token) {
  try {
    if (!dbConfigured() || !payload || !result) return null;
    const id = payload.id;
    const nowIso = new Date().toISOString();
    const pub = result.order || {};
    await dbRequest('POST', 'rr_orders?on_conflict=id', {
      timeout: 3000,
      prefer: 'resolution=ignore-duplicates,return=minimal',
      body: {
        id,
        token: String(token || ''),
        coin: payload.coin,
        network: pub.network || null,
        amount: String(payload.amt),
        amount_units: String(payload.units),
        rate: payload.rate !== undefined ? String(payload.rate) : null,
        usd_cents: Math.round(Number(pub.usd || 21) * 100),
        address: payload.addr,
        machine_id: payload.mc,
        state: 'waiting',
        confirmations: 0,
        required_confirmations: Number(result.required) || 3,
        expires_at: isoFromSec(payload.exp),
        grace_until: isoFromSec(payload.grace)
      }
    });
    const cur = await dbRequest('GET', 'rr_orders?id=eq.' + encodeURIComponent(id) + '&select=id,state,txid,license_id,paid_at&limit=1', { timeout: 3000 });
    const row = Array.isArray(cur.data) && cur.data[0] ? cur.data[0] : null;
    const prevState = row ? row.state : null;
    const patch = {
      state: result.state,
      confirmations: Number(result.confirmations) || 0,
      updated_at: nowIso
    };
    if (result.txid) patch.txid = String(result.txid).toLowerCase();
    if (result.tx_ref) patch.tx_ref = String(result.tx_ref);
    if (result.state === 'confirmed' && !(row && row.paid_at)) patch.paid_at = nowIso;
    await dbRequest('PATCH', 'rr_orders?id=eq.' + encodeURIComponent(id), {
      body: patch,
      prefer: 'return=minimal',
      timeout: 3000
    });
    if (prevState !== result.state) {
      if (result.state === 'pending') {
        await recordEvent('order_pending', {
          order_id: id, machine_id: payload.mc, coin: payload.coin, amount: String(payload.amt),
          meta: { confirmations: Number(result.confirmations) || 0 }
        });
      } else if (result.state === 'confirmed') {
        await recordEvent('order_paid', {
          order_id: id, machine_id: payload.mc, coin: payload.coin, amount: String(payload.amt),
          meta: { txid: result.txid || null, confirmations: Number(result.confirmations) || 0 }
        });
      } else if (result.state === 'expired') {
        await recordEvent('order_expired', {
          order_id: id, machine_id: payload.mc, coin: payload.coin, amount: String(payload.amt)
        });
      }
    }
    return row;
  } catch (err) {
    console.error('[db] recordOrderStatus failed: ' + errText(err));
    return null;
  }
}

/* Return the existing license for a paid order or sign + persist a new one.
 * Returns null when the DB cannot be used so callers fall back to stateless signing. */
async function issueLicenseForOrder(payload, tx, txRef) {
  if (!dbConfigured() || !payload) return null;
  const id = payload.id;
  try {
    const existing = await dbRequest('GET', 'rr_licenses?order_id=eq.' + encodeURIComponent(id) + '&select=id,license,machine_id,source&limit=1', { timeout: 3000 });
    if (Array.isArray(existing.data) && existing.data[0]) {
      return { license: existing.data[0].license, id: existing.data[0].id, reused: true };
    }
  } catch (err) {
    console.error('[db] license lookup failed: ' + errText(err));
    return null;
  }
  let token;
  try {
    token = signLicense(payload.mc, txRef || undefined);
  } catch (err) {
    console.error('[db] signLicense failed: ' + errText(err));
    return null;
  }
  try {
    const ins = await dbRequest('POST', 'rr_licenses', {
      prefer: 'return=representation',
      timeout: 3500,
      body: {
        machine_id: payload.mc,
        order_id: id,
        source: 'purchase',
        plan: 'full',
        license: token,
        txid: tx ? String(tx).toLowerCase() : null,
        tx_ref: txRef || null,
        created_by: 'checkout'
      }
    });
    const row = Array.isArray(ins.data) && ins.data[0] ? ins.data[0] : null;
    if (!row) throw new Error('no license row returned');
    const nowIso = new Date().toISOString();
    const patch = {
      license_id: row.id,
      license_issued_at: nowIso,
      state: 'confirmed',
      updated_at: nowIso
    };
    if (tx) patch.txid = String(tx).toLowerCase();
    if (txRef) patch.tx_ref = String(txRef);
    try {
      await dbRequest('PATCH', 'rr_orders?id=eq.' + encodeURIComponent(id), { body: patch, prefer: 'return=minimal', timeout: 3000 });
    } catch (err) {
      console.error('[db] order license link failed: ' + errText(err));
    }
    await recordEvent('license_issued', {
      order_id: id, license_id: row.id, machine_id: payload.mc, coin: payload.coin, amount: String(payload.amt),
      meta: { source: 'purchase', txid: tx || null }
    });
    return { license: row.license, id: row.id, reused: false };
  } catch (err) {
    /* Unique-index race or a DB hiccup after signing: reuse the row if it exists. */
    try {
      const again = await dbRequest('GET', 'rr_licenses?order_id=eq.' + encodeURIComponent(id) + '&select=id,license&limit=1', { timeout: 2500 });
      if (Array.isArray(again.data) && again.data[0]) {
        return { license: again.data[0].license, id: again.data[0].id, reused: true };
      }
    } catch (err2) { /* ignore */ }
    console.error('[db] issueLicenseForOrder failed: ' + errText(err));
    return { license: token, id: null, reused: false, dbFailed: true };
  }
}

/* Create + persist a manual license from the admin page. Throws on DB failure. */
async function createManualLicense(machineId, note) {
  const token = signLicense(machineId, null);
  const ins = await dbRequest('POST', 'rr_licenses', {
    prefer: 'return=representation',
    timeout: 5000,
    body: {
      machine_id: machineId,
      source: 'manual',
      plan: 'full',
      license: token,
      note: note || null,
      created_by: 'admin'
    }
  });
  const row = Array.isArray(ins.data) && ins.data[0] ? ins.data[0] : null;
  if (!row) throw new Error('db_insert_failed');
  await recordEvent('license_manual', {
    license_id: row.id, machine_id: machineId, meta: { note: note || null }
  });
  return row;
}

async function recordDownload(kind, info) {
  try {
    if (!dbConfigured()) return;
    const i = info || {};
    await recordEvent(kind === 'friend' ? 'download_friend' : 'download_license', {
      path: '/api/download',
      machine_id: i.machine_id || null,
      meta: { order: i.order || null, bytes: i.bytes || null }
    });
  } catch (err) {
    console.error('[db] recordDownload failed: ' + errText(err));
  }
}

module.exports = {
  dbConfigured,
  dbRequest,
  dbSelect,
  dbRpc,
  recordEvent,
  recordOrderCreated,
  recordOrderStatus,
  issueLicenseForOrder,
  createManualLicense,
  recordDownload,
  isoFromSec
};
