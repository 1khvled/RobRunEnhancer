/* RobRun Enhancer site — shared behaviour (no dependencies). */
(function () {
  "use strict";
  var doc = document;
  doc.documentElement.classList.add("js");

  var cfg = window.ROBRUN_CONFIG || {};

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

  // Config-driven links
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
      if (cfg.brand) el.removeAttribute("hidden");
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

  // Copy-to-clipboard buttons (one-line install command)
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

    var continueBtn = doc.querySelector("[data-co-continue]");
    var soonNote = doc.querySelector("[data-co-soon]");
    var link = (cfg.checkout && cfg.checkout[planKey]) || "";
    if (continueBtn) {
      if (link) {
        continueBtn.setAttribute("href", link);
        continueBtn.setAttribute("target", "_blank");
        continueBtn.setAttribute("rel", "noopener");
        continueBtn.removeAttribute("aria-disabled");
        continueBtn.classList.remove("is-disabled");
        continueBtn.textContent = "Continue to secure checkout";
      } else {
        continueBtn.setAttribute("href", "#");
        continueBtn.setAttribute("aria-disabled", "true");
        continueBtn.classList.add("is-disabled");
        continueBtn.textContent = "Checkout opening soon";
        continueBtn.addEventListener("click", function (e) { e.preventDefault(); });
        if (soonNote) soonNote.hidden = false;
      }
    }

    // Highlight the selected plan (single-plan fallback, kept for customised configs)
    Array.prototype.forEach.call(doc.querySelectorAll("[data-co-plan-link]"), function (el) {
      var href = "checkout.html?plan=" + encodeURIComponent(planKey);
      if (el.getAttribute("data-co-plan-link") === planKey) {
        el.classList.add("is-current");
        el.setAttribute("aria-current", "true");
        el.setAttribute("href", href);
      }
    });
  }
})();
