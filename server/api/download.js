'use strict';
const {
  readJsonBody,
  sendJson,
  methodNotAllowed,
  verifyFriendCode,
  verifyLicenseToken,
  getRelease,
  sendZip
} = require('./_common');
const { recordDownload } = require('./_db');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return methodNotAllowed(res, 'POST');
  const body = await readJsonBody(req);
  if (!body) {
    return sendJson(res, 400, { ok: false, code: 'bad_request', error: 'Invalid request body.' });
  }
  const rel = getRelease();
  if (!rel) {
    console.error('[download] Release data is missing from this deployment');
    return sendJson(res, 503, {
      ok: false,
      code: 'release_unavailable',
      error: 'The download is temporarily unavailable. Please try again shortly.'
    });
  }

  const license = typeof body.license === 'string' ? body.license.trim() : '';
  const code = typeof body.code === 'string' ? body.code.trim() : '';

  if (license) {
    const info = verifyLicenseToken(license);
    if (!info) {
      return sendJson(res, 401, {
        ok: false,
        code: 'invalid_license',
        error: 'That license key is not valid. Paste the complete RR1. license key.'
      });
    }
    await recordDownload('license', { machine_id: info.machine_id, order: info.order, bytes: rel.size });
    return sendZip(res, rel);
  }
  if (code) {
    if (!verifyFriendCode(code)) {
      return sendJson(res, 401, {
        ok: false,
        code: 'invalid_code',
        error: 'That friend code is not valid. Check the code with whoever gave it to you.'
      });
    }
    await recordDownload('friend', { bytes: rel.size });
    return sendZip(res, rel);
  }
  return sendJson(res, 400, {
    ok: false,
    code: 'missing_credentials',
    error: 'Enter your friend code or license key to download.'
  });
};
