/* Shared server-side helpers for RobRun Enhancer API endpoints.
 * Runs as Vercel Node.js functions. All secrets come from Vercel env vars:
 *   PADDLE_API_KEY, PADDLE_CLIENT_TOKEN, PADDLE_ENVIRONMENT (production|sandbox)
 *   LICENSE_SIGNING_KEY_B64 (PKCS#8 DER base64, never committed)
 *   FRIEND_CODE_SHA256 (hex of SHA-256("RR-FRIEND-v1|" + lowercase code))
 */
'use strict';

const crypto = require('node:crypto');

const PADDLE_API_BASES = {
  production: 'https://api.paddle.com',
  sandbox: 'https://sandbox-api.paddle.com'
};
const PRICE_USD_CENTS = '2100';
const CROCKFORD = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

/* Public key bytes of RobRun.exe's embedded ECDSA P-256 licence key. */
const PUBLIC_X_HEX = 'd9d30bb6a851132a8238b07bf3fab9b480dce5ec0e2ef6599d2e56a96e28e298';
const PUBLIC_Y_HEX = '7261c65b3236083d6c697191bcfdbc7e9cae2de353f5572465a43699a1ac59a9';

function b64url(buf) {
  return Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function b64urlDecode(text) {
  if (typeof text !== 'string' || !/^[A-Za-z0-9_-]+$/.test(text)) return null;
  let s = text.replace(/-/g, '+').replace(/_/g, '/');
  if (s.length % 4 === 1) return null;
  while (s.length % 4) s += '=';
  try {
    return Buffer.from(s, 'base64');
  } catch (err) {
    return null;
  }
}

function sha256Hex(value) {
  return crypto.createHash('sha256').update(value).digest('hex');
}

let publicKeyCache = null;
function getPublicKey() {
  if (!publicKeyCache) {
    publicKeyCache = crypto.createPublicKey({
      key: {
        kty: 'EC',
        crv: 'P-256',
        x: b64url(Buffer.from(PUBLIC_X_HEX, 'hex')),
        y: b64url(Buffer.from(PUBLIC_Y_HEX, 'hex'))
      },
      format: 'jwk'
    });
  }
  return publicKeyCache;
}

let signingKeyCache = null;
function getSigningKey() {
  if (signingKeyCache) return signingKeyCache;
  const b64 = (process.env.LICENSE_SIGNING_KEY_B64 || '').trim();
  if (!b64) throw new Error('LICENSE_SIGNING_KEY_B64 is not set');
  const key = crypto.createPrivateKey({
    key: Buffer.from(b64, 'base64'),
    format: 'der',
    type: 'pkcs8'
  });
  /* Refuse to issue licences with a key that does not match RobRun.exe. */
  const probe = Buffer.from('robrun-license-key-selfcheck', 'ascii');
  const sig = crypto.sign('sha256', probe, { key, dsaEncoding: 'ieee-p1363' });
  const ok = crypto.verify('sha256', probe, { key: getPublicKey(), dsaEncoding: 'ieee-p1363' }, sig);
  if (!ok) throw new Error('LICENSE_SIGNING_KEY_B64 does not match the embedded public key');
  signingKeyCache = key;
  return key;
}

function normalizeMachineId(value) {
  if (typeof value !== 'string') return null;
  const compact = value.replace(/[^0-9A-Za-z]/g, '').toUpperCase();
  if (compact.length !== 16) return null;
  for (const ch of compact) {
    if (CROCKFORD.indexOf(ch) < 0) return null;
  }
  return compact.replace(/(.{4})(?=.)/g, '$1-');
}

function normalizeEmail(value) {
  if (typeof value !== 'string') return null;
  const email = value.trim();
  if (email.length < 3 || email.length > 320) return null;
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return null;
  return email.toLowerCase();
}

function cleanAsciiLower(value) {
  let out = '';
  for (let i = 0; i < value.length; i += 1) {
    const code = value.charCodeAt(i);
    out += code >= 65 && code <= 90 ? String.fromCharCode(code + 32) : value[i];
  }
  return out;
}

function getPaddleConfig() {
  const read = (name) => (process.env[name] || '').trim();
  const apiKey = read('PADDLE_API_KEY');
  const clientToken = read('PADDLE_CLIENT_TOKEN');
  const explicit = read('PADDLE_ENVIRONMENT').toLowerCase();
  let environment = 'production';
  if (explicit === 'sandbox') environment = 'sandbox';
  else if (explicit === 'production' || explicit === 'live') environment = 'production';
  else if (apiKey.startsWith('pdl_sdbx_') || clientToken.startsWith('test_')) environment = 'sandbox';
  return {
    apiKey,
    clientToken,
    environment,
    apiBase: PADDLE_API_BASES[environment]
  };
}

async function paddleRequest(path, options) {
  const opts = options || {};
  const cfg = getPaddleConfig();
  if (!cfg.apiKey) {
    return { ok: false, status: 0, json: null, detail: 'Paddle API key is not configured', code: 'billing_unconfigured' };
  }
  const headers = {
    Accept: 'application/json',
    Authorization: 'Bearer ' + cfg.apiKey
  };
  if (opts.body !== undefined) headers['Content-Type'] = 'application/json';
  try {
    const res = await fetch(cfg.apiBase + path, {
      method: opts.method || 'GET',
      headers,
      body: opts.body === undefined ? undefined : JSON.stringify(opts.body),
      cache: 'no-store',
      signal: AbortSignal.timeout(8000)
    });
    const text = await res.text().catch(() => '');
    let json = null;
    try {
      json = text ? JSON.parse(text) : null;
    } catch (err) {
      json = null;
    }
    let detail = '';
    let code = '';
    if (json && json.error) {
      if (typeof json.error.detail === 'string') detail = json.error.detail;
      if (typeof json.error.code === 'string') code = json.error.code;
    }
    return { ok: res.ok, status: res.status, json, detail, code };
  } catch (err) {
    const timeout = err && (err.name === 'TimeoutError' || err.name === 'AbortError');
    return {
      ok: false,
      status: 0,
      json: null,
      detail: timeout ? 'Paddle request timed out' : 'Paddle request failed',
      code: 'network_error'
    };
  }
}

function signLicense(machineId, orderId) {
  const mc = normalizeMachineId(machineId);
  if (!mc) throw new Error('Invalid machine ID');
  const fields = ['v=1', 'mc=' + mc, 'plan=full', 'iat=' + Math.floor(Date.now() / 1000)];
  if (orderId) {
    const ord = String(orderId);
    if (!/^[\x21-\x7E]{1,32}$/.test(ord)) throw new Error('Invalid order reference');
    fields.push('ord=' + ord);
  }
  const payload = Buffer.from(fields.join(';'), 'ascii');
  const sig = crypto.sign('sha256', payload, { key: getSigningKey(), dsaEncoding: 'ieee-p1363' });
  if (sig.length !== 64) throw new Error('Unexpected ECDSA signature length');
  const token = 'RR1.' + b64url(payload) + '.' + b64url(sig);
  const verified = verifyLicenseToken(token);
  if (!verified || verified.machine_id !== mc) throw new Error('Fresh licence failed its self-check');
  return token;
}

function verifyLicenseToken(token) {
  if (typeof token !== 'string') return null;
  const clean = token.replace(/\s+/g, '');
  if (!clean.startsWith('RR1.')) return null;
  const rest = clean.slice(4);
  const parts = rest.split('.');
  if (parts.length !== 2 || !parts[0] || !parts[1]) return null;
  const payload = b64urlDecode(parts[0]);
  const sig = b64urlDecode(parts[1]);
  if (!payload || !sig || sig.length !== 64) return null;
  const text = payload.toString('latin1');
  if (!/^[\x20-\x7E]+$/.test(text)) return null;
  let ok = false;
  try {
    ok = crypto.verify('sha256', payload, { key: getPublicKey(), dsaEncoding: 'ieee-p1363' }, sig);
  } catch (err) {
    ok = false;
  }
  if (!ok) return null;
  const fields = {};
  for (const part of text.split(';')) {
    const eq = part.indexOf('=');
    if (eq <= 0) return null;
    const key = part.slice(0, eq);
    const value = part.slice(eq + 1);
    if (Object.prototype.hasOwnProperty.call(fields, key)) return null;
    fields[key] = value;
  }
  if (fields.v !== '1' || fields.plan !== 'full') return null;
  if (!fields.mc || normalizeMachineId(fields.mc) !== fields.mc) return null;
  if (!/^\d{9,12}$/.test(fields.iat || '')) return null;
  if (fields.ord !== undefined && !/^[\x21-\x7E]{1,32}$/.test(fields.ord)) return null;
  if (fields.name !== undefined && !/^[\x20-\x7E]{1,32}$/.test(fields.name)) return null;
  return { machine_id: fields.mc, order: fields.ord || null, issued_at: Number(fields.iat) };
}

function getFriendConfigured() {
  return /^[0-9a-f]{64}$/i.test((process.env.FRIEND_CODE_SHA256 || '').trim());
}

function verifyFriendCode(code) {
  if (typeof code !== 'string') return false;
  const cleaned = cleanAsciiLower(code.replace(/\s+/g, ''));
  if (cleaned.length < 4 || cleaned.length > 128) return false;
  const hex = (process.env.FRIEND_CODE_SHA256 || '').trim().toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(hex)) return false;
  const digest = crypto.createHash('sha256').update('RR-FRIEND-v1|' + cleaned, 'utf8').digest();
  return crypto.timingSafeEqual(digest, Buffer.from(hex, 'hex'));
}

