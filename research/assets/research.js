/* Tagthose GTM — research file interactions.
   Content works without JS; JS adds the process rail state, tabs,
   the return calculator and restrained GSAP motion. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasGsap = typeof window.gsap !== "undefined" && typeof window.ScrollTrigger !== "undefined";
  if (!hasGsap) doc.classList.remove("js-motion");

  /* ---------- source count (single source of truth: the list) ---------- */
  var nSrc = document.querySelectorAll("#srcList li").length;
  ["srcCountLede", "srcCountStamp"].forEach(function (id) { var el = document.getElementById(id); if (el) el.textContent = nSrc; });
  document.querySelectorAll("[data-src-total]").forEach(function (el) { el.textContent = nSrc; });

  /* ---------- process rail, stage label, progress, mobile CTA ---------- */
  var stages = Array.prototype.slice.call(document.querySelectorAll("[data-stage]"));
  var railItems = Array.prototype.slice.call(document.querySelectorAll("#railList li"));
  var fill = document.getElementById("railFill");
  var stageName = document.getElementById("stageName");
  var bar = document.getElementById("progressBar");
  var mcta = document.getElementById("mcta");
  var cover = document.getElementById("cover");
  var nextSec = document.getElementById("next");

  function setActive(i) {
    railItems.forEach(function (li, k) {
      li.classList.toggle("on", k === i);
      li.classList.toggle("done", k < i);
      var a = li.querySelector("a");
      if (k === i) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current");
    });
    if (stageName) stageName.textContent = i < 0 ? "Cover" : stages[i].getAttribute("data-stage");
    if (fill && railItems[i]) {
      var li = railItems[i];
      fill.style.height = (li.offsetTop + li.offsetHeight / 2 - 8) + "px";
    } else if (fill) fill.style.height = "0";
  }

  function onScroll() {
    var y = window.scrollY, vh = window.innerHeight, mark = y + vh * 0.35, cur = -1;
    stages.forEach(function (s, i) { if (s.getBoundingClientRect().top + y <= mark) cur = i; });
    setActive(cur);
    var max = document.documentElement.scrollHeight - vh;
    if (bar) bar.style.width = (max > 0 ? (y / max) * 100 : 0) + "%";
    if (mcta && cover && nextSec) {
      var past = cover.getBoundingClientRect().bottom < 0;
      var atEnd = nextSec.getBoundingClientRect().top < vh;
      mcta.classList.toggle("show", past && !atEnd);
    }
  }
  var ticking = false;
  window.addEventListener("scroll", function () { if (!ticking) { requestAnimationFrame(function () { onScroll(); ticking = false; }); ticking = true; } }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* ---------- tabs (sample messages) ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.msg-tabs [role="tab"]'));
  function selectTab(t, focus) {
    tabs.forEach(function (x) {
      var on = x === t;
      x.setAttribute("aria-selected", on ? "true" : "false");
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) t.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { selectTab(t); });
    t.addEventListener("keydown", function (e) {
      var k = e.key, n = null;
      if (k === "ArrowRight" || k === "ArrowDown") n = tabs[(i + 1) % tabs.length];
      if (k === "ArrowLeft" || k === "ArrowUp") n = tabs[(i - 1 + tabs.length) % tabs.length];
      if (k === "Home") n = tabs[0];
      if (k === "End") n = tabs[tabs.length - 1];
      if (n) { e.preventDefault(); selectTab(n, true); }
    });
  });

  /* ---------- return calculator ---------- */
  var FEE = 60000;
  var $ = function (id) { return document.getElementById(id); };
  var inSql = $("c-sql"), inShow = $("c-show"), inClose = $("c-close"), inRev = $("c-rev"), inYrs = $("c-yrs");
  var segBtns = Array.prototype.slice.call(document.querySelectorAll(".seg button"));
  function money(n) { return "$" + Math.round(n).toLocaleString("en-US"); }
  function k(n) { return n >= 1e6 ? "$" + (n / 1e6).toFixed(2).replace(/\.?0+$/, "") + "M" : "$" + Math.round(n / 1000) + "K"; }
  function x(n) { return (Math.round((n / FEE) * 10) / 10).toFixed(1) + "x"; }
  function xr(a, b) { var l = Math.floor((a / FEE) * 10 + 1e-9) / 10, h = Math.round((b / FEE) * 10) / 10; return l === h ? l.toFixed(1) + "x" : l.toFixed(1) + "x–" + h.toFixed(1) + "x"; }
  function range(lo, hi, f) { return lo === hi ? f(lo) : f(lo) + "–" + f(hi); }
  function paint(r) { var p = (r.value - r.min) / (r.max - r.min) * 100; r.style.setProperty("--p", p + "%"); }
  function calc() {
    if (!inSql) return;
    var sql = +inSql.value, show = +inShow.value / 100, close = +inClose.value / 100, rev = +inRev.value, yrs = inYrs ? +inYrs.value : 1;
    var mode = (document.querySelector(".calc") || {}).getAttribute ? document.querySelector(".calc").getAttribute("data-third") : null;
    var c = sql * show * close, lo = Math.floor(c + 1e-9), hi = Math.ceil(c - 1e-9);
    if (hi < lo) hi = lo;
    $("o-sql").textContent = sql; $("o-show").textContent = Math.round(show * 100) + "%";
    $("o-close").textContent = Math.round(close * 100) + "%"; $("o-rev").textContent = money(rev); if ($("o-yrs")) $("o-yrs").textContent = yrs;
    $("r-cl").textContent = range(lo, hi, String);
    $("r-y1").textContent = range(lo * rev, hi * rev, k);
    $("r-y1x").textContent = xr(lo * rev, hi * rev) + " the fee";
    var ltx = $("r-ltx");
    if (mode === "pipeline") {
      $("r-ltl").textContent = "Qualified pipeline";
      $("r-lt").textContent = k(sql * rev);
      ltx.textContent = sql + " SQLs × " + k(rev) + ", our calculation";
    } else {
      $("r-ltl").textContent = yrs + "-year value";
      $("r-lt").textContent = range(lo * rev * yrs, hi * rev * yrs, k);
      ltx.textContent = xr(lo * rev * yrs, hi * rev * yrs) + " the fee";
      ltx.classList.toggle("warn", hi * rev * yrs / FEE < 2);
    }
    [inSql, inShow, inClose, inRev, inYrs].forEach(function (r) { if (r) paint(r); });
    segBtns.forEach(function (b) { b.setAttribute("aria-pressed", +b.dataset.rev === rev ? "true" : "false"); });
    // the funnel mirrors the calculator
    var f = document.querySelectorAll("#funnel b");
    if (f.length === 3) { f[0].textContent = sql; f[1].textContent = "~" + Math.round(sql * show); f[2].textContent = range(lo, hi, String); }
  }
  [inSql, inShow, inClose, inRev, inYrs].forEach(function (r) { if (r) r.addEventListener("input", calc); });
  segBtns.forEach(function (b) { b.addEventListener("click", function () { inRev.value = b.dataset.rev; calc(); }); });
  calc();

  /* ---------- founder-introduction calculator (fund pages) ---------- */
  var iIntro = $("c-intro"), iShow2 = $("c-ishow");
  function calcIntro() {
    if (!iIntro) return;
    var n = +iIntro.value, s = +iShow2.value / 100, m = Math.round(n * s);
    $("o-intro").textContent = n; $("o-ishow").textContent = Math.round(s * 100) + "%";
    $("r-meet").textContent = "~" + m;
    $("r-per").textContent = money(FEE / Math.max(m, 1));
    [iIntro, iShow2].forEach(paint);
    var f = document.querySelectorAll("#funnel b");
    if (f.length === 3) { f[0].textContent = n; f[1].textContent = "~" + m; }
  }
  [iIntro, iShow2].forEach(function (r) { if (r) r.addEventListener("input", calcIntro); });
  calcIntro();

  /* ---------- optional Loom walkthrough ---------- */
  var cfg = window.RESEARCH || {};
  if (cfg.loom && /^https:\/\/www\.loom\.com\/embed\//.test(cfg.loom)) {
    var loom = $("loom"), ifr = document.createElement("iframe");
    ifr.src = cfg.loom; ifr.title = "Walkthrough video"; ifr.loading = "lazy"; ifr.allow = "fullscreen";
    loom.querySelector(".frame").appendChild(ifr); loom.classList.add("on");
  }

  /* ---------- CTA analytics hook ---------- */
  window.dataLayer = window.dataLayer || [];
  document.querySelectorAll("[data-cta]").forEach(function (a) {
    a.addEventListener("click", function () { window.dataLayer.push({ event: "cta_click", cta: a.dataset.cta, account: document.body.getAttribute("data-account") || "" }); });
  });

  /* ---------- motion (GSAP) ---------- */
  if (!hasGsap || reduce) return;
  var gsap = window.gsap; gsap.registerPlugin(window.ScrollTrigger);

  // Reveal: one quiet move per block, no stagger storms.
  gsap.utils.toArray("[data-reveal]").forEach(function (el) {
    gsap.to(el, { opacity: 1, y: 0, duration: 0.7, ease: "power3.out",
      scrollTrigger: { trigger: el, start: "top 88%", once: true } });
  });

  // Counters
  gsap.utils.toArray("[data-count]").forEach(function (el) {
    var end = parseFloat(el.dataset.count), dec = +(el.dataset.dec || 0);
    var pre = el.dataset.prefix || "", suf = el.dataset.suffix || "", comma = el.hasAttribute("data-comma");
    var small = el.querySelector("small"), smallHTML = small ? small.outerHTML : "";
    var o = { v: 0 };
    function fmt(v) { var s = v.toFixed(dec); if (comma) s = Math.round(v).toLocaleString("en-US"); return pre + s + suf + smallHTML; }
    el.innerHTML = fmt(0);
    gsap.to(o, { v: end, duration: 1.4, ease: "power2.out",
      scrollTrigger: { trigger: el, start: "top 90%", once: true },
      onUpdate: function () { el.innerHTML = fmt(o.v); }, onComplete: function () { el.innerHTML = fmt(end); } });
  });

  // Process flows: nodes appear in order, like a diagram being drawn.
  gsap.utils.toArray(".pf, .flowrow").forEach(function (fl) {
    var tl = gsap.timeline({ scrollTrigger: { trigger: fl, start: "top 78%", once: true } });
    fl.querySelectorAll(".nd, .ar, .side, .dashline").forEach(function (el, i) {
      var isNode = el.classList.contains("nd") || el.classList.contains("side");
      tl.from(el, isNode ? { opacity: 0, y: 12, duration: 0.45, ease: "power2.out" } : { opacity: 0, duration: 0.3 }, i * 0.08);
    });
  });

  // Funnel bars grow from left
  var fbars = document.querySelectorAll("#funnel div");
  fbars.forEach(function (d) { d.style.setProperty("--s", 0); });
  window.ScrollTrigger.create({ trigger: "#funnel", start: "top 85%", once: true,
    onEnter: function () { fbars.forEach(function (d, i) { setTimeout(function () { d.style.setProperty("--s", 1); }, i * 180); }); } });
})();
