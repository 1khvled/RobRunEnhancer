/* Request metadata helpers shared by visitor tracking and admin auth. */
'use strict';

const crypto = require('node:crypto');

function headerValue(req, name) {
  const headers = (req && req.headers) || {};
  const want = String(name).toLowerCase();
  let value = '';
  for (const key of Object.keys(headers)) {
    if (key.toLowerCase() === want) {
      const v = headers[key];
      value = Array.isArray(v) ? v.join(', ') : String(v === undefined || v === null ? '' : v);
      break;
    }
  }
  return value;
}

function getClientIp(req) {
  let ip = headerValue(req, 'x-forwarded-for').split(',')[0].trim();
  if (!ip) ip = headerValue(req, 'x-real-ip').trim();
  if (!ip && req && req.socket && req.socket.remoteAddress) ip = String(req.socket.remoteAddress);
  ip = ip.replace(/^::ffff:/, '').trim();
  if (!/^[0-9a-fA-F:.]{3,45}$/.test(ip)) return '';
  return ip;
}

function sanitizeText(value, max) {
  if (typeof value !== 'string') return '';
  let out = '';
  for (let i = 0; i < value.length; i += 1) {
    const code = value.charCodeAt(i);
    if (code >= 32 && code !== 127) out += value[i];
  }
  return out.trim().slice(0, max);
}

function safeDecode(value) {
  try { return decodeURIComponent(value); } catch (err) { return value; }
}

function getGeo(req) {
  return {
    country: sanitizeText(headerValue(req, 'x-vercel-ip-country'), 8).toUpperCase() || '',
    region: sanitizeText(safeDecode(headerValue(req, 'x-vercel-ip-country-region')), 64) || '',
    city: sanitizeText(safeDecode(headerValue(req, 'x-vercel-ip-city')), 96) || ''
  };
}

function parseUserAgent(uaRaw) {
  const ua = String(uaRaw || '');
  const r = { device: 'desktop', browser: 'Other', os: 'Other' };
  if (!ua) { r.device = 'unknown'; r.browser = 'unknown'; r.os = 'unknown'; return r; }
  if (/bot|crawl|spider|slurp|bingpreview|facebookexternalhit|embedly|quora link preview|pinterest|vkshare|w3c_validator|curl\/|wget\/|python-|go-http-client|headless|monitor|uptime|ahrefs|semrush|mj12|dotbot|petalbot/i.test(ua)) {
    r.device = 'bot';
  } else if (/ipad|tablet|playbook|silk/i.test(ua) || (/android/i.test(ua) && !/mobile/i.test(ua))) {
    r.device = 'tablet';
  } else if (/mobi|iphone|ipod|android.*mobile|windows phone|blackberry|opera mini|iemobile/i.test(ua)) {
    r.device = 'mobile';
  }
  if (/Edg(e|A|iOS)?\//i.test(ua)) r.browser = 'Edge';
  else if (/OPR\/|Opera/i.test(ua)) r.browser = 'Opera';
  else if (/SamsungBrowser\//i.test(ua)) r.browser = 'Samsung Internet';
  else if (/Firefox\/|FxiOS\//i.test(ua)) r.browser = 'Firefox';
  else if (/Chrome\/|CriOS\//i.test(ua)) r.browser = 'Chrome';
  else if (/Safari\//i.test(ua)) r.browser = 'Safari';
  else if (/curl\/|wget\//i.test(ua)) r.browser = 'CLI';
  if (/Windows NT/i.test(ua)) r.os = 'Windows';
  else if (/Android/i.test(ua)) r.os = 'Android';
  else if (/iPhone|iPad|iPod/i.test(ua)) r.os = 'iOS';
  else if (/Mac OS X|Macintosh/i.test(ua)) r.os = 'macOS';
  else if (/CrOS/i.test(ua)) r.os = 'ChromeOS';
  else if (/Linux/i.test(ua)) r.os = 'Linux';
  return r;
}

/* Daily-rotating, keyed pseudonym for a client (never the raw IP). */
function visitorHash(req) {
  const secret = (process.env.ADMIN_SESSION_SECRET || '').trim();
  if (secret.length < 32) return null;
  const ip = getClientIp(req);
  const ua = headerValue(req, 'user-agent').slice(0, 300);
  if (!ip && !ua) return null;
  const day = new Date().toISOString().slice(0, 10);
  return crypto.createHmac('sha256', secret).update('rr-visit-v1|' + day + '|' + ip + '|' + ua).digest('hex').slice(0, 32);
}

/* External referrer only: scheme+host+path, query stripped, same-host ignored. */
function referrerInfo(req, raw) {
  const out = { referrer: '', host: '' };
  if (typeof raw !== 'string' || !raw || raw.length > 600) return out;
  let u;
  try { u = new URL(raw); } catch (err) { return out; }
  if (u.protocol !== 'https:' && u.protocol !== 'http:') return out;
  const ownHost = (headerValue(req, 'x-forwarded-host') || headerValue(req, 'host')).split(',')[0].trim().toLowerCase();
  const host = u.hostname.toLowerCase().slice(0, 100);
  if (ownHost && (u.host.toLowerCase() === ownHost || host === ownHost.split(':')[0])) return out;
  out.host = host;
  out.referrer = (u.origin + u.pathname).slice(0, 240);
  return out;
}

module.exports = {
  headerValue,
  getClientIp,
  sanitizeText,
  getGeo,
  parseUserAgent,
  visitorHash,
  referrerInfo
};
