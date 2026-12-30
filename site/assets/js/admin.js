/* RobRun Enhancer — admin console (unlisted /admin.html).
 * Talks only to /api/admin; the session is an HttpOnly cookie set by the server.
 * Every piece of server data is rendered with textContent / DOM nodes (never innerHTML).
 */
(function () {
  'use strict';

  var doc = document;
  var SVG_NS = 'http://www.w3.org/2000/svg';
  var TABS = ['overview', 'orders', 'licenses', 'visitors', 'events'];
  var ORDER_COLSPAN = 9;
  var LICENSE_COLSPAN = 7;
  var VISIT_COLSPAN = 8;
  var EVENT_COLSPAN = 6;

  var state = {
    tab: 'overview',
    days: 30,
    configured: true,
    overview: null,
    overviewMeta: null,
    orders: { limit: 50, offset: 0, total: null, state: '', q: '' },
    licenses: { limit: 50, offset: 0, total: null, source: '', q: '' },
    visitors: { limit: 50, offset: 0, total: null },
    events: { limit: 50, offset: 0, total: null }
  };
  var toastTimer = null;
  var modalOrder = null;

  /* ---------- tiny DOM helpers ---------- */

  function $(id) { return doc.getElementById(id); }
  function on(id, ev, fn) { var n = $(id); if (n) n.addEventListener(ev, fn); }

  function append(parent, child) {
    if (child === null || child === undefined || child === false) return;
    if (Array.isArray(child)) {
      for (var i = 0; i < child.length; i += 1) append(parent, child[i]);
      return;
    }
    if (typeof child === 'string' || typeof child === 'number') {
      parent.appendChild(doc.createTextNode(String(child)));
      return;
    }
    parent.appendChild(child);
  }

  function el(tag, attrs) {
    var node = doc.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (!Object.prototype.hasOwnProperty.call(attrs, k)) continue;
        var v = attrs[k];
        if (v === null || v === undefined || v === false) continue;
        if (k === 'class') node.className = v;
        else if (k === 'text') node.textContent = String(v);
        else if (k === 'title') node.title = String(v);
        else if (k === 'href') node.setAttribute('href', String(v));
        else if (k === 'target') node.setAttribute('target', String(v));
        else if (k === 'rel') node.setAttribute('rel', String(v));
        else if (k === 'type') node.setAttribute('type', String(v));
        else if (k === 'colspan') node.setAttribute('colspan', String(v));
        else if (k === 'rows') node.setAttribute('rows', String(v));
        else if (k === 'for') node.setAttribute('for', String(v));
        else if (k === 'id') node.id = String(v);
        else if (k === 'value') node.value = String(v);
        else if (k === 'disabled') node.disabled = Boolean(v);
        else if (k === 'readonly') node.readOnly = Boolean(v);
        else if (k === 'placeholder') node.setAttribute('placeholder', String(v));
        else if (k === 'maxlength') node.setAttribute('maxlength', String(v));
        else if (k === 'spellcheck') node.setAttribute('spellcheck', String(v));
        else if (k === 'style') node.style.cssText = String(v);
        else node.setAttribute(k, String(v));
      }
    }
    for (var i = 2; i < arguments.length; i += 1) append(node, arguments[i]);
    return node;
  }

  function svgEl(tag, attrs) {
    var node = doc.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (var k in attrs) {
        if (Object.prototype.hasOwnProperty.call(attrs, k) && attrs[k] !== null && attrs[k] !== undefined) {
          node.setAttribute(k, String(attrs[k]));
        }
      }
    }
    return node;
  }

  /* ---------- formatting ---------- */

  function pad2(n) { return n < 10 ? '0' + n : String(n); }

  function fmtUtc(iso, short) {
    if (!iso) return '—';
    var d = new Date(iso);
    if (isNaN(d.getTime())) return String(iso);
    var s = d.getUTCFullYear() + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate()) + ' ' +
      pad2(d.getUTCHours()) + ':' + pad2(d.getUTCMinutes());
    if (!short) s += ':' + pad2(d.getUTCSeconds());
    return s;
  }
  function fmtUtcTitle(iso) { return iso ? fmtUtc(iso, false) + ' UTC' : ''; }
  function fmtInt(n) { var v = Number(n || 0); return isFinite(v) ? v.toLocaleString('en-US') : '0'; }
  function fmtMoney(n) {
    var v = Number(n || 0);
    if (!isFinite(v)) v = 0;
    return '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function shortHash(s) {
    if (!s) return '';
    var str = String(s);
    if (str.length <= 16) return str;
    return str.slice(0, 10) + '…' + str.slice(-6);
  }
  function truncate(s, n) {
    var str = String(s === null || s === undefined ? '' : s);
    return str.length > n ? str.slice(0, n - 1) + '…' : str;
  }
  function cap(s) {
    var str = String(s || '');
    return str ? str.charAt(0).toUpperCase() + str.slice(1) : '';
  }

  function txNode(txid) {
    if (!txid) return doc.createTextNode('—');
    var s = String(txid);
    var a = el('a', { class: 'admin-link is-mono', target: '_blank', rel: 'noopener noreferrer', title: s, text: shortHash(s) });
    if (/^0x[0-9a-fA-F]{64}$/.test(s)) a.href = 'https://bscscan.com/tx/' + s;
    else if (/^[0-9a-fA-F]{64}$/.test(s)) a.href = 'https://mempool.space/tx/' + s;
    else return doc.createTextNode(s);
    return a;
  }

  function addrNode(addr) {
    if (!addr) return doc.createTextNode('—');
    var s = String(addr);
    var a = el('a', { class: 'admin-link is-mono', target: '_blank', rel: 'noopener noreferrer', title: s, text: s });
    if (/^0x[0-9a-fA-F]{40}$/.test(s)) a.href = 'https://bscscan.com/address/' + s;
    else if (/^(bc1[a-z0-9]{20,60}|[13][a-km-zA-HJ-NP-Z1-9]{25,39})$/.test(s)) a.href = 'https://mempool.space/address/' + s;
    else return doc.createTextNode(s);
    return a;
  }

  var STATE_CLASS = { waiting: 'is-waiting', pending: 'is-pending', confirmed: 'is-confirmed', expired: 'is-expired' };
  function stateBadge(s) {
    return el('span', { class: 'admin-badge ' + (STATE_CLASS[s] || 'is-neutral'), text: String(s || 'unknown') });
  }
  function sourceBadge(s) {
    return el('span', { class: 'admin-badge ' + (s === 'purchase' ? 'is-purchase' : 'is-manual'), text: String(s || 'unknown') });
  }
  var EVENT_CLASS = {
    order_created: 'is-neutral', order_pending: 'is-pending', order_paid: 'is-confirmed', order_expired: 'is-expired',
    license_issued: 'is-confirmed', license_manual: 'is-purchase', license_created: 'is-confirmed',
    download_license: 'is-neutral', download_friend: 'is-neutral',
    admin_login: 'is-neutral', admin_login_failed: 'is-expired'
  };
  function eventBadge(type) {
    return el('span', { class: 'admin-badge ' + (EVENT_CLASS[type] || 'is-neutral'), text: String(type || 'event') });
  }

  /* ---------- toast / modal ---------- */

  function showToast(msg, kind) {
    var t = $('toast');
    if (!t) return;
    t.textContent = msg;
    t.className = 'admin-toast' + (kind === 'ok' ? ' is-ok' : kind === 'error' ? ' is-error' : '');
    t.hidden = false;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, kind === 'error' ? 6500 : 4200);
  }

  function openModal(title, nodes) {
    modalOrder = null;
    $('modalTitle').textContent = title;
    var body = $('modalBody');
    body.textContent = '';
    append(body, nodes);
    $('modal').hidden = false;
    doc.body.classList.add('admin-modal-open');
    var closeBtn = $('modal').querySelector('.admin-modal-close');
    if (closeBtn) closeBtn.focus();
  }

  function closeModal() {
    var m = $('modal');
    if (m) m.hidden = true;
    modalOrder = null;
    doc.body.classList.remove('admin-modal-open');
  }

  /* ---------- API ---------- */

  function api(action, opts) {
    var o = opts || {};
    var url = '/api/admin?action=' + encodeURIComponent(action);
    if (o.params) {
      for (var k in o.params) {
        if (!Object.prototype.hasOwnProperty.call(o.params, k)) continue;
        var pv = o.params[k];
        if (pv === '' || pv === null || pv === undefined) continue;
        url += '&' + encodeURIComponent(k) + '=' + encodeURIComponent(pv);
      }
    }
    var init = { method: o.body !== undefined ? 'POST' : 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (o.body !== undefined) {
      init.headers['Content-Type'] = 'application/json';
      init.body = JSON.stringify(o.body);
    }
    return fetch(url, init).then(function (res) {
      return res.text().then(function (txt) {
        var data = null;
        try { data = txt ? JSON.parse(txt) : null; } catch (e) { data = null; }
        if (res.status === 401 && action !== 'login' && action !== 'me') {
          showLogin('Your session has expired. Sign in again.');
        }
        return { ok: res.ok && !!data && data.ok !== false, status: res.status, data: data || {} };
      });
    }).catch(function () {
      return { ok: false, status: 0, data: { error: 'Network error. Check your connection and try again.' } };
    });
  }
  function errMsg(r, fallback) { return (r && r.data && r.data.error) || fallback || 'Request failed.'; }

  /* ---------- auth / shell ---------- */

  function showLogin(note) {
    var app = $('appView'), login = $('loginView');
    if (app) app.hidden = true;
    if (login) login.hidden = false;
    closeModal();
    var toast = $('toast');
    if (toast) toast.hidden = true;
    var err = $('loginError');
    if (err) { err.hidden = true; err.textContent = ''; }
    var noteEl = $('loginNote');
    if (noteEl) {
      if (note) { noteEl.textContent = note; noteEl.hidden = false; }
      else { noteEl.hidden = true; noteEl.textContent = ''; }
    }
    var pw = $('loginPassword');
    if (pw) { pw.value = ''; pw.focus(); }
  }

  function showApp() {
    var login = $('loginView'), app = $('appView');
    if (login) login.hidden = true;
    if (app) app.hidden = false;
    var h = (location.hash || '').replace(/^#/, '').toLowerCase();
    switchTab(TABS.indexOf(h) >= 0 ? h : state.tab, false);
  }

  function bindLogin() {
    on('loginReveal', 'click', function () {
      var pw = $('loginPassword');
      if (!pw) return;
      var show = pw.type === 'password';
      pw.type = show ? 'text' : 'password';
      $('loginReveal').textContent = show ? 'Hide' : 'Show';
      $('loginReveal').setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    });
    on('loginForm', 'submit', function (e) {
      e.preventDefault();
      var pwInput = $('loginPassword'), errEl = $('loginError'), btn = $('loginSubmit'), noteEl = $('loginNote');
      var password = pwInput ? pwInput.value : '';
      if (errEl) { errEl.hidden = true; errEl.textContent = ''; }
      if (noteEl) noteEl.hidden = true;
      if (!password) {
        if (errEl) { errEl.textContent = 'Enter the admin password.'; errEl.hidden = false; }
        if (pwInput) pwInput.focus();
        return;
      }
      if (!state.configured) {
        if (errEl) { errEl.textContent = 'Admin access is not configured on this deployment (ADMIN_PASSWORD_HASH is missing).'; errEl.hidden = false; }
        return;
      }
      if (btn) { btn.disabled = true; btn.textContent = 'Signing in…'; }
      api('login', { body: { password: password } }).then(function (r) {
        if (btn) { btn.disabled = false; btn.textContent = 'Sign in'; }
        if (!r.ok) {
          if (errEl) { errEl.textContent = errMsg(r, 'Sign in failed.'); errEl.hidden = false; }
          return;
        }
        if (pwInput) pwInput.value = '';
        showApp();
      });
    });
  }

  function bindChrome() {
    var tabs = $('adminTabs');
    if (tabs) {
      tabs.addEventListener('click', function (e) {
        var btn = e.target.closest ? e.target.closest('.admin-tab') : null;
        if (!btn) return;
        var tab = btn.getAttribute('data-tab');
        if (TABS.indexOf(tab) >= 0) switchTab(tab, false);
      });
    }
    on('refreshBtn', 'click', function () { loadTab(state.tab); });
    on('logoutBtn', 'click', function () {
      api('logout', { body: {} }).then(function () {
        state.overview = null;
        state.overviewMeta = null;
        showLogin('');
        showToast('Signed out.', 'ok');
      });
    });
    on('rangeSelect', 'change', function () {
      var val = Number($('rangeSelect').value);
      state.days = isFinite(val) && val > 0 ? val : 30;
      if (state.tab === 'overview') loadOverview();
    });
    window.addEventListener('hashchange', function () {
      var app = $('appView');
      if (!app || app.hidden) return;
      var h = (location.hash || '').replace(/^#/, '').toLowerCase();
      if (TABS.indexOf(h) >= 0 && h !== state.tab) switchTab(h, true);
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && $('modal') && !$('modal').hidden) closeModal();
    });
    var modal = $('modal');
    if (modal) {
      modal.addEventListener('click', function (e) {
        var t = e.target;
        if (t && t.getAttribute && t.getAttribute('data-close-modal') !== null) closeModal();
      });
    }
  }

  function switchTab(tab, noHash) {
    if (TABS.indexOf(tab) < 0) tab = 'overview';
    state.tab = tab;
    var btns = doc.querySelectorAll('.admin-tab');
    for (var i = 0; i < btns.length; i += 1) {
      var active = btns[i].getAttribute('data-tab') === tab;
      btns[i].classList.toggle('is-active', active);
      if (active) btns[i].setAttribute('aria-current', 'page');
      else btns[i].removeAttribute('aria-current');
    }
    var panels = doc.querySelectorAll('.admin-panel');
    for (var j = 0; j < panels.length; j += 1) {
      panels[j].hidden = panels[j].getAttribute('data-panel') !== tab;
    }
    if (!noHash && location.hash !== '#' + tab) {
      try { history.replaceState(null, '', '#' + tab); } catch (err) { location.hash = tab; }
    }
    loadTab(tab);
  }

  function loadTab(tab) {
    if (tab === 'overview') return loadOverview();
    if (tab === 'orders') return loadOrders();
    if (tab === 'licenses') return loadLicenses();
    if (tab === 'visitors') return loadVisitors();
    if (tab === 'events') return loadEvents();
    return null;
  }

  /* ---------- tables / pager ---------- */

  function setTableMessage(tbody, colspan, msg) {
    if (!tbody) return;
    tbody.textContent = '';
    tbody.appendChild(el('tr', null, el('td', { colspan: colspan, class: 'admin-empty', text: msg })));
  }

  function renderPager(container, offset, limit, total, rowsLen, onPage) {
    if (!container) return;
    container.textContent = '';
    var from = rowsLen ? offset + 1 : 0;
    var to = offset + rowsLen;
    var knownTotal = typeof total === 'number';
    var totalTxt = knownTotal ? total : to;
    container.appendChild(el('span', { text: 'Showing ' + fmtInt(from) + '–' + fmtInt(to) + ' of ' + fmtInt(totalTxt) }));
    var prev = el('button', { type: 'button', class: 'admin-btn-xs', text: 'Prev', disabled: offset <= 0 });
    var next = el('button', { type: 'button', class: 'admin-btn-xs', text: 'Next', disabled: knownTotal ? (offset + limit >= total) : (rowsLen < limit) });
    prev.addEventListener('click', function () { onPage(Math.max(0, offset - limit)); });
    next.addEventListener('click', function () { onPage(offset + limit); });
    container.appendChild(el('div', { class: 'admin-pager-btns' }, prev, next));
  }

  /* ---------- overview ---------- */

  function statCard(label, value, sub, cls) {
    return el('div', { class: 'admin-stat' + (cls ? ' ' + cls : '') },
      el('span', { text: label }),
      el('b', { text: value }),
      el('small', { text: sub || '' }));
  }

  function loadOverview() {
    return api('overview', { params: { days: state.days } }).then(function (r) {
      if (!r.ok) { showToast(errMsg(r, 'Could not load the overview.'), 'error'); return; }
      state.overview = r.data.stats || {};
      state.overviewMeta = r.data.meta || {};
      renderOverview();
    });
  }

  function renderOverview() {
    var s = state.overview || {};
    var meta = state.overviewMeta || {};
    var v = s.visits || {}, o = s.orders || {}, l = s.licenses || {};

    var statsBox = $('ovStats');
    statsBox.textContent = '';
    append(statsBox, [
      statCard('Unique visitors', fmtInt(v.unique), fmtInt(v.unique_today) + ' today · ' + fmtInt(s.days) + 'd window', 'is-primary'),
      statCard('Page views', fmtInt(v.total), fmtInt(v.today) + ' today', ''),
      statCard('Orders', fmtInt(o.total), fmtInt(o.in_window) + ' in ' + fmtInt(s.days) + 'd', ''),
      statCard('Paid orders', fmtInt(o.paid), fmtInt(o.paid_today) + ' today', 'is-success'),
      statCard('Revenue', fmtMoney(o.revenue_usd), 'confirmed orders', 'is-success'),
      statCard('Licenses', fmtInt(l.total), fmtInt(l.purchase) + ' purchase · ' + fmtInt(l.manual) + ' manual', ''),
      statCard('Open orders', fmtInt(o.open), fmtInt(o.expired) + ' expired', 'is-accent')
    ]);

    if ($('ovVisitsMeta')) $('ovVisitsMeta').textContent = 'Bars: views · line: unique · last ' + fmtInt(s.days) + ' days';
    renderVisitsChart($('ovVisitsChart'), s.daily_visits || []);
    if ($('ovOrdersMeta')) $('ovOrdersMeta').textContent = 'Purple: created · green: paid · last ' + fmtInt(s.days) + ' days';
    renderOrdersChart($('ovOrdersChart'), s.daily_orders || []);

    renderRank($('ovPages'), (s.top_pages || []).map(function (x) {
      return { name: x.path, value: fmtInt(x.views) + ' views', sub: fmtInt(x.visitors) + ' unique', weight: x.views };
    }), 'No page views in this period yet.');
    renderRank($('ovRefs'), (s.top_referrers || []).map(function (x) {
      return { name: x.referrer === '(direct)' ? 'Direct / none' : x.referrer, value: fmtInt(x.views) + ' views', weight: x.views };
    }), 'No referrers in this period yet.');
    renderRank($('ovGeo'), (s.countries || []).map(function (x) {
      return { name: x.country === '??' ? 'Unknown' : x.country, value: fmtInt(x.views) + ' views', weight: x.views };
    }), 'No country data yet.');

    if ($('ovDevices')) {
      var dev = (s.devices || []).map(function (d) { return cap(d.device) + ' ' + fmtInt(d.views); });
      $('ovDevices').textContent = dev.length ? dev.join(' · ') : '';
    }

    var recent = s.recent_paid || [];
    var recentBox = $('ovRecent');
    recentBox.textContent = '';
    if (!recent.length) {
      recentBox.appendChild(el('div', { class: 'admin-empty', text: 'No paid orders yet.' }));
    } else {
      var tbody = el('tbody');
      recent.forEach(function (row) {
        var tr = el('tr', { class: 'is-clickable', title: 'Open order details' },
          el('td', null, el('span', { class: 'is-mono', text: row.id })),
          el('td', null, el('span', { class: 'is-mono', text: row.machine_id || '—' })),
          el('td', { text: String(row.coin || '').toUpperCase() }),
          el('td', null, el('span', { class: 'is-mono', text: row.amount || '—' })),
          el('td', null, txNode(row.txid)),
          el('td', { class: 'is-nowrap', title: fmtUtcTitle(row.paid_at), text: fmtUtc(row.paid_at, true) })
        );
        tr.addEventListener('click', function () { openOrderById(row.id); });
        tbody.appendChild(tr);
      });
      recentBox.appendChild(el('div', { class: 'admin-table-wrap' }, el('table', { class: 'admin-table' },
        el('thead', null, el('tr', null,
          el('th', { text: 'Order' }), el('th', { text: 'Machine ID' }), el('th', { text: 'Coin' }),
          el('th', { text: 'Amount' }), el('th', { text: 'Tx' }), el('th', { text: 'Paid (UTC)' }))),
        tbody)));
    }

    var evBox = $('ovEvents');
    evBox.textContent = '';
    var evs = s.events || [];
    if (!evs.length) evBox.appendChild(el('span', { class: 'admin-muted', text: 'No events recorded yet.' }));
    else evs.forEach(function (x) {
      var b = el('button', { type: 'button', class: 'admin-chip', title: 'Open in Events' },
        el('b', { text: fmtInt(x.count) }), ' ' + String(x.type));
      b.addEventListener('click', function () { openEventsFor(x.type); });
      evBox.appendChild(b);
    });

    var kv = $('ovMeta');
    kv.textContent = '';
    var rel = meta.release;
    var checkout = meta.checkout || {};
    var coins = (checkout.coins || []).filter(function (c) { return c.available; }).map(function (c) { return c.symbol || c.id; });
    var pairs = [
      ['Release', rel ? ('v' + rel.version + ' · build ' + rel.build) : 'Release metadata missing'],
      ['Archive', rel ? (rel.filename + ' · ' + fmtInt(Math.round(Number(rel.size || 0) / 1024)) + ' KB') : '—'],
      ['Archive SHA-256', rel ? rel.sha256 : '—'],
      ['Checkout', checkout.configured ? ('Configured · ' + fmtMoney(checkout.price_usd) + ' · ' + coins.join(', ')) : 'Not configured — wallet address missing'],
      ['Database', 'Connected (Supabase Postgres · RLS locked)'],
      ['Admin session', 'Signed in · HttpOnly cookie'],
      ['Overview range', fmtInt(s.days) + ' days'],
      ['Generated', meta.now ? fmtUtc(meta.now, false) + ' UTC' : '—']
    ];
    pairs.forEach(function (pair) {
      kv.appendChild(el('div', null, el('dt', { text: pair[0] }), el('dd', { text: pair[1] === '' || pair[1] === null || pair[1] === undefined ? '—' : String(pair[1]) })));
    });
    if ($('ovGenerated')) $('ovGenerated').textContent = meta.now ? ('Updated ' + fmtUtc(meta.now, true) + ' UTC') : '';
  }

  function renderRank(listEl, items, emptyText) {
    if (!listEl) return;
    listEl.textContent = '';
    if (!items.length) {
      listEl.appendChild(el('li', { class: 'admin-empty', text: emptyText || 'No data yet.' }));
      return;
    }
    var max = 1;
    items.forEach(function (it) { if ((Number(it.weight) || 0) > max) max = Number(it.weight); });
    items.forEach(function (it) {
      var pct = Math.max(2, Math.round(((Number(it.weight) || 0) / max) * 100));
      listEl.appendChild(el('li', null,
        el('div', { class: 'admin-rank-row' },
          el('span', { class: 'admin-rank-name', text: it.name, title: it.name }),
          el('span', { class: 'admin-rank-num', text: it.sub ? it.value + ' · ' + it.sub : it.value })),
        el('div', { class: 'admin-rank-bar' }, el('i', { style: 'width:' + pct + '%' }))));
    });
  }

  /* ---------- SVG charts (no libraries) ---------- */

  var CH_W = 600, CH_H = 190, CH_L = 38, CH_R = 10, CH_T = 12, CH_B = 26;

  function chartBase(box, aria) {
    box.textContent = '';
    var svg = svgEl('svg', { viewBox: '0 0 ' + CH_W + ' ' + CH_H, role: 'img', 'aria-label': aria });
    return svg;
  }

  function chartGrid(svg, maxV) {
    var plotH = CH_H - CH_T - CH_B, base = CH_T + plotH, plotW = CH_W - CH_L - CH_R;
    for (var g = 0; g <= 2; g += 1) {
      var gy = base - (plotH * g / 2);
      svg.appendChild(svgEl('line', { x1: CH_L, y1: gy, x2: CH_L + plotW, y2: gy, class: 'chart-grid' }));
      var lbl = svgEl('text', { x: CH_L - 7, y: gy + 4, 'text-anchor': 'end', class: 'chart-label' });
      lbl.textContent = String(Math.round(maxV * g / 2));
      svg.appendChild(lbl);
    }
  }

  function chartXLabels(svg, series, cxAt) {
    var n = series.length;
    var step = Math.max(1, Math.ceil(n / 7));
    for (var i = 0; i < n; i += 1) {
      var show = i === 0 || i === n - 1 || (i % step === 0 && n - 1 - i >= step / 2);
      if (!show) continue;
      var t = svgEl('text', { x: cxAt(i), y: CH_H - 7, 'text-anchor': i === 0 ? 'start' : (i === n - 1 ? 'end' : 'middle'), class: 'chart-label' });
      t.textContent = String(series[i].day || '').slice(5);
      svg.appendChild(t);
    }
  }

  function renderVisitsChart(box, series) {
    if (!box) return;
    if (!series || !series.length) {
      box.textContent = '';
      box.appendChild(el('div', { class: 'chart-empty', text: 'No visits recorded in this period yet.' }));
      return;
    }
    var plotW = CH_W - CH_L - CH_R, plotH = CH_H - CH_T - CH_B, base = CH_T + plotH;
    var n = series.length;
    var maxV = 1;
    series.forEach(function (d) { if (Number(d.views) > maxV) maxV = Number(d.views); });
    var svg = chartBase(box, 'Page views and unique visitors per day');
    chartGrid(svg, maxV);
    var slot = plotW / n;
    var barW = Math.max(1.5, Math.min(22, slot * 0.62));
    var pts = [];
    series.forEach(function (d, i) {
      var cx = CH_L + slot * (i + 0.5);
      var views = Number(d.views) || 0;
      var uniq = Number(d.visitors) || 0;
      var h = (views / maxV) * plotH;
      var bar = svgEl('rect', {
        x: cx - barW / 2, y: base - h, width: barW, height: Math.max(h, views > 0 ? 1.5 : 0),
        rx: barW > 5 ? 2 : 0, class: 'chart-bar chart-bar-visits' + (views === maxV && maxV > 0 ? ' is-strong' : '')
      });
      var title = svgEl('title');
      title.textContent = d.day + ': ' + fmtInt(views) + ' views, ' + fmtInt(uniq) + ' unique';
      bar.appendChild(title);
      svg.appendChild(bar);
      pts.push([cx, base - (uniq / maxV) * plotH]);
    });
    if (n > 1) {
      var poly = svgEl('polyline', {
        fill: 'none', stroke: '#6ee7b7', 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round',
        points: pts.map(function (p) { return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ')
      });
      svg.appendChild(poly);
    }
    if (n <= 45) {
      pts.forEach(function (p, i) {
        var c = svgEl('circle', { cx: p[0], cy: p[1], r: 2.4, fill: '#6ee7b7' });
        var tt = svgEl('title');
        tt.textContent = series[i].day + ': ' + fmtInt(series[i].visitors) + ' unique';
        c.appendChild(tt);
        svg.appendChild(c);
      });
    }
    chartXLabels(svg, series, function (i) { return CH_L + slot * (i + 0.5); });
    box.appendChild(svg);
  }

  function renderOrdersChart(box, series) {
    if (!box) return;
    if (!series || !series.length) {
      box.textContent = '';
      box.appendChild(el('div', { class: 'chart-empty', text: 'No orders in this period yet.' }));
      return;
    }
    var plotW = CH_W - CH_L - CH_R, plotH = CH_H - CH_T - CH_B, base = CH_T + plotH;
    var n = series.length;
    var maxV = 1;
    series.forEach(function (d) {
      if (Number(d.created) > maxV) maxV = Number(d.created);
      if (Number(d.paid) > maxV) maxV = Number(d.paid);
    });
    var svg = chartBase(box, 'Orders created and paid per day');
    chartGrid(svg, maxV);
    var slot = plotW / n;
    var group = slot * 0.78;
    var bw = Math.max(1, Math.min(9, (group - 1.5) / 2));
    series.forEach(function (d, i) {
      var cx = CH_L + slot * (i + 0.5);
      var created = Number(d.created) || 0, paid = Number(d.paid) || 0;
      var hc = (created / maxV) * plotH, hp = (paid / maxV) * plotH;
      var tip = d.day + ': ' + fmtInt(created) + ' created, ' + fmtInt(paid) + ' paid';
      var b1 = svgEl('rect', {
        x: cx - bw - 0.75, y: base - hc, width: bw, height: Math.max(hc, created > 0 ? 1.5 : 0),
        rx: bw > 5 ? 2 : 0, class: 'chart-bar chart-bar-created'
      });
      var t1 = svgEl('title'); t1.textContent = tip; b1.appendChild(t1); svg.appendChild(b1);
      var b2 = svgEl('rect', {
        x: cx + 0.75, y: base - hp, width: bw, height: Math.max(hp, paid > 0 ? 1.5 : 0),
        rx: bw > 5 ? 2 : 0, class: 'chart-bar chart-bar-paid'
      });
      var t2 = svgEl('title'); t2.textContent = tip; b2.appendChild(t2); svg.appendChild(b2);
    });
    chartXLabels(svg, series, function (i) { return CH_L + slot * (i + 0.5); });
    box.appendChild(svg);
  }

  /* ---------- orders ---------- */

  function loadOrders() {
    var st = state.orders;
    var tbody = $('ordersBody');
    setTableMessage(tbody, ORDER_COLSPAN, 'Loading orders…');
    return api('orders', { params: { limit: st.limit, offset: st.offset, state: st.state, q: st.q } }).then(function (r) {
      if (!r.ok) {
        setTableMessage(tbody, ORDER_COLSPAN, 'Could not load orders.');
        showToast(errMsg(r, 'Could not load orders.'), 'error');
        return;
      }
      var rows = r.data.orders || [];
      st.total = typeof r.data.total === 'number' ? r.data.total : rows.length;
      tbody.textContent = '';
      if (!rows.length) {
        setTableMessage(tbody, ORDER_COLSPAN, st.q || st.state ? 'No orders match these filters.' : 'No orders yet. Orders appear here as soon as a checkout is started.');
      } else {
        rows.forEach(function (o) { tbody.appendChild(orderRow(o)); });
      }
      renderPager($('ordersPager'), st.offset, st.limit, st.total, rows.length, function (off) { st.offset = off; loadOrders(); });
    });
  }

  function orderRow(o) {
    var actions = el('div', { class: 'admin-actions' });
    var det = el('button', { type: 'button', class: 'admin-btn-xs', text: 'Details' });
    det.addEventListener('click', function (e) { e.stopPropagation(); openOrderModal(o); });
    actions.appendChild(det);
    if (!(o.state === 'confirmed' && o.license_id)) {
      var sync = el('button', { type: 'button', class: 'admin-btn-xs is-primary', text: 'Sync' });
      sync.addEventListener('click', function (e) { e.stopPropagation(); syncOneOrder(o, sync); });
      actions.appendChild(sync);
    }
    var licCell = o.license_id
      ? el('td', null, el('span', { class: 'admin-badge is-confirmed', text: 'Issued' }), el('span', { class: 'is-sub', title: fmtUtcTitle(o.license_issued_at), text: fmtUtc(o.license_issued_at, true) }))
      : el('td', { class: 'is-muted', text: '—' });

    var tr = el('tr', { class: 'is-clickable' },
      el('td', { class: 'is-nowrap', title: fmtUtcTitle(o.created_at), text: fmtUtc(o.created_at, true) }),
      el('td', null, el('span', { class: 'is-mono', text: o.id })),
      el('td', null, el('span', { class: 'is-mono', text: o.machine_id || '—' })),
      el('td', null, String(o.coin || '').toUpperCase(), o.network ? el('span', { class: 'is-sub', text: o.network }) : null),
      el('td', null, el('span', { class: 'is-mono', text: String(o.amount || '') }), el('span', { class: 'is-sub', text: fmtMoney(Number(o.usd_cents || 0) / 100) })),
      el('td', null, stateBadge(o.state), el('span', { class: 'is-sub', text: fmtInt(o.confirmations) + '/' + fmtInt(o.required_confirmations) + ' conf' })),
      el('td', null, txNode(o.txid)),
      licCell,
      el('td', null, actions));
    tr.addEventListener('click', function () { openOrderModal(o); });
    return tr;
  }

  function syncSummary(res) {
    var bits = ['Order ' + String(res.id || '').slice(0, 8) + '…: ' + (res.state || res.error || 'unknown')];
    if (typeof res.confirmations === 'number') bits.push(fmtInt(res.confirmations) + '/' + fmtInt(res.required) + ' confirmations');
    if (res.license_issued) bits.push('license issued');
    else if (res.license_reused) bits.push('license already issued');
    if (res.unchanged) bits.push('no change');
    return bits.join(' · ');
  }

  function syncOneOrder(o, btn) {
    if (btn) { btn.disabled = true; btn.textContent = 'Syncing…'; }
    api('sync_order', { body: { id: o.id } }).then(function (r) {
      if (btn) { btn.disabled = false; btn.textContent = 'Sync'; }
      if (!r.ok) { showToast(errMsg(r, 'Could not check this order right now.'), 'error'); return; }
      var res = r.data.result || {};
      showToast(syncSummary(res), res.error ? 'error' : 'ok');
      loadOrders();
      if (state.overview) loadOverview();
    });
  }

  function syncOpenOrders() {
    var btn = $('ordersSyncBtn');
    if (!btn || btn.disabled) return;
    var label = btn.textContent;
    btn.disabled = true;
    btn.textContent = 'Checking blockchain…';
    api('sync_orders', { body: { limit: 4 } }).then(function (r) {
      btn.disabled = false;
      btn.textContent = label;
      if (!r.ok) { showToast(errMsg(r, 'Sync failed.'), 'error'); return; }
      var d = r.data || {};
      var issued = 0;
      (d.results || []).forEach(function (x) { if (x.license_issued) issued += 1; });
      var msg = 'Checked ' + fmtInt(d.checked) + ' open order' + (Number(d.checked) === 1 ? '' : 's');
      if (d.expired) msg += ' · ' + fmtInt(d.expired) + ' expired';
      if (issued) msg += ' · ' + issued + ' license' + (issued === 1 ? '' : 's') + ' issued';
      msg += ' · ' + fmtInt(d.remaining) + ' still open';
      if (d.chain_down) msg += ' · blockchain unreachable, try again shortly';
      showToast(msg, d.chain_down ? 'error' : 'ok');
      loadOrders();
      if (state.overview) loadOverview();
    });
  }

  function detailGrid() {
    var dl = el('dl', { class: 'admin-detail-grid' });
    return {
      dl: dl,
      kv: function (label, value, wide) {
        var dd = el('dd');
        if (value === null || value === undefined || value === '') dd.textContent = '—';
        else if (typeof value === 'object' && value.nodeType) dd.appendChild(value);
        else dd.textContent = String(value);
        dl.appendChild(el('div', { class: wide ? 'is-wide' : '' }, el('dt', { text: label }), dd));
      }
    };
  }

  function openOrderModal(o) {
    modalOrder = o;
    var g = detailGrid();
    var amountNode = el('span', null, el('span', { class: 'is-mono', text: String(o.amount || '') + ' ' + String(o.coin || '').toUpperCase() }), ' (' + fmtMoney(Number(o.usd_cents || 0) / 100) + ')');
    var stateNode = el('span', null, stateBadge(o.state), ' ' + fmtInt(o.confirmations) + ' / ' + fmtInt(o.required_confirmations) + ' confirmations');
    var licNode = o.license_id
      ? el('span', null, el('span', { class: 'admin-badge is-confirmed', text: 'Issued' }), ' ' + fmtUtc(o.license_issued_at, false) + ' UTC')
      : el('span', { class: 'admin-badge is-waiting', text: 'Not issued' });

    g.kv('Order ID', o.id);
    g.kv('State', stateNode);
    g.kv('Machine ID', el('span', { class: 'is-mono', text: o.machine_id || '—' }));
    g.kv('Coin / network', String(o.coin || '').toUpperCase() + (o.network ? ' · ' + o.network : ''));
    g.kv('Amount', amountNode);
    g.kv('Rate', o.rate);
    g.kv('Pay-to address', addrNode(o.address), true);
    g.kv('Transaction', txNode(o.txid), true);
    g.kv('Tx reference', o.tx_ref);
    g.kv('License', licNode);
    g.kv('Paid at', o.paid_at ? fmtUtc(o.paid_at, false) + ' UTC' : '—');
    g.kv('Created', fmtUtc(o.created_at, false) + ' UTC');
    g.kv('Updated', fmtUtc(o.updated_at, false) + ' UTC');
    g.kv('Expires', o.expires_at ? fmtUtc(o.expires_at, false) + ' UTC' : '—');
    g.kv('Grace until', o.grace_until ? fmtUtc(o.grace_until, false) + ' UTC' : '—');
    g.kv('Country', o.country);
    g.kv('Referrer', o.referrer);
    g.kv('Visitor ID', o.ip_hash);
    g.kv('User agent', o.user_agent, true);

    var noteArea = el('textarea', { class: 'admin-note-edit', id: 'orderNote', rows: 3, placeholder: 'Private note about this order (only visible here)', maxlength: 300 });
    noteArea.value = o.note || '';
    var saveBtn = el('button', { type: 'button', class: 'admin-btn-xs', text: 'Save note' });
    saveBtn.addEventListener('click', function () {
      saveBtn.disabled = true;
      api('order_note', { body: { id: o.id, note: noteArea.value } }).then(function (r) {
        saveBtn.disabled = false;
        if (!r.ok) { showToast(errMsg(r, 'Could not save the note.'), 'error'); return; }
        o.note = noteArea.value.trim();
        showToast('Note saved.', 'ok');
        loadOrders();
      });
    });
    var syncBtn = el('button', { type: 'button', class: 'admin-btn-xs is-primary', text: 'Check payment now' });
    syncBtn.addEventListener('click', function () {
      if (syncBtn.disabled) return;
      syncBtn.disabled = true;
      syncBtn.textContent = 'Checking…';
      api('sync_order', { body: { id: o.id } }).then(function (r) {
        syncBtn.disabled = false;
        syncBtn.textContent = 'Check payment now';
        if (!r.ok) { showToast(errMsg(r, 'Could not check this order right now.'), 'error'); return; }
        var res = r.data.result || {};
        showToast(syncSummary(res), 'ok');
        loadOrders();
        if (state.overview) loadOverview();
        openOrderById(o.id);
      });
    });

    var noteBlock = el('div', null,
      el('label', { class: 'admin-label', for: 'orderNote', text: 'Private note' }),
      noteArea,
      el('div', { class: 'admin-detail-actions', style: 'margin-top:10px' }, saveBtn, syncBtn));

    openModal('Order ' + String(o.id || '').slice(0, 8) + '…', [g.dl, noteBlock]);
    modalOrder = o;
  }

  function openOrderById(id) {
    return api('orders', { params: { q: id, limit: 1 } }).then(function (r) {
      if (!r.ok) { showToast(errMsg(r, 'Could not load the order.'), 'error'); return; }
      var rows = (r.data && r.data.orders) || [];
      if (!rows.length) { showToast('Order not found.', 'error'); return; }
      openOrderModal(rows[0]);
    });
  }

  function bindOrders() {
    on('ordersSearchForm', 'submit', function (e) {
      e.preventDefault();
      state.orders.q = $('ordersQ').value.trim();
      state.orders.offset = 0;
      loadOrders();
    });
    on('ordersState', 'change', function () {
      state.orders.state = $('ordersState').value;
      state.orders.offset = 0;
      loadOrders();
    });
    on('ordersSyncBtn', 'click', syncOpenOrders);
  }

  /* ---------- licenses ---------- */

  function loadLicenses() {
    var st = state.licenses;
    var tbody = $('licBody');
    setTableMessage(tbody, LICENSE_COLSPAN, 'Loading licenses…');
    var pList = api('licenses', { params: { limit: st.limit, offset: st.offset, source: st.source, q: st.q } });
    var pOv = api('overview', { params: { days: state.days } });
    return Promise.all([pList, pOv]).then(function (out) {
      var r = out[0], ov = out[1];
      if (ov.ok) {
        state.overview = ov.data.stats || state.overview;
        state.overviewMeta = ov.data.meta || state.overviewMeta;
      }
      renderLicenseSummary();
      if (!r.ok) {
        setTableMessage(tbody, LICENSE_COLSPAN, 'Could not load licenses.');
        showToast(errMsg(r, 'Could not load licenses.'), 'error');
        return;
      }
      var rows = r.data.licenses || [];
      st.total = typeof r.data.total === 'number' ? r.data.total : rows.length;
      tbody.textContent = '';
      if (!rows.length) {
        setTableMessage(tbody, LICENSE_COLSPAN, st.q || st.source ? 'No licenses match these filters.' : 'No licenses yet. Generate one above or wait for the first paid order.');
      } else {
        rows.forEach(function (lic) { tbody.appendChild(licenseRow(lic)); });
      }
      renderPager($('licPager'), st.offset, st.limit, st.total, rows.length, function (off) { st.offset = off; loadLicenses(); });
    });
  }

  function renderLicenseSummary() {
    var box = $('licSummary');
    if (!box) return;
    box.textContent = '';
    if (!state.overview) {
      box.appendChild(el('div', { class: 'admin-empty', text: 'Summary unavailable.' }));
      return;
    }
    var l = state.overview.licenses || {};
    [['Total licenses', fmtInt(l.total)], ['From purchases', fmtInt(l.purchase)], ['Manual', fmtInt(l.manual)], ['Issued today', fmtInt(l.today)]].forEach(function (p) {
      box.appendChild(el('div', null, el('span', { text: p[0] }), el('b', { text: p[1] })));
    });
  }

  function licenseRow(lic) {
    var actions = el('div', { class: 'admin-actions' });
    var viewBtn = el('button', { type: 'button', class: 'admin-btn-xs', text: 'View' });
    viewBtn.addEventListener('click', function (e) { e.stopPropagation(); openLicenseModal(lic); });
    var copyBtn = el('button', { type: 'button', class: 'admin-btn-xs is-primary', text: 'Copy' });
    copyBtn.addEventListener('click', function (e) { e.stopPropagation(); copyText(String(lic.license || ''), 'License key copied.'); });
    actions.appendChild(viewBtn);
    actions.appendChild(copyBtn);

    var tr = el('tr', { class: 'is-clickable' },
      el('td', { class: 'is-nowrap', title: fmtUtcTitle(lic.created_at), text: fmtUtc(lic.created_at, true) }),
      el('td', null, el('span', { class: 'is-mono', text: lic.machine_id || '—' })),
      el('td', null, sourceBadge(lic.source)),
      el('td', null, lic.order_id ? el('span', { class: 'is-mono', text: lic.order_id }) : el('span', { class: 'is-muted', text: '—' })),
      el('td', null, txNode(lic.txid)),
      el('td', { title: lic.note || '', text: lic.note ? truncate(lic.note, 34) : '—' }),
      el('td', null, actions));
    tr.addEventListener('click', function () { openLicenseModal(lic); });
    return tr;
  }

  function openLicenseModal(lic) {
    var g = detailGrid();
    g.kv('License ID', el('span', { class: 'is-mono', text: lic.id || '—' }));
    g.kv('Machine ID', el('span', { class: 'is-mono', text: lic.machine_id || '—' }));
    g.kv('Source', sourceBadge(lic.source));
    g.kv('Plan', lic.plan || 'full');
    g.kv('Issued', fmtUtc(lic.issued_at || lic.created_at, false) + ' UTC');
    g.kv('Order ID', lic.order_id || null);
    g.kv('Transaction', txNode(lic.txid), true);
    g.kv('Tx reference', lic.tx_ref);
    g.kv('Created by', lic.created_by);
    g.kv('Note', lic.note, true);

    var ta = el('textarea', { class: 'admin-license', rows: 4, readonly: true, spellcheck: 'false', 'aria-label': 'License key' });
    ta.value = String(lic.license || '');
    var copyBtn = el('button', { type: 'button', class: 'admin-btn-xs is-primary', text: 'Copy license key' });
    copyBtn.addEventListener('click', function () { copyText(String(lic.license || ''), 'License key copied.'); });

    openModal('License · ' + String(lic.machine_id || ''), [g.dl, el('div', null, el('label', { class: 'admin-label', text: 'Signed offline license key (RR1.)' }), ta,
      el('div', { class: 'admin-detail-actions', style: 'margin-top:10px' }, copyBtn))]);
  }

  function copyText(text, okMsg) {
    function fallback() {
      var ta = doc.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      ta.style.opacity = '0';
      doc.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = doc.execCommand('copy'); } catch (err) { ok = false; }
      doc.body.removeChild(ta);
      showToast(ok ? okMsg : 'Copy failed. Select the key and copy it manually.', ok ? 'ok' : 'error');
    }
    if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { showToast(okMsg, 'ok'); }, fallback);
    } else {
      fallback();
    }
  }

  function formatMachineField(input) {
    var raw = String(input.value || '').toUpperCase().replace(/[^0-9A-Z]/g, '').slice(0, 16);
    var out = raw.replace(/(.{4})(?=.)/g, '$1-');
    if (input.value !== out) input.value = out;
  }

  function setGenError(msg) {
    var errEl = $('genError');
    if (!errEl) return;
    if (msg) { errEl.textContent = msg; errEl.hidden = false; }
    else { errEl.textContent = ''; errEl.hidden = true; }
  }

  function bindLicenses() {
    on('genMachine', 'input', function () { formatMachineField($('genMachine')); });
    on('genForm', 'submit', function (e) {
      e.preventDefault();
      var machineInput = $('genMachine'), noteInput = $('genNote'), btn = $('genSubmit');
      var compact = String(machineInput.value || '').toUpperCase().replace(/[^0-9A-Z]/g, '');
      if (!/^[0-9A-HJKMNP-TV-Z]{16}$/.test(compact)) {
        setGenError('Enter a valid Machine ID in XXXX-XXXX-XXXX-XXXX format (16 characters, no I, L, O or U).');
        machineInput.focus();
        return;
      }
      setGenError('');
      var machineId = compact.replace(/(.{4})(?=.)/g, '$1-');
      btn.disabled = true;
      var label = btn.textContent;
      btn.textContent = 'Generating…';
      api('generate_license', { body: { machine_id: machineId, note: noteInput.value.trim() } }).then(function (r) {
        btn.disabled = false;
        btn.textContent = label;
        if (!r.ok) { setGenError(errMsg(r, 'Could not generate the license.')); return; }
        var row = r.data.license || {};
        $('genResult').hidden = false;
        $('genResultKey').value = String(row.license || '');
        $('genResultMeta').textContent = machineId + ' · ' + fmtUtc(row.created_at, false) + ' UTC';
        noteInput.value = '';
        showToast('License generated for ' + machineId + '.', 'ok');
        loadLicenses();
        if (state.overview) loadOverview();
      });
    });
    on('genCopyBtn', 'click', function () { copyText(String($('genResultKey').value || ''), 'License key copied.'); });
    on('licSearchForm', 'submit', function (e) {
      e.preventDefault();
      state.licenses.q = $('licQ').value.trim();
      state.licenses.offset = 0;
      loadLicenses();
    });
    on('licSource', 'change', function () {
      state.licenses.source = $('licSource').value;
      state.licenses.offset = 0;
      loadLicenses();
    });
  }

  /* ---------- visitors ---------- */

  function loadVisitors() {
    var st = state.visitors;
    var pathVal = String($('visPath').value || '').trim();
    if (pathVal && pathVal.charAt(0) !== '/') pathVal = '/' + pathVal;
    var countryVal = String($('visCountry').value || '').trim().toUpperCase();
    var daysVal = $('visDays').value;
    var deviceVal = $('visDevice').value;
    var tbody = $('visBody');
    setTableMessage(tbody, VISIT_COLSPAN, 'Loading visits…');
    return api('visitors', { params: { limit: st.limit, offset: st.offset, days: daysVal, device: deviceVal, path: pathVal, country: countryVal } }).then(function (r) {
      if (!r.ok) {
        setTableMessage(tbody, VISIT_COLSPAN, 'Could not load visits.');
        showToast(errMsg(r, 'Could not load visits.'), 'error');
        return;
      }
      var rows = r.data.visits || [];
      st.total = typeof r.data.total === 'number' ? r.data.total : rows.length;
      tbody.textContent = '';
      if (!rows.length) setTableMessage(tbody, VISIT_COLSPAN, 'No visits match these filters yet.');
      else rows.forEach(function (v) { tbody.appendChild(visitRow(v)); });
      renderPager($('visPager'), st.offset, st.limit, st.total, rows.length, function (off) { st.offset = off; loadVisitors(); });
    });
  }

  function visitRow(v) {
    var geoSub = [v.city, v.region].filter(function (x) { return x; }).join(', ');
    var refCell = v.referrer_host
      ? el('td', { class: 'is-nowrap', title: v.referrer || v.referrer_host, text: truncate(v.referrer_host, 26) })
      : el('td', { class: 'is-muted', text: 'direct' });
    var visShort = v.visitor_hash ? String(v.visitor_hash).slice(0, 8) : '—';
    var sessShort = v.session_id ? String(v.session_id).slice(0, 8) : '—';
    return el('tr', null,
      el('td', { class: 'is-nowrap', title: fmtUtcTitle(v.created_at), text: fmtUtc(v.created_at, false) }),
      el('td', null, String(v.path || '/')),
      refCell,
      el('td', null, String(v.country || '—'), geoSub ? el('span', { class: 'is-sub', text: geoSub }) : null),
      el('td', null, cap(v.device || '—'), v.os && v.os !== 'unknown' ? el('span', { class: 'is-sub', text: v.os }) : null),
      el('td', null, String(v.browser || '—'), v.lang ? el('span', { class: 'is-sub', text: v.lang }) : null),
      el('td', null, el('span', { class: 'is-mono', title: v.visitor_hash || '', text: visShort })),
      el('td', null, el('span', { class: 'is-mono', title: v.session_id || '', text: sessShort })));
  }

  function bindVisitors() {
    on('visDays', 'change', function () { state.visitors.offset = 0; loadVisitors(); });
    on('visDevice', 'change', function () { state.visitors.offset = 0; loadVisitors(); });
    on('visFilterForm', 'submit', function (e) {
      e.preventDefault();
      state.visitors.offset = 0;
      loadVisitors();
    });
  }

  /* ---------- events ---------- */

  function setSelectValue(sel, value) {
    if (!sel) return;
    var found = false;
    for (var i = 0; i < sel.options.length; i += 1) {
      if (sel.options[i].value === value) { found = true; break; }
    }
    if (!found && value) sel.appendChild(el('option', { value: value, text: value }));
    sel.value = value || '';
  }

  function openEventsFor(type) {
    setSelectValue($('evType'), type || '');
    state.events.offset = 0;
    switchTab('events', false);
  }

  function loadEvents() {
    var st = state.events;
    var tbody = $('evBody');
    setTableMessage(tbody, EVENT_COLSPAN, 'Loading events…');
    return api('events', { params: { limit: st.limit, offset: st.offset, type: $('evType').value, days: $('evDays').value } }).then(function (r) {
      if (!r.ok) {
        setTableMessage(tbody, EVENT_COLSPAN, 'Could not load events.');
        showToast(errMsg(r, 'Could not load events.'), 'error');
        return;
      }
      var rows = r.data.events || [];
      st.total = typeof r.data.total === 'number' ? r.data.total : rows.length;
      tbody.textContent = '';
      if (!rows.length) setTableMessage(tbody, EVENT_COLSPAN, 'No events match these filters yet.');
      else rows.forEach(function (ev) { tbody.appendChild(eventRow(ev)); });
      renderPager($('evPager'), st.offset, st.limit, st.total, rows.length, function (off) { st.offset = off; loadEvents(); });
    });
  }

  function metaSummary(ev) {
    var m = ev.meta && typeof ev.meta === 'object' ? ev.meta : {};
    var parts = [];
    Object.keys(m).forEach(function (k) {
      var v = m[k];
      if (v === null || v === undefined || v === '') return;
      parts.push(k + ': ' + (typeof v === 'object' ? JSON.stringify(v) : String(v)));
    });
    if (!parts.length && ev.path) parts.push('path: ' + ev.path);
    return parts.join(' · ');
  }

  function eventRow(ev) {
    var orderCell;
    if (ev.order_id && /^[0-9a-f]{16}$/.test(String(ev.order_id))) {
      var b = el('button', { type: 'button', class: 'admin-link is-mono', text: String(ev.order_id), title: 'Open order details' });
      b.addEventListener('click', function () { openOrderById(ev.order_id); });
      orderCell = el('td', null, b);
    } else {
      orderCell = el('td', { class: 'is-muted', text: '—' });
    }
    var coinAmt = [];
    if (ev.coin) coinAmt.push(String(ev.coin).toUpperCase());
    if (ev.amount) coinAmt.push(String(ev.amount));
    var summary = metaSummary(ev);
    return el('tr', null,
      el('td', { class: 'is-nowrap', title: fmtUtcTitle(ev.created_at), text: fmtUtc(ev.created_at, false) }),
      el('td', { class: 'is-nowrap' }, eventBadge(ev.type)),
      orderCell,
      el('td', null, ev.machine_id ? el('span', { class: 'is-mono', text: ev.machine_id }) : el('span', { class: 'is-muted', text: '—' })),
      el('td', { class: 'is-nowrap', text: coinAmt.length ? coinAmt.join(' · ') : '—' }),
      el('td', { title: summary, text: summary ? truncate(summary, 70) : '—' }));
  }

  function bindEvents() {
    on('evDays', 'change', function () { state.events.offset = 0; loadEvents(); });
    on('evType', 'change', function () { state.events.offset = 0; loadEvents(); });
  }

  /* ---------- boot ---------- */

  function init() {
    bindLogin();
    bindChrome();
    bindOrders();
    bindLicenses();
    bindVisitors();
    bindEvents();
    api('me').then(function (r) {
      if (r.ok && r.data.authenticated) {
        state.configured = r.data.configured !== false;
        showApp();
        return;
      }
      state.configured = !(r.ok && r.data.configured === false);
      var note = state.configured ? '' : 'Admin access is not configured on this deployment yet (ADMIN_PASSWORD_HASH is missing).';
      showLogin(note);
    });
  }

  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})();