function getRelease() {
  try {
    const rel = require('./_release.js');
    if (!rel || typeof rel.zip_base64 !== 'string' || !rel.filename) return null;
    return rel;
  } catch (err) {
    return null;
  }
}

let zipCache = null;
function getZipBuffer(release) {
  if (!zipCache || zipCache.sha256 !== release.sha256) {
    const buf = Buffer.from(release.zip_base64, 'base64');
    if (buf.length !== release.size || sha256Hex(buf) !== release.sha256) {
      throw new Error('Bundled release archive failed its integrity check');
    }
    zipCache = { sha256: release.sha256, buffer: buf };
  }
  return zipCache.buffer;
}

function sendZip(res, release) {
  const buffer = getZipBuffer(release);
  res.statusCode = 200;
  res.setHeader('Content-Type', 'application/zip');
  res.setHeader('Content-Disposition', 'attachment; filename="' + release.filename.replace(/[^A-Za-z0-9._-]/g, '_') + '"');
  res.setHeader('Content-Length', String(buffer.length));
  res.setHeader('Cache-Control', 'no-store, max-age=0');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.end(buffer);
}

async function readJsonBody(req) {
  let body = req.body;
  if (Buffer.isBuffer(body)) body = body.toString('utf8');
  if (typeof body === 'string') {
    if (!body.trim()) return {};
    try {
      body = JSON.parse(body);
    } catch (err) {
      return null;
    }
  }
  if (body === undefined || body === null) {
    const chunks = [];
    let length = 0;
    try {
      for await (const chunk of req) {
        const buf = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk);
        length += buf.length;
        if (length > 64 * 1024) return null;
        chunks.push(buf);
      }
    } catch (err) {
      return null;
    }
    const text = Buffer.concat(chunks).toString('utf8');
    if (!text.trim()) return {};
    try {
      body = JSON.parse(text);
    } catch (err) {
      return null;
    }
  }
  if (typeof body !== 'object' || body === null || Array.isArray(body)) return null;
  return body;
}

function sendJson(res, status, obj) {
  const data = Buffer.from(JSON.stringify(obj));
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Content-Length', String(data.length));
  res.setHeader('Cache-Control', 'no-store, max-age=0');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.end(data);
}

function methodNotAllowed(res, allow) {
  res.setHeader('Allow', allow);
  return sendJson(res, 405, { ok: false, code: 'method_not_allowed', error: 'Method not allowed.' });
}

module.exports = {
  PRICE_USD_CENTS,
  b64url,
  b64urlDecode,
  sha256Hex,
  normalizeMachineId,
  normalizeEmail,
  getPaddleConfig,
  paddleRequest,
  signLicense,
  verifyLicenseToken,
  getFriendConfigured,
  verifyFriendCode,
  getRelease,
  getZipBuffer,
  sendZip,
  readJsonBody,
  sendJson,
  methodNotAllowed
};
