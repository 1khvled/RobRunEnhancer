/* Admin authentication for the unlisted admin panel.
 * Env: ADMIN_PASSWORD_HASH = sha256 hex of "RR-ADMIN-v1|" + password
 *      ADMIN_SESSION_SECRET = >= 32 chars, HMAC key for the HttpOnly session cookie.
 */
'use strict';

const crypto = require('node:crypto');
const { headerValue, visitorHash, getClientIp } = require('./_track');

const COOKIE_NAME = 'rr_admin';
const SESSION_TTL = 12 * 3600;
const LOGIN_WINDOW_MS = 10 * 60 * 1000;
const LOGIN_MAX_FAILS = 8;
const loginFails = new Map();

function b64url(buf) {
  return Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function adminConfigured() {
  const hash = (process.env.ADMIN_PASSWORD_HASH || '').trim();
  const secret = (process.env.ADMIN_SESSION_SECRET || '').trim();
  return /^[0-9a-f]{64}$/i.test(hash) && secret.length >= 32;
}

function getSecret() {
  const secret = (process.env.ADMIN_SESSION_SECRET || '').trim();
  return secret.length >= 32 ? secret : '';
}

function verifyPassword(password) {
  if (typeof password !== 'string' || !password || password.length > 256) return false;
  const expected = (process.env.ADMIN_PASSWORD_HASH || '').trim().toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(expected)) return false;
  const got = crypto.createHash('sha256').update('RR-ADMIN-v1|' + password, 'utf8').digest();
  return crypto.timingSafeEqual(got, Buffer.from(expected, 'hex'));
}

function hmac(payloadPart) {
  return b64url(crypto.createHmac('sha256', getSecret()).update('rr-admin-session|' + payloadPart).digest());
}

function createSession() {
  const now = Math.floor(Date.now() / 1000);
  const exp = now + SESSION_TTL;
  const payload = b64url(Buffer.from(JSON.stringify({ iat: now, exp, n: crypto.randomBytes(12).toString('hex') }), 'utf8'));
  return { token: payload + '.' + hmac(payload), exp };
}

function verifySessionToken(token) {
  if (typeof token !== 'string' || !token || token.length > 512) return null;
  const secret = getSecret();
  if (!secret) return null;
  const parts = token.split('.');
  if (parts.length !== 2 || !parts[0] || !parts[1]) return null;
  const expected = hmac(parts[0]);
  const a = Buffer.from(parts[1]);
  const b = Buffer.from(expected);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
  let obj = null;
  try { obj = JSON.parse(Buffer.from(parts[0], 'base64').toString('utf8')); } catch (err) { return null; }
  if (!obj || typeof obj.exp !== 'number' || typeof obj.iat !== 'number') return null;
  const now = Math.floor(Date.now() / 1000);
  if (obj.exp <= now || obj.iat > now + 120) return null;
  return obj;
}

function parseCookies(req) {
  const out = {};
  const raw = headerValue(req, 'cookie');
  if (!raw) return out;
  for (const part of raw.split(';')) {
    const eq = part.indexOf('=');
    if (eq <= 0) continue;
    const name = part.slice(0, eq).trim();
    if (name) out[name] = part.slice(eq + 1).trim();
  }
  return out;
}

function getAdminSession(req) {
  const cookies = parseCookies(req);
  return verifySessionToken(cookies[COOKIE_NAME]);
}

function isHttps(req) {
  const proto = headerValue(req, 'x-forwarded-proto').split(',')[0].trim().toLowerCase();
  if (proto) return proto === 'https';
  const host = (headerValue(req, 'x-forwarded-host') || headerValue(req, 'host')).split(',')[0].trim().toLowerCase();
  return Boolean(host) && host !== 'localhost' && !host.startsWith('localhost:') && !host.startsWith('127.0.0.1');
}

function sessionCookie(req, token, maxAge) {
  let cookie = COOKIE_NAME + '=' + token + '; Path=/; HttpOnly; SameSite=Strict; Max-Age=' + maxAge;
  if (isHttps(req)) cookie += '; Secure';
  return cookie;
}

function clearCookie(req) {
  return sessionCookie(req, '', 0);
}

function sameOrigin(req) {
  const origin = headerValue(req, 'origin');
  if (!origin) return true;
  const host = (headerValue(req, 'x-forwarded-host') || headerValue(req, 'host')).split(',')[0].trim().toLowerCase();
  try {
    const u = new URL(origin);
    return Boolean(host) && u.host.toLowerCase() === host;
  } catch (err) {
    return false;
  }
}

function loginKey(req) {
  return visitorHash(req) || getClientIp(req) || 'unknown';
}

function loginBlocked(req) {
  const key = loginKey(req);
  const ent = loginFails.get(key);
  if (!ent) return false;
  const now = Date.now();
  if (now - ent.first > LOGIN_WINDOW_MS) { loginFails.delete(key); return false; }
  return ent.count >= LOGIN_MAX_FAILS;
}

function noteLoginFail(req) {
  const key = loginKey(req);
  const now = Date.now();
  const ent = loginFails.get(key);
  if (!ent || now - ent.first > LOGIN_WINDOW_MS) loginFails.set(key, { first: now, count: 1 });
  else ent.count += 1;
  if (loginFails.size > 4000) {
    for (const [k, v] of loginFails) {
      if (now - v.first > LOGIN_WINDOW_MS) loginFails.delete(k);
    }
  }
}

function clearLoginFails(req) {
  loginFails.delete(loginKey(req));
}

module.exports = {
  COOKIE_NAME,
  SESSION_TTL,
  adminConfigured,
  verifyPassword,
  createSession,
  verifySessionToken,
  getAdminSession,
  sessionCookie,
  clearCookie,
  sameOrigin,
  loginBlocked,
  noteLoginFail,
  clearLoginFails
};
