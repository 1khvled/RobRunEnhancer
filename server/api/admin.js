/* Admin API for the unlisted /admin.html dashboard.
 * Actions (query string `?action=`):
 *   POST login | logout
 *   GET  me | overview | orders | licenses | visitors | events
 *   POST generate_license | sync_order | sync_orders | order_note
 * Session: HttpOnly SameSite=Strict HMAC cookie (rr_admin). All data actions need it.
 */
'use strict';

const {
  readJsonBody,
  sendJson,
  methodNotAllowed,
  normalizeMachineId,
  verifyJsonToken,
  getRelease
} = require('./_common');
const {
  dbConfigured,
  dbRequest,
  dbSelect,
  dbRpc,
  recordEvent,
  recordOrderStatus,
  issueLicenseForOrder,
  createManualLicense
} = require('./_db');
const {
  TOKEN_PREFIX,
  validateOrderPayload,
  checkOrder,
  CryptoError,
  getPublicCoins,
  isCheckoutConfigured,
  PRICE_USD
} = require('./_crypto');
const {
  adminConfigured,
  verifyPassword,
  createSession,
  getAdminSession,
  sessionCookie,
  clearCookie,
  sameOrigin,
  loginBlocked,
  noteLoginFail,
  clearLoginFails,
  SESSION_TTL
} = require('./_admin');

const ORDER_STATES = ['waiting', 'pending', 'confirmed', 'expired'];
const LICENSE_SOURCES = ['purchase', 'manual'];
const OPEN_ORDER_FILTER = 'state=in.(waiting,pending)';
const ORDER_LIST_COLS = 'id,created_at,updated_at,coin,network,amount,amount_units,rate,usd_cents,address,machine_id,state,confirmations,required_confirmations,txid,tx_ref,paid_at,expires_at,grace_until,license_id,license_issued_at,country,note';
const LICENSE_LIST_COLS = 'id,created_at,issued_at,machine_id,order_id,source,plan,txid,tx_ref,note,created_by,license';
const VISIT_LIST_COLS = 'id,created_at,visitor_hash,session_id,path,referrer,referrer_host,country,region,city,device,browser,os,lang,utm_source,utm_medium,utm_campaign,user_agent';
const EVENT_LIST_COLS = 'id,created_at,type,path,order_id,license_id,machine_id,coin,amount,meta';

function clampInt(value, min, max, fallback) {
  if (value === null || value === undefined || value === '') return fallback;
  const n = Number(value);
  if (!Number.isFinite(n)) return fallback;
  return Math.min(max, Math.max(min, Math.floor(n)));
}

function dbFail(res, err) {
  const msg = err instanceof Error ? err.message : String(err);
  if (!(err && err.code === 'db_not_configured')) console.error('[admin] db error: ' + msg);
  return sendJson(res, 503, { ok: false, code: 'db_error', error: 'Database request failed. Try again in a moment.' });
}

function listQuery(cols, params, filters, defaultOrder) {
  const limit = clampInt(params.get('limit'), 1, 200, 50);
  const offset = clampInt(params.get('offset'), 0, 1000000, 0);
  let query = 'select=' + cols + '&order=' + (defaultOrder || 'created_at.desc') + '&limit=' + limit + '&offset=' + offset;
  if (filters.length) query += '&' + filters.join('&');
  return { query, limit, offset };
}

function machineFilter(q) {
  const trimmed = String(q || '').trim();
  if (!trimmed) return '';
  const full = normalizeMachineId(trimmed);
  if (full) return 'machine_id=eq.' + encodeURIComponent(full);
  const partial = trimmed.toUpperCase().replace(/[^0-9A-Z-]/g, '').slice(0, 24);
  if (!partial) return '';
  return 'machine_id=ilike.*' + encodeURIComponent(partial) + '*';
}

async function loadOrderRow(id) {
  const r = await dbRequest('GET', 'rr_orders?id=eq.' + encodeURIComponent(id) + '&select=*&limit=1', { timeout: 4000 });
  return Array.isArray(r.data) && r.data[0] ? r.data[0] : null;
}

function verifyStoredOrderToken(row) {
  const payload = verifyJsonToken(TOKEN_PREFIX, row.token);
  if (!payload || !validateOrderPayload(payload) || payload.id !== row.id) return null;
  return payload;
}

