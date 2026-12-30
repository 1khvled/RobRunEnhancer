/* RobRun Enhancer site — shared behaviour (no dependencies). */
(function () {
  "use strict";
  var doc = document;
  doc.documentElement.classList.add("js");

  var cfg = window.ROBRUN_CONFIG || {};
  var RELEASE = cfg.release || {};
  var ZIP_NAME = RELEASE.zipName || "RobRunEnhancer-27754565-v1.4.0.zip";
  var CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";

  // Anonymous visit counting: no cookies, no raw IP stored (the server keeps a
  // daily-rotating keyed pseudonym). Never allowed to break the page.
  function trackVisit() {
    try {
      var p = location.pathname || "/";
      if (p === "/admin" || p === "/admin.html" || p.indexOf("/admin/") === 0) return;
      var sid = "";
      try {
        sid = sessionStorage.getItem("rr_sid") || "";
        if (!/^[A-Za-z0-9_-]{8,64}$/.test(sid)) {
          var bytes = new Uint8Array(12);
          if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(bytes);
          else for (var bi = 0; bi < bytes.length; bi += 1) bytes[bi] = Math.floor(Math.random() * 256);
          var hex = "";
          for (var hi = 0; hi < bytes.length; hi += 1) hex += (bytes[hi] < 16 ? "0" : "") + bytes[hi].toString(16);
          sid = "s_" + hex;
          sessionStorage.setItem("rr_sid", sid);
        }
      } catch (e) { sid = ""; }
      var utm = {};
      try {
        var q = new URLSearchParams(location.search);
        ["source", "medium", "campaign", "content", "term"].forEach(function (k) {
          var v = q.get("utm_" + k);
          if (v) utm[k] = v.slice(0, 64);
        });
      } catch (e) { utm = {}; }
      var payload = JSON.stringify({
        path: p,
        session: sid,
        referrer: doc.referrer || "",
        lang: (navigator.language || "").slice(0, 16),
        utm: utm
      });
      if (window.fetch) {
        fetch("/api/track", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: payload,
          keepalive: true,
          credentials: "omit"
        }).catch(function () {});
      } else if (navigator.sendBeacon) {
        navigator.sendBeacon("/api/track", new Blob([payload], { type: "application/json" }));
      }
    } catch (e) { /* tracking must never affect the page */ }
  }
  trackVisit();

  // Mobile navigation
  var toggle = doc.querySelector("[data-nav-toggle]");
  var mobile = doc.querySelector("[data-mobile-nav]");
  if (toggle && mobile) {
    var setNav = function (open) {
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      mobile.hidden = !open;
      doc.body.classList.toggle("nav-open", open);
    };
    toggle.addEventListener("click", function () {
      setNav(mobile.hidden);
    });
    mobile.addEventListener("click", function (e) {
      if (e.target.closest("a")) setNav(false);
    });
    doc.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !mobile.hidden) {
        setNav(false);
        toggle.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth >= 900 && !mobile.hidden) setNav(false);
    });
  }

  // Footer year
  Array.prototype.forEach.call(doc.querySelectorAll("[data-year]"), function (el) {
    el.textContent = String(new Date().getFullYear());
  });

  // Header elevation on scroll
  var header = doc.querySelector(".site-header");
  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // Helpers
  function showError(el, message) {
    if (!el) return;
    if (message) {
      el.textContent = message;
      el.hidden = false;
    } else {
      el.textContent = "";
      el.hidden = true;
    }
  }

  function setBusy(btn, busy, busyText, idleText) {
    if (!btn) return;
    if (busy) {
      btn.setAttribute("aria-disabled", "true");
      btn.classList.add("is-busy");
      if (btn.tagName === "BUTTON") btn.disabled = true;
      if (busyText) {
        if (!btn.getAttribute("data-idle-text")) btn.setAttribute("data-idle-text", btn.textContent.trim());
        btn.textContent = busyText;
      }
    } else {
      btn.removeAttribute("aria-disabled");
      btn.classList.remove("is-busy");
      if (btn.tagName === "BUTTON") btn.disabled = false;
      var idle = btn.getAttribute("data-idle-text");
      if (idle) {
        btn.textContent = idle;
        btn.removeAttribute("data-idle-text");
      } else if (idleText) {
        btn.textContent = idleText;
      }
    }
  }

  function normalizeMachineId(value) {
    var compact = String(value || "").replace(/[^0-9A-Za-z]/g, "").toUpperCase();
    if (compact.length !== 16) return "";
    for (var i = 0; i < compact.length; i++) {
      if (CROCKFORD.indexOf(compact.charAt(i)) < 0) return "";
    }
    return compact.replace(/(.{4})(?=.)/g, "$1-");
  }

  function postJson(url, payload) {
    if (typeof window.fetch !== "function") {
      return Promise.resolve({ ok: false, status: 0, data: { code: "unsupported", error: "Your browser is too old to use this form. Please update it." } });
    }
    return window.fetch(url, {
      method: "POST",
      cache: "no-store",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(payload)
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        return { ok: res.ok, status: res.status, data: data || {} };
      });
    }, function () {
      return { ok: false, status: 0, data: { code: "network", error: "Could not reach the server. Check your connection and try again." } };
    });
  }

  function requestDownload(payload) {
    if (typeof window.fetch !== "function") {
      return Promise.resolve({ ok: false, data: { code: "unsupported", error: "Your browser is too old to download this file. Please update it." } });
    }
    return window.fetch("/api/download", {
      method: "POST",
      cache: "no-store",
      headers: { "Content-Type": "application/json", "Accept": "application/zip, application/json" },
      body: JSON.stringify(payload)
    }).then(function (res) {
      var ct = res.headers.get("content-type") || "";
      if (res.ok && ct.indexOf("application/json") === -1) {
        return res.blob().then(function (blob) { return { ok: true, blob: blob }; });
      }
      return res.json().catch(function () { return {}; }).then(function (data) {
        return { ok: false, status: res.status, data: data || {} };
      });
    }, function () {
      return { ok: false, status: 0, data: { code: "network", error: "Could not reach the download server. Check your connection and try again." } };
    });
  }

  function saveBlob(blob, filename) {
    var url = window.URL.createObjectURL(blob);
    var a = doc.createElement("a");
    a.href = url;
    a.download = filename;
    a.rel = "noopener";
    a.style.display = "none";
    doc.body.appendChild(a);
    a.click();
    window.setTimeout(function () {
      if (a.parentNode) a.parentNode.removeChild(a);
      window.URL.revokeObjectURL(url);
    }, 2000);
  }

  function rememberMachine(id) {
    try { window.sessionStorage.setItem("rr_machine_id", id); } catch (e) {}
  }
  function recalledMachine() {
    try { return window.sessionStorage.getItem("rr_machine_id") || ""; } catch (e) { return ""; }
  }

  // Config-driven links (discord / support email; hidden while empty)
  function applyLinks() {
    Array.prototype.forEach.call(doc.querySelectorAll("[data-link]"), function (el) {
      var key = el.getAttribute("data-link");
      var value = key === "email"
        ? (cfg.supportEmail ? "mailto:" + cfg.supportEmail : "")
        : key === "discord"
          ? (cfg.discordUrl || "")
          : (cfg[key] || "");
      if (!value) {
        el.hidden = true;
        return;
      }
      if (el.tagName === "A") el.setAttribute("href", value);
      el.removeAttribute("hidden");
    });
  }
  applyLinks();

  // Plan copy from config (keeps pricing and checkout in sync)
  function applyPlans() {
    if (!cfg.plans) return;
    Array.prototype.forEach.call(doc.querySelectorAll("[data-plan-name]"), function (el) {
      var plan = cfg.plans[el.getAttribute("data-plan-name")];
      if (plan && plan.name) el.textContent = plan.name;
    });
    Array.prototype.forEach.call(doc.querySelectorAll("[data-plan-price]"), function (el) {
      var plan = cfg.plans[el.getAttribute("data-plan-price")];
      if (plan && plan.price) el.textContent = plan.price;
    });
    Array.prototype.forEach.call(doc.querySelectorAll("[data-plan-period]"), function (el) {
      var plan = cfg.plans[el.getAttribute("data-plan-period")];
      if (plan && plan.period) el.textContent = plan.period;
    });
    Array.prototype.forEach.call(doc.querySelectorAll("[data-plan-tagline]"), function (el) {
      var plan = cfg.plans[el.getAttribute("data-plan-tagline")];
      if (plan && plan.tagline) el.textContent = plan.tagline;
    });
  }
  applyPlans();

  // Release metadata placeholders
  Array.prototype.forEach.call(doc.querySelectorAll("[data-release-version]"), function (el) {
    if (RELEASE.version) el.textContent = "v" + RELEASE.version;
  });
  Array.prototype.forEach.call(doc.querySelectorAll("[data-release-sha]"), function (el) {
    if (RELEASE.sha256) el.textContent = RELEASE.sha256;
  });
  Array.prototype.forEach.call(doc.querySelectorAll("[data-release-size]"), function (el) {
    if (RELEASE.sizeBytes) el.textContent = Number(RELEASE.sizeBytes).toLocaleString("en-US");
  });

  // Scroll reveal
  var reveal = doc.querySelectorAll("[data-reveal]");
  if (reveal.length) {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      Array.prototype.forEach.call(reveal, function (el) { el.classList.add("is-visible"); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
      Array.prototype.forEach.call(reveal, function (el) { io.observe(el); });
    }
  }

  // Copy-to-clipboard buttons
  function fallbackCopy(text) {
    var ta = doc.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    doc.body.appendChild(ta);
    ta.select();
    try { doc.execCommand("copy"); } catch (e) {}
    doc.body.removeChild(ta);
  }
  Array.prototype.forEach.call(doc.querySelectorAll("[data-copy-target]"), function (btn) {
    btn.addEventListener("click", function () {
      var target = doc.querySelector(btn.getAttribute("data-copy-target"));
      if (!target) return;
      var text = target.textContent.trim();
      var label = btn.getAttribute("data-label") || btn.textContent;
      btn.setAttribute("data-label", label);
      var done = function () {
        btn.textContent = "Copied!";
        btn.classList.add("is-copied");
        window.setTimeout(function () {
          btn.textContent = label;
          btn.classList.remove("is-copied");
        }, 1600);
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
      } else {
        fallbackCopy(text);
        done();
      }
    });
  });

  // Machine ID input formatting
  Array.prototype.forEach.call(doc.querySelectorAll("[data-machine-input]"), function (input) {
    var saved = recalledMachine();
    if (!input.value && saved) input.value = saved;
    input.addEventListener("blur", function () {
      var formatted = normalizeMachineId(input.value);
      if (formatted) input.value = formatted;
    });
  });

  // ---------- Crypto checkout & order tracking ----------
  function clockText(totalSeconds) {
    var s = Math.max(0, Math.floor(totalSeconds));
    var m = Math.floor(s / 60);
    var sec = s % 60;
    return (m < 10 ? "0" : "") + m + ":" + (sec < 10 ? "0" : "") + sec;
  }

  function isOrderToken(value) {
    return typeof value === "string" && /^RRO1\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(value);
  }

  var COIN_GLYPHS = { usdt: "\u20AE", usdc: "$", bnb: "B", btc: "\u20BF" };

  var checkoutRoot = doc.querySelector("[data-checkout]");
  if (checkoutRoot) {
    var coParams = new URLSearchParams(window.location.search);
    var plans = cfg.plans || {};
    var planKey = (coParams.get("plan") || "full").toLowerCase();
    if (!plans[planKey]) planKey = "full";
    var plan = plans[planKey] || { name: "Full Access", price: "$21", period: "one-time", tagline: "" };

    function coSetText(sel, text) {
      var el = doc.querySelector(sel);
      if (el) el.textContent = text;
    }
    coSetText("[data-co-name]", plan.name || "");
    coSetText("[data-co-price]", plan.price || "");
    coSetText("[data-co-period]", plan.period || "");
    coSetText("[data-co-tagline]", plan.tagline || "");

    var formPanel = doc.querySelector("[data-co-form-panel]");
    var payPanel = doc.querySelector("[data-co-pay]");
    var resultPanel = doc.querySelector("[data-co-result]");
    var coForm = doc.querySelector("[data-co-form]");
    var coMachine = doc.querySelector("[data-co-machine]");
    var coContinue = doc.querySelector("[data-co-continue]");
    var coError = doc.querySelector("[data-co-error]");
    var coCoins = doc.querySelector("[data-co-coins]");
    var coCoinsNote = doc.querySelector("[data-co-coins-note]");
    var coNewBtn = doc.querySelector("[data-co-new]");
    var payAmountEl = doc.querySelector("[data-pay-amount]");
    var paySymbolEl = doc.querySelector("[data-pay-symbol]");
    var payAddressEl = doc.querySelector("[data-pay-address]");
    var payAddrLabel = doc.querySelector("[data-pay-addr-label]");
    var payContractRow = doc.querySelector("[data-pay-contract-row]");
    var payContractEl = doc.querySelector("[data-pay-contract]");
    var payNetworkEl = doc.querySelector("[data-pay-network]");
    var payNetTag = doc.querySelector("[data-pay-net]");
    var payTimerEl = doc.querySelector("[data-pay-timer]");
    var payOrderIdEl = doc.querySelector("[data-pay-order-id]");
    var payStatusEl = doc.querySelector("[data-pay-status]");
    var payStatusText = doc.querySelector("[data-pay-status-text]");
    var payWarnEl = doc.querySelector("[data-pay-warn]");
    var payQrEl = doc.querySelector("[data-pay-qr]");
    var licenseEl = doc.querySelector("#co-license");
    var downloadBtn = doc.querySelector("[data-co-download]");
    var downloadError = doc.querySelector("[data-co-download-error]");
    var resultSteps = doc.querySelector("[data-co-steps]");
    var resultMetaEl = doc.querySelector("[data-co-result-meta]");

    var currentLicense = "";
    var active = null;
    var HISTORY_CHUNKS = 100;

    function renderCoins(coins) {
      if (!coCoins) return;
      coCoins.innerHTML = "";
      var available = [];
      for (var i = 0; i < coins.length; i += 1) {
        var c = coins[i];
        var label = doc.createElement("label");
        label.className = "coin-card" + (c.available ? "" : " is-disabled");
        var input = doc.createElement("input");
        input.type = "radio";
        input.name = "coin";
        input.value = c.id;
        input.id = "coin-" + c.id;
        input.disabled = !c.available;
        var badge = doc.createElement("span");
        badge.className = "coin-badge";
        badge.textContent = COIN_GLYPHS[c.id] || String(c.symbol || "?").charAt(0);
        var meta = doc.createElement("span");
        meta.className = "coin-meta";
        var title = doc.createElement("b");
        title.textContent = c.symbol;
        var sub = doc.createElement("small");
        sub.textContent = c.shortNetwork === "BTC" ? "Bitcoin network" : "BEP20 \u00B7 BNB Smart Chain";
        meta.appendChild(title);
        meta.appendChild(sub);
        if (!c.available) {
          var tag = doc.createElement("em");
          tag.className = "coin-tag";
          tag.textContent = "Not configured";
          meta.appendChild(tag);
        } else {
          available.push(c.id);
        }
        label.appendChild(input);
        label.appendChild(badge);
        label.appendChild(meta);
        coCoins.appendChild(label);
      }
      if (!available.length) {
        if (coContinue) {
          coContinue.disabled = true;
          coContinue.classList.add("is-disabled");
        }
        if (coCoinsNote) coCoinsNote.textContent = "Crypto checkout is not configured yet. Please check back shortly.";
        return;
      }
      var saved = "";
      try { saved = window.sessionStorage.getItem("rr_coin") || ""; } catch (e) {}
      var pick = available.indexOf(saved) >= 0 ? saved : available[0];
      var chosen = doc.getElementById("coin-" + pick);
      if (chosen) chosen.checked = true;
      Array.prototype.forEach.call(coCoins.querySelectorAll('input[name="coin"]'), function (radio) {
        radio.addEventListener("change", function () {
          if (!radio.checked) return;
          try { window.sessionStorage.setItem("rr_coin", radio.value); } catch (e) {}
        });
      });
    }

    if (coCoins) {
      window.fetch("/api/status", { cache: "no-store" }).then(function (res) {
        return res.json();
      }).then(function (data) {
        var coins = data && data.checkout && data.checkout.coins;
        if (!Array.isArray(coins) || !coins.length) throw new Error("no coins");
        renderCoins(coins);
      }).catch(function () {
        if (coCoins) coCoins.innerHTML = "";
        if (coCoinsNote) coCoinsNote.textContent = "Could not load payment methods. Check your connection and reload the page.";
      });
    }

    function setPayStatus(text, kind) {
      if (payStatusText) payStatusText.textContent = text;
      if (payStatusEl) payStatusEl.className = "pay-status is-" + (kind || "waiting");
    }

    function renderQr(text) {
      if (!payQrEl) return;
      payQrEl.innerHTML = "";
      if (typeof window.qrcode !== "function") return;
      try {
        var qr = window.qrcode(0, "M");
        qr.addData(text);
        qr.make();
        payQrEl.innerHTML = qr.createSvgTag({ cellSize: 6, margin: 3, scalable: true });
      } catch (err) {
        payQrEl.innerHTML = "";
      }
    }

    function renderOrder(order) {
      if (!order) return;
      if (payAmountEl) payAmountEl.textContent = order.amount;
      if (paySymbolEl) paySymbolEl.textContent = order.symbol;
      if (payAddressEl) payAddressEl.textContent = order.address;
      if (payAddrLabel) payAddrLabel.textContent = order.chain === "btc" ? "Bitcoin deposit address" : "BEP20 deposit address";
      if (payNetworkEl) payNetworkEl.textContent = order.network;
      if (payNetTag) payNetTag.textContent = order.shortNetwork || order.network;
      if (payOrderIdEl) payOrderIdEl.textContent = order.id;
      if (payContractRow && payContractEl) {
        if (order.contract && order.kind === "token") {
          payContractEl.textContent = order.contract;
          payContractRow.hidden = false;
        } else {
          payContractEl.textContent = "";
          payContractRow.hidden = true;
        }
      }
      renderQr(order.address);
      if (payWarnEl) {
        payWarnEl.innerHTML = "";
        var strong = doc.createElement("strong");
        strong.textContent = "Send the exact amount in one transfer.";
        payWarnEl.appendChild(strong);
        var msg = " The extra decimal digits are a random tag that identifies your order \u2014 rounded or different amounts are not detected automatically. ";
        msg += order.kind === "token"
          ? "Use " + order.symbol + " on " + order.network + " with the token contract shown above."
          : "Use the " + order.network + " network.";
        payWarnEl.appendChild(doc.createTextNode(msg));
      }
    }

    function stopTimers() {
      if (!active) return;
      if (active.pollTimer) { window.clearTimeout(active.pollTimer); active.pollTimer = null; }
      if (active.tickTimer) { window.clearInterval(active.tickTimer); active.tickTimer = null; }
    }

    function stopTracking() {
      if (!active) return;
      active.stopped = true;
      stopTimers();
      active = null;
    }

    function updateCountdown() {
      if (!active || !active.order || !payTimerEl) return;
      var now = Date.now() / 1000;
      var o = active.order;
      if (now < o.expires_at) {
        payTimerEl.textContent = clockText(o.expires_at - now);
        payTimerEl.classList.remove("is-over");
      } else if (now < o.grace_until) {
        payTimerEl.textContent = "Grace " + clockText(o.grace_until - now);
        payTimerEl.classList.add("is-over");
      } else {
        payTimerEl.textContent = "Expired";
        payTimerEl.classList.add("is-over");
      }
    }

    function schedulePoll(ms) {
      if (!active || active.stopped) return;
      if (active.pollTimer) window.clearTimeout(active.pollTimer);
      active.pollTimer = window.setTimeout(pollOnce, ms);
    }

    function pollOnce() {
      if (!active || active.stopped) return;
      active.pollTimer = null;
      if (doc.hidden) { schedulePoll(2000); return; }
      if (active.inFlight) return;
      active.inFlight = true;
      var token = active.token;
      var payload = { order: token };
      if (active.history) payload.history = active.history;
      else if (active.cursor) payload.cursor = active.cursor;
      if (active.tx) payload.tx = active.tx;
      postJson("/api/license", payload).then(function (res) {
        if (!active || active.token !== token) return;
        active.inFlight = false;
        if (active.stopped) return;
        if (!res.ok) {
          if (res.status === 400) {
            setPayStatus(res.data && res.data.error ? res.data.error : "This order link is not valid. Start a new order.", "error");
            stopTimers();
            active.stopped = true;
            return;
          }
          setPayStatus("Connection issue \u2014 retrying\u2026", "error");
          schedulePoll(5000);
          return;
        }
        handleOrderState(res.data);
      });
    }

    function renderResultMeta(data) {
      if (!resultMetaEl) return;
      resultMetaEl.innerHTML = "";
      var o = data.order || {};
      var add = function (label, value) {
        var span = doc.createElement("span");
        span.appendChild(doc.createTextNode(label + " "));
        var b = doc.createElement("b");
        b.textContent = value;
        span.appendChild(b);
        resultMetaEl.appendChild(span);
      };
      if (o.amount) add("Paid:", o.amount + " " + o.symbol);
      if (o.id) add("Order:", o.id);
      add("Machine ID:", data.machine_id || o.machine_id || "");
      if (data.txid) {
        var a = doc.createElement("a");
        a.href = o.chain === "btc" ? "https://mempool.space/tx/" + data.txid : "https://bscscan.com/tx/" + data.txid;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = "View transaction \u2197";
        resultMetaEl.appendChild(a);
      }
    }

    function showOrderResult(data) {
      currentLicense = data.license || "";
      if (!currentLicense) return;
      if (licenseEl) licenseEl.textContent = currentLicense;
      if (formPanel) formPanel.hidden = true;
      if (payPanel) payPanel.hidden = true;
      if (resultPanel) resultPanel.hidden = false;
      if (downloadError) showError(downloadError, "");
      if (resultSteps) resultSteps.hidden = false;
      renderResultMeta(data);
      stopTimers();
      if (active) active.stopped = true;
      if (resultPanel && typeof resultPanel.scrollIntoView === "function") {
        resultPanel.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }

    function handleOrderState(data) {
      if (!active || active.stopped) return;
      if (data.order) {
        active.order = data.order;
        renderOrder(data.order);
      }
      if (typeof data.next_cursor === "number") active.cursor = data.next_cursor;
      if (data.txid) active.tx = data.txid;
      updateCountdown();

      if (data.state === "confirmed") {
        showOrderResult(data);
        return;
      }
      if (data.state === "pending") {
        active.history = null;
        setPayStatus("Payment detected \u2014 confirming " + data.confirmations + " of " + data.required + "\u2026", "pending");
        schedulePoll(5000);
        return;
      }
      if (data.state === "expired") {
        active.history = null;
        setPayStatus("This quote expired. Start a new order for a fresh rate \u2014 if you already paid this quote, contact support with your transaction ID.", "expired");
        stopTimers();
        active.stopped = true;
        return;
      }
      // waiting
      if (data.quote_expired) setPayStatus("Quote expired \u2014 still watching for your payment during the grace period\u2026", "pending");
      else setPayStatus("Waiting for your payment\u2026", "waiting");

      if (data.history_next) {
        active.history = data.history_next;
        active.historyCount = (active.historyCount || 0) + 1;
        if (active.historyCount <= HISTORY_CHUNKS) {
          schedulePoll(40);
        } else {
          active.history = null;
          schedulePoll(7000);
        }
        return;
      }
      active.history = null;
      if (data.more) { schedulePoll(40); return; }
      schedulePoll(7000);
    }

    function startOrder(token) {
      stopTracking();
      currentLicense = "";
      if (licenseEl) licenseEl.textContent = "";
      if (downloadError) showError(downloadError, "");
      if (coError) showError(coError, "");
      if (formPanel) formPanel.hidden = true;
      if (resultPanel) resultPanel.hidden = true;
      if (payPanel) payPanel.hidden = false;
      if (payTimerEl) { payTimerEl.textContent = "\u2026"; payTimerEl.classList.remove("is-over"); }
      setPayStatus("Checking your order on-chain\u2026", "waiting");
      active = { token: token, order: null, cursor: null, history: null, tx: null, stopped: false, inFlight: false, pollTimer: null, tickTimer: null, historyCount: 0 };
      try {
        window.history.replaceState(null, "", window.location.pathname + "?plan=" + encodeURIComponent(planKey) + "&order=" + encodeURIComponent(token));
      } catch (e) {}
      active.tickTimer = window.setInterval(updateCountdown, 1000);
      pollOnce();
      if (payPanel && typeof payPanel.scrollIntoView === "function") {
        payPanel.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }

    if (coForm) {
      coForm.addEventListener("submit", function (e) {
        e.preventDefault();
        if (coContinue && coContinue.disabled) return;
        showError(coError, "");
        var machine = normalizeMachineId(coMachine ? coMachine.value : "");
        if (!machine) {
          showError(coError, "Enter your Machine ID in XXXX-XXXX-XXXX-XXXX format. Use the helper on the right if you do not have it yet.");
          if (coMachine) coMachine.focus();
          return;
        }
        var confirmBox = doc.querySelector("[data-co-confirm]");
        if (confirmBox && !confirmBox.checked) {
          showError(coError, "Tick the confirmation box to confirm you ran the Machine ID helper on the PC you will use.");
          confirmBox.focus();
          return;
        }
        var radio = coForm.querySelector('input[name="coin"]:checked');
        var coin = radio ? radio.value : "";
        if (!coin) {
          showError(coError, "Choose a payment coin.");
          return;
        }
        if (coMachine) coMachine.value = machine;
        rememberMachine(machine);
        setBusy(coContinue, true, "Creating your payment order\u2026");
        postJson("/api/checkout", { plan: planKey, machine_id: machine, coin: coin }).then(function (res) {
          setBusy(coContinue, false);
          if (!res.ok || !res.data.order || !res.data.order.token) {
            showError(coError, res.data && res.data.error ? res.data.error : "Could not create the payment order right now. Please try again in a moment.");
            return;
          }
          startOrder(res.data.order.token);
        });
      });
    }

    if (coNewBtn) {
      coNewBtn.addEventListener("click", function () {
        stopTracking();
        currentLicense = "";
        if (licenseEl) licenseEl.textContent = "";
        if (payPanel) payPanel.hidden = true;
        if (resultPanel) resultPanel.hidden = true;
        if (formPanel) formPanel.hidden = false;
        try {
          window.history.replaceState(null, "", window.location.pathname + "?plan=" + encodeURIComponent(planKey));
        } catch (e) {}
        if (formPanel && typeof formPanel.scrollIntoView === "function") {
          formPanel.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
    }

    if (downloadBtn) {
      downloadBtn.addEventListener("click", function () {
        showError(downloadError, "");
        if (!currentLicense) {
          showError(downloadError, "Your license is not ready yet. Wait for the payment to confirm.");
          return;
        }
        setBusy(downloadBtn, true, "Preparing download\u2026");
        requestDownload({ license: currentLicense }).then(function (res) {
          setBusy(downloadBtn, false);
          if (!res.ok) {
            showError(downloadError, res.data && res.data.error ? res.data.error : "Could not download the release right now. Please try again.");
            return;
          }
          saveBlob(res.blob, ZIP_NAME);
        });
      });
    }

    doc.addEventListener("visibilitychange", function () {
      if (doc.hidden || !active || active.stopped || active.inFlight) return;
      if (active.pollTimer) { window.clearTimeout(active.pollTimer); active.pollTimer = null; }
      pollOnce();
    });

    var orderParam = coParams.get("order") || "";
    if (orderParam) {
      if (isOrderToken(orderParam)) {
        startOrder(orderParam);
      } else {
        showError(coError, "That order link is not valid. Start a new order with the form above.");
      }
    }
  }

  // ---------- Order status / claim page ----------
  var successRoot = doc.querySelector("[data-success]");
  if (successRoot) {
    var sParams = new URLSearchParams(window.location.search);
    var sOrder = sParams.get("order") || "";
    if (isOrderToken(sOrder)) {
      window.location.replace("checkout.html?order=" + encodeURIComponent(sOrder));
    } else {
      var claimForm = doc.querySelector("[data-claim-order-form]");
      var claimInput = doc.querySelector("[data-claim-order-input]");
      var claimError = doc.querySelector("[data-claim-order-error]");
      if (claimForm) {
        claimForm.addEventListener("submit", function (e) {
          e.preventDefault();
          showError(claimError, "");
          var raw = (claimInput ? claimInput.value : "").trim();
          var token = "";
          if (isOrderToken(raw)) {
            token = raw;
          } else {
            var match = raw.match(/[?&]order=([^&\s]+)/);
            if (match) {
              try { token = decodeURIComponent(match[1]); } catch (err) { token = ""; }
            }
          }
          if (!isOrderToken(token)) {
            showError(claimError, "Paste the full order link (it contains ?order=RRO1\u2026) or the RRO1\u2026 token from your checkout page.");
            if (claimInput) claimInput.focus();
            return;
          }
          window.location.href = "checkout.html?order=" + encodeURIComponent(token);
        });
      }

      var rForm = doc.querySelector("[data-license-redownload-form]");
      var rInput = doc.querySelector("[data-license-redownload-input]");
      var rError = doc.querySelector("[data-license-redownload-error]");
      var rSubmit = doc.querySelector("[data-license-redownload-submit]");
      if (rForm) {
        rForm.addEventListener("submit", function (e) {
          e.preventDefault();
          showError(rError, "");
          var licenseToken = (rInput ? rInput.value : "").replace(/\s+/g, "");
          if (licenseToken.indexOf("RR1.") !== 0) {
            showError(rError, "Paste the full license key that starts with RR1.");
            if (rInput) rInput.focus();
            return;
          }
          setBusy(rSubmit, true, "Preparing download\u2026");
          requestDownload({ license: licenseToken }).then(function (res) {
            setBusy(rSubmit, false);
            if (!res.ok) {
              showError(rError, res.data && res.data.error ? res.data.error : "That license key could not be verified. Paste the complete RR1. key.");
              return;
            }
            saveBlob(res.blob, ZIP_NAME);
          });
        });
      }
    }
  }

  // Friends page
  var friendsRoot = doc.querySelector("[data-friends]");
  if (friendsRoot) {
    var fForm = doc.querySelector("[data-friends-form]");
    var fCode = doc.querySelector("[data-friends-code]");
    var fSubmit = doc.querySelector("[data-friends-submit]");
    var fError = doc.querySelector("[data-friends-error]");
    var fSuccess = doc.querySelector("[data-friends-success]");
    var fSteps = doc.querySelector("[data-friends-steps]");

    if (fForm) {
      fForm.addEventListener("submit", function (e) {
        e.preventDefault();
        showError(fError, "");
        if (fSuccess) fSuccess.hidden = true;
        if (fSteps) fSteps.hidden = true;
        var code = (fCode ? fCode.value : "").trim();
        if (code.length < 4) {
          showError(fError, "Enter the friend code you were given.");
          if (fCode) fCode.focus();
          return;
        }
        setBusy(fSubmit, true, "Checking code…");
        requestDownload({ code: code }).then(function (res) {
          setBusy(fSubmit, false);
          if (!res.ok) {
            showError(fError, res.data && res.data.error ? res.data.error : "That friend code is not valid.");
            return;
          }
          if (fSubmit) fSubmit.textContent = "Download installer again";
          if (fSuccess) fSuccess.hidden = false;
          if (fSteps) fSteps.hidden = false;
          saveBlob(res.blob, ZIP_NAME);
          if (fSteps && typeof fSteps.scrollIntoView === "function") {
            fSteps.scrollIntoView({ behavior: "smooth", block: "nearest" });
          }
        });
      });
    }
  }
})();
