/* RobRun Enhancer site — shared behaviour (no dependencies). */
(function () {
  "use strict";
  var doc = document;
  doc.documentElement.classList.add("js");

  var cfg = window.ROBRUN_CONFIG || {};
  var RELEASE = cfg.release || {};
  var ZIP_NAME = RELEASE.zipName || "RobRunEnhancer-27672270-v1.3.3.zip";
  var CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";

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

  // Checkout page
  var checkoutRoot = doc.querySelector("[data-checkout]");
  if (checkoutRoot) {
    var params = new URLSearchParams(window.location.search);
    var planKey = (params.get("plan") || "full").toLowerCase();
    var plans = cfg.plans || {};
    if (!plans[planKey]) planKey = "full";
    var plan = plans[planKey] || { name: "Full Access", price: "$21", period: "one-time", tagline: "" };

    function setText(sel, text) {
      var el = doc.querySelector(sel);
      if (el) el.textContent = text;
    }
    setText("[data-co-name]", plan.name || "");
    setText("[data-co-price]", plan.price || "");
    setText("[data-co-period]", plan.period || "");
    setText("[data-co-tagline]", plan.tagline || "");

    var coForm = doc.querySelector("[data-co-form]");
    var coMachine = doc.querySelector("[data-co-machine]");
    var coContinue = doc.querySelector("[data-co-continue]");
    var coError = doc.querySelector("[data-co-error]");
    var coProgress = doc.querySelector("[data-co-progress]");
    var coFallback = doc.querySelector("[data-co-fallback]");
    var coFallbackLink = doc.querySelector("[data-co-fallback-link]");
    var currentTxn = "";
    var completed = false;
    var paddleHandler = null;
    var paddleReady = null;
    var paddleKey = "";
    var PADDLE_SCRIPT = "https://cdn.paddle.com/paddle/v2/paddle.js";

    function loadScript(src) {
      return new Promise(function (resolve, reject) {
        var existing = doc.querySelector('script[data-paddle-js="1"]');
        if (existing) {
          if (window.Paddle) { resolve(); return; }
          existing.addEventListener("load", function () { resolve(); }, { once: true });
          existing.addEventListener("error", function () { reject(new Error("Paddle.js failed to load")); }, { once: true });
          return;
        }
        var s = doc.createElement("script");
        s.src = src;
        s.async = true;
        s.setAttribute("data-paddle-js", "1");
        s.onload = function () { resolve(); };
        s.onerror = function () { reject(new Error("Paddle.js failed to load")); };
        doc.head.appendChild(s);
      });
    }

    function ensurePaddle(token, environment, handler) {
      paddleHandler = handler;
      var key = token + "|" + environment;
      if (paddleReady && paddleKey === key) return paddleReady;
      paddleKey = key;
      paddleReady = loadScript(PADDLE_SCRIPT).then(function () {
        if (!window.Paddle || typeof window.Paddle.Initialize !== "function") {
          throw new Error("Paddle.js failed to initialise");
        }
        window.Paddle.Initialize({
          token: token,
          environment: environment,
          eventCallback: function (event) {
            if (paddleHandler) paddleHandler(event || {});
          }
        });
        return window.Paddle;
      }).catch(function (err) {
        paddleReady = null;
        paddleKey = "";
        throw err;
      });
      return paddleReady;
    }

    function resetCheckoutButton(label) {
      setBusy(coContinue, false);
      if (coContinue && label) coContinue.textContent = label;
    }

    function failCheckout(message) {
      showError(coError, message || "Could not start checkout right now. Please try again.");
      resetCheckoutButton("Continue to secure checkout");
      if (coProgress) coProgress.hidden = true;
    }

    function successUrlFor(txn) {
      var url = new URL("success.html?txn=" + encodeURIComponent(txn), window.location.href);
      return url.href;
    }

    function openPaddleCheckout(session) {
      var handler = function (event) {
        var name = event && event.name;
        if (!name) return;
        if (name === "checkout.completed") {
          completed = true;
          var data = event.data || {};
          var txn = String(data.transaction_id || "");
          if (!/^txn_[a-z0-9]{26}$/.test(txn)) txn = currentTxn;
          if (coProgress) coProgress.textContent = "Payment received — opening your license page…";
          window.location.href = "success.html?txn=" + encodeURIComponent(txn);
        } else if (name === "checkout.closed") {
          if (!completed) {
            resetCheckoutButton("Continue to secure checkout");
            if (coProgress) coProgress.hidden = true;
          }
        } else if (name === "checkout.error" || name === "checkout.payment.error") {
          var detail = typeof event.detail === "string" && event.detail.trim()
            ? event.detail.trim()
            : "Checkout could not be opened. Please try again.";
          failCheckout(detail.slice(0, 300));
        }
      };
      ensurePaddle(session.clientToken, session.environment, handler).then(function (paddle) {
        try {
          paddle.Checkout.open({
            transactionId: session.transactionId,
            settings: {
              displayMode: "overlay",
              theme: "light",
              locale: "en",
              variant: "one-page",
              successUrl: successUrlFor(session.transactionId)
            }
          });
        } catch (err) {
          if (session.checkoutUrl) {
            window.location.href = session.checkoutUrl;
            return;
          }
          failCheckout("Could not open the secure checkout. Check your connection or content blocker and try again.");
        }
      }).catch(function () {
        if (session.checkoutUrl) {
          window.location.href = session.checkoutUrl;
          return;
        }
        failCheckout("Could not load the secure checkout. Check your connection or content blocker and try again.");
      });
    }

    if (coForm) {
      coForm.addEventListener("submit", function (e) {
        e.preventDefault();
        if (coContinue && coContinue.disabled) return;
        showError(coError, "");
        if (coFallback) coFallback.hidden = true;
        var machine = normalizeMachineId(coMachine ? coMachine.value : "");
        if (!machine) {
          showError(coError, "Enter your Machine ID in XXXX-XXXX-XXXX-XXXX format. Use the helper above if you do not have it yet.");
          if (coMachine) coMachine.focus();
          return;
        }
        var confirmBox = doc.querySelector("[data-co-confirm]");
        if (confirmBox && !confirmBox.checked) {
          showError(coError, "Tick the confirmation box to confirm you ran the Machine ID helper on the PC you will use.");
          confirmBox.focus();
          return;
        }
        if (coMachine) coMachine.value = machine;
        rememberMachine(machine);
        completed = false;
        setBusy(coContinue, true, "Opening secure checkout…");
        if (coProgress) {
          coProgress.textContent = "Creating your secure Paddle checkout…";
          coProgress.hidden = false;
        }
        postJson("/api/checkout", { plan: planKey, machine_id: machine }).then(function (res) {
          if (!res.ok || !res.data.transactionId || !res.data.clientToken) {
            failCheckout(res.data && res.data.error ? res.data.error : "Could not start checkout right now. Please try again in a moment.");
            return;
          }
          currentTxn = res.data.transactionId;
          if (coProgress) coProgress.textContent = "Opening Paddle secure checkout…";
          openPaddleCheckout(res.data);
        });
      });
    }
  }

  // Success / license page
  var successRoot = doc.querySelector("[data-success]");
  if (successRoot) {
    var sParams = new URLSearchParams(window.location.search);
    var sTxn = sParams.get("txn") || sParams.get("_ptxn") || sParams.get("transaction_id") || sParams.get("order_id") || "";
    var lForm = doc.querySelector("[data-license-form]");
    var lTxn = doc.querySelector("[data-license-txn]");
    var lEmail = doc.querySelector("[data-license-email]");
    var lMachine = doc.querySelector("[data-license-machine]");
    var lSubmit = doc.querySelector("[data-license-submit]");
    var lError = doc.querySelector("[data-license-error]");
    var lResult = doc.querySelector("[data-license-result]");
    var lTokenEl = doc.querySelector("[data-license-token]");
    var lDownload = doc.querySelector("[data-license-download]");
    var lSteps = doc.querySelector("[data-license-steps]");
    var dError = doc.querySelector("[data-download-error]");
    var rForm = doc.querySelector("[data-license-redownload-form]");
    var rInput = doc.querySelector("[data-license-redownload-input]");
    var rError = doc.querySelector("[data-license-redownload-error]");
    var rSubmit = doc.querySelector("[data-license-redownload-submit]");
    var currentLicense = "";

    if (lTxn && sTxn) lTxn.value = sTxn;
    if (lMachine) {
      var savedMachine = recalledMachine();
      if (savedMachine) lMachine.value = savedMachine;
    }

    if (lForm) {
      lForm.addEventListener("submit", function (e) {
        e.preventDefault();
        showError(lError, "");
        showError(dError, "");
        var txn = (lTxn ? lTxn.value : "").trim().toLowerCase();
        var email = (lEmail ? lEmail.value : "").trim();
        var machine = normalizeMachineId(lMachine ? lMachine.value : "");
        if (!/^txn_[a-z0-9]{26}$/.test(txn)) {
          showError(lError, "Enter the Paddle transaction ID from your receipt or the page URL (it starts with txn_).");
          if (lTxn) lTxn.focus();
          return;
        }
        if (!email || email.indexOf("@") < 1) {
          showError(lError, "Enter the email address you used at checkout.");
          if (lEmail) lEmail.focus();
          return;
        }
        if (!machine) {
          showError(lError, "Enter your Machine ID in XXXX-XXXX-XXXX-XXXX format. Run the Machine ID helper again if needed.");
          if (lMachine) lMachine.focus();
          return;
        }
        if (lMachine) lMachine.value = machine;
        rememberMachine(machine);
        setBusy(lSubmit, true, "Verifying payment & signing license…");
        postJson("/api/license", { transaction_id: txn, email: email, machine_id: machine }).then(function (res) {
          setBusy(lSubmit, false);
          if (!res.ok || !res.data.license) {
            showError(lError, res.data && res.data.error ? res.data.error : "Could not issue the license right now. Please try again in a moment.");
            if (lSubmit) lSubmit.textContent = "Get my license";
            return;
          }
          currentLicense = res.data.license;
          if (lTokenEl) lTokenEl.textContent = currentLicense;
          if (lResult) lResult.hidden = false;
          if (lSteps) lSteps.hidden = false;
          if (lSubmit) lSubmit.textContent = "Get license again";
          if (lResult && typeof lResult.scrollIntoView === "function") {
            lResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
          }
        });
      });
    }

    if (lDownload) {
      lDownload.addEventListener("click", function () {
        showError(dError, "");
        if (!currentLicense) {
          showError(dError, "Get your license first, then download the installer here.");
          return;
        }
        setBusy(lDownload, true, "Preparing download…");
        requestDownload({ license: currentLicense }).then(function (res) {
          setBusy(lDownload, false);
          if (!res.ok) {
            showError(dError, res.data && res.data.error ? res.data.error : "Could not download the release right now. Please try again.");
            return;
          }
          saveBlob(res.blob, ZIP_NAME);
        });
      });
    }

    if (rForm) {
      rForm.addEventListener("submit", function (e) {
        e.preventDefault();
        showError(rError, "");
        var token = (rInput ? rInput.value : "").replace(/\s+/g, "");
        if (token.indexOf("RR1.") !== 0) {
          showError(rError, "Paste the full license key that starts with RR1.");
          if (rInput) rInput.focus();
          return;
        }
        setBusy(rSubmit, true, "Preparing download…");
        requestDownload({ license: token }).then(function (res) {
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