/* Re-check one stored order against the blockchain; returns a small summary. */
async function refreshOrder(row) {
  const payload = verifyStoredOrderToken(row);
  if (!payload) return { id: row.id, error: 'bad_order_token' };
  let result;
  try {
    result = await checkOrder(payload, {});
  } catch (err) {
    if (err instanceof CryptoError) return { id: row.id, error: err.code || 'chain_unavailable', status: err.status || 502, chain: true };
    console.error('[admin] refresh order failed: ' + (err instanceof Error ? err.message : 'unknown'));
    return { id: row.id, error: 'check_failed' };
  }
  await recordOrderStatus(payload, result, row.token);
  let lic = null;
  if (result.state === 'confirmed' && !(row.state === 'confirmed' && row.license_id)) {
    lic = await issueLicenseForOrder(payload, result.txid, result.tx_ref);
  }
  return {
    id: row.id,
    state: result.state,
    confirmations: Number(result.confirmations) || 0,
    required: Number(result.required) || 0,
    txid: result.txid || row.txid || null,
    tx_ref: result.tx_ref || row.tx_ref || null,
    license_issued: Boolean(lic && !lic.reused),
    license_reused: Boolean(lic && lic.reused),
    license_id: lic ? lic.id : row.license_id || null
  };
}

module.exports = async (req, res) => {
  const method = req.method || 'GET';
  let url;
  try { url = new URL(req.url || '/', 'http://localhost'); } catch (err) { url = new URL('http://localhost/'); }
  const action = String(url.searchParams.get('action') || '').toLowerCase();
  const params = url.searchParams;

  /* ---------- public auth actions ---------- */

  if (action === 'login') {
    if (method !== 'POST') return methodNotAllowed(res, 'POST');
    if (!sameOrigin(req)) return sendJson(res, 403, { ok: false, code: 'bad_origin', error: 'Request rejected.' });
    if (!adminConfigured()) {
      return sendJson(res, 503, { ok: false, code: 'admin_not_configured', error: 'Admin access is not configured on this deployment.' });
    }
    if (loginBlocked(req)) {
      return sendJson(res, 429, { ok: false, code: 'rate_limited', error: 'Too many attempts. Wait a few minutes and try again.' });
    }
    const body = await readJsonBody(req);
    const password = body && typeof body.password === 'string' ? body.password : '';
    if (!password) return sendJson(res, 400, { ok: false, code: 'password_required', error: 'Enter the admin password.' });
    if (!verifyPassword(password)) {
      noteLoginFail(req);
      await recordEvent('admin_login_failed', { path: '/admin' });
      return sendJson(res, 401, { ok: false, code: 'invalid_password', error: 'Wrong password.' });
    }
    clearLoginFails(req);
    const session = createSession();
    res.setHeader('Set-Cookie', sessionCookie(req, session.token, SESSION_TTL));
    await recordEvent('admin_login', { path: '/admin' });
    return sendJson(res, 200, { ok: true, expires_at: session.exp });
  }

  if (action === 'logout') {
    if (method !== 'POST') return methodNotAllowed(res, 'POST');
    res.setHeader('Set-Cookie', clearCookie(req));
    return sendJson(res, 200, { ok: true });
  }

  if (action === 'me') {
    if (method !== 'GET') return methodNotAllowed(res, 'GET');
    const session = getAdminSession(req);
    return sendJson(res, 200, {
      ok: true,
      authenticated: Boolean(session),
      configured: adminConfigured(),
      expires_at: session ? session.exp : null
    });
  }

  /* ---------- everything below needs a valid admin session ---------- */

  if (!adminConfigured()) {
    return sendJson(res, 503, { ok: false, code: 'admin_not_configured', error: 'Admin access is not configured on this deployment.' });
  }
  const session = getAdminSession(req);
  if (!session) {
    return sendJson(res, 401, { ok: false, code: 'unauthorized', error: 'Sign in to the admin panel.' });
  }
  if (method === 'POST' && !sameOrigin(req)) {
    return sendJson(res, 403, { ok: false, code: 'bad_origin', error: 'Request rejected.' });
  }
  if (!dbConfigured()) {
    return sendJson(res, 503, { ok: false, code: 'db_not_configured', error: 'The database is not configured on this deployment.' });
  }

  try {
    if (method === 'GET') {
      if (action === 'overview') {
        const days = clampInt(params.get('days'), 1, 365, 30);
        const stats = await dbRpc('rr_admin_stats', { p_days: days });
        const rel = getRelease();
        return sendJson(res, 200, {
          ok: true,
          stats,
          meta: {
            now: new Date().toISOString(),
            days,
            release: rel
              ? { version: rel.version, build: rel.build, filename: rel.filename, size: rel.size, sha256: rel.sha256 }
              : null,
            checkout: { configured: isCheckoutConfigured(), price_usd: PRICE_USD, coins: getPublicCoins() },
            db: true,
            admin: true
          }
        });
      }

      if (action === 'orders') {
        const filters = [];
        const state = String(params.get('state') || '').toLowerCase();
        if (ORDER_STATES.indexOf(state) >= 0) filters.push('state=eq.' + state);
        const q = String(params.get('q') || '').trim();
        if (q) {
          const ql = q.toLowerCase();
          if (/^[0-9a-f]{16}$/.test(ql)) filters.push('id=eq.' + ql);
          else if (/^(0x)?[0-9a-f]{64}$/.test(ql)) {
            /* EVM txids carry 0x, BTC txids do not; match either form. */
            const bare = ql.replace(/^0x/, '');
            filters.push('or=(txid.eq.0x' + bare + ',txid.eq.' + bare + ')');
          } else {
            const mf = machineFilter(q);
            if (mf) filters.push(mf);
          }
        }
        const lq = listQuery(ORDER_LIST_COLS, params, filters);
        const r = await dbSelect('rr_orders', lq.query);
        return sendJson(res, 200, { ok: true, orders: r.rows, total: r.total === null ? r.rows.length : r.total, limit: lq.limit, offset: lq.offset });
      }

      if (action === 'licenses') {
        const filters = [];
        const source = String(params.get('source') || '').toLowerCase();
        if (LICENSE_SOURCES.indexOf(source) >= 0) filters.push('source=eq.' + source);
        const q = String(params.get('q') || '').trim();
        if (q) {
          const ql = q.toLowerCase();
          if (/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(ql)) filters.push('id=eq.' + ql);
          else if (/^[0-9a-f]{16}$/.test(ql)) filters.push('order_id=eq.' + ql);
          else {
            const mf = machineFilter(q);
            if (mf) filters.push(mf);
          }
        }
        const lq = listQuery(LICENSE_LIST_COLS, params, filters);
        const r = await dbSelect('rr_licenses', lq.query);
        return sendJson(res, 200, { ok: true, licenses: r.rows, total: r.total === null ? r.rows.length : r.total, limit: lq.limit, offset: lq.offset });
      }

      if (action === 'visitors') {
        const filters = [];
        const days = clampInt(params.get('days'), 0, 365, 30);
        if (days > 0) filters.push('created_at=gte.' + encodeURIComponent(new Date(Date.now() - days * 86400 * 1000).toISOString()));
        const path = String(params.get('path') || '').trim();
        if (path && path.startsWith('/') && path.length <= 120 && /^[A-Za-z0-9_\-./%]+$/.test(path)) filters.push('path=eq.' + encodeURIComponent(path));
        const country = String(params.get('country') || '').trim().toUpperCase();
        if (/^[A-Z]{2}$/.test(country)) filters.push('country=eq.' + country);
        const device = String(params.get('device') || '').trim().toLowerCase();
        if (['desktop', 'mobile', 'tablet'].indexOf(device) >= 0) filters.push('device=eq.' + device);
        const lq = listQuery(VISIT_LIST_COLS, params, filters);
        const r = await dbSelect('rr_visits', lq.query);
        return sendJson(res, 200, { ok: true, visits: r.rows, total: r.total === null ? r.rows.length : r.total, limit: lq.limit, offset: lq.offset, days });
      }

      if (action === 'events') {
        const filters = [];
        const type = String(params.get('type') || '').trim().toLowerCase();
        if (/^[a-z_]{1,48}$/.test(type)) filters.push('type=eq.' + type);
        const days = clampInt(params.get('days'), 0, 365, 30);
        if (days > 0) filters.push('created_at=gte.' + encodeURIComponent(new Date(Date.now() - days * 86400 * 1000).toISOString()));
        const lq = listQuery(EVENT_LIST_COLS, params, filters);
        const r = await dbSelect('rr_events', lq.query);
        return sendJson(res, 200, { ok: true, events: r.rows, total: r.total === null ? r.rows.length : r.total, limit: lq.limit, offset: lq.offset });
      }

      return sendJson(res, 400, { ok: false, code: 'unknown_action', error: 'Unknown action.' });
    }

    if (method === 'POST') {
      const body = (await readJsonBody(req)) || {};

      if (action === 'generate_license') {
        const machineId = normalizeMachineId(body.machine_id);
        if (!machineId) {
          return sendJson(res, 400, { ok: false, code: 'invalid_machine_id', error: 'Enter a valid Machine ID in XXXX-XXXX-XXXX-XXXX format.' });
        }
        const note = typeof body.note === 'string' ? body.note.replace(/[\x00-\x1f\x7f]/g, ' ').trim().slice(0, 200) : '';
        let row;
        try {
          row = await createManualLicense(machineId, note || null);
        } catch (err) {
          return dbFail(res, err);
        }
        return sendJson(res, 200, { ok: true, license: row });
      }

      if (action === 'order_note') {
        const id = String(body.id || '').trim().toLowerCase();
        if (!/^[0-9a-f]{16}$/.test(id)) {
          return sendJson(res, 400, { ok: false, code: 'invalid_order', error: 'Invalid order id.' });
        }
        const note = typeof body.note === 'string' ? body.note.replace(/[\x00-\x1f\x7f]/g, ' ').trim().slice(0, 300) : '';
        await dbRequest('PATCH', 'rr_orders?id=eq.' + id, {
          body: { note: note || null, updated_at: new Date().toISOString() },
          prefer: 'return=minimal'
        });
        return sendJson(res, 200, { ok: true });
      }

      if (action === 'sync_order') {
        const id = String(body.id || '').trim().toLowerCase();
        if (!/^[0-9a-f]{16}$/.test(id)) {
          return sendJson(res, 400, { ok: false, code: 'invalid_order', error: 'Invalid order id.' });
        }
        const row = await loadOrderRow(id);
        if (!row) return sendJson(res, 404, { ok: false, code: 'not_found', error: 'Order not found.' });
        if (row.state === 'confirmed' && row.license_id) {
          return sendJson(res, 200, {
            ok: true,
            result: {
              id, state: row.state, confirmations: row.confirmations, required: row.required_confirmations,
              txid: row.txid, tx_ref: row.tx_ref, license_issued: false, license_reused: true,
              license_id: row.license_id, unchanged: true
            }
          });
        }
        const result = await refreshOrder(row);
        if (result.error) {
          return sendJson(res, result.chain ? 502 : 409, {
            ok: false, code: result.error,
            error: result.chain ? 'Could not reach the blockchain right now. Try again shortly.' : 'Stored order data is invalid.'
          });
        }
        return sendJson(res, 200, { ok: true, result });
      }

      if (action === 'sync_orders') {
        const started = Date.now();
        const max = clampInt(body.limit, 1, 8, 4);
        let expired = 0;

        /* 1) mark open orders past their grace window as expired (no chain call needed) */
        try {
          const nowIso = new Date().toISOString();
          const stale = await dbSelect('rr_orders', 'select=id,machine_id,coin,amount&' + OPEN_ORDER_FILTER + '&grace_until=lt.' + encodeURIComponent(nowIso) + '&limit=50');
          if (stale.rows.length) {
            const ids = stale.rows.map((r) => r.id).filter((v) => /^[0-9a-f]{16}$/.test(v));
            if (ids.length) {
              await dbRequest('PATCH', 'rr_orders?id=in.(' + ids.join(',') + ')&' + OPEN_ORDER_FILTER, {
                body: { state: 'expired', updated_at: nowIso },
                prefer: 'return=minimal'
              });
              for (const r of stale.rows.slice(0, 12)) {
                await recordEvent('order_expired', { order_id: r.id, machine_id: r.machine_id, coin: r.coin, amount: r.amount });
              }
              expired = ids.length;
            }
          }
        } catch (err) {
          console.error('[admin] expiry sweep failed: ' + (err instanceof Error ? err.message : 'unknown'));
        }

        /* 2) re-check open orders on-chain, oldest-touched first, inside a ~11 s budget */
        const open = await dbSelect('rr_orders', 'select=id,token,state,updated_at,license_id,txid,tx_ref&' + OPEN_ORDER_FILTER + '&order=updated_at.asc&limit=' + max);
        const results = [];
        let chainDown = false;
        for (const row of open.rows) {
          if (Date.now() - started > 11000) break;
          const r = await refreshOrder(row);
          if (r.error && r.chain) {
            results.push({ id: row.id, error: r.error });
            chainDown = true;
            break;
          }
          results.push(r);
        }
        let remaining = 0;
        try {
          const c = await dbSelect('rr_orders', 'select=id&' + OPEN_ORDER_FILTER + '&limit=1');
          remaining = c.total === null ? 0 : c.total;
        } catch (err) { /* ignore */ }
        return sendJson(res, 200, {
          ok: true,
          checked: results.length,
          expired,
          remaining,
          chain_down: chainDown,
          results
        });
      }

      return sendJson(res, 400, { ok: false, code: 'unknown_action', error: 'Unknown action.' });
    }

    return methodNotAllowed(res, 'GET, POST');
  } catch (err) {
    if (err && err.code === 'db_not_configured') return dbFail(res, err);
    if (err && err.message === 'Invalid order id') return sendJson(res, 400, { ok: false, code: 'invalid_order', error: 'Invalid order.' });
    return dbFail(res, err);
  }
};
