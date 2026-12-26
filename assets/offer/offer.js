/* Offer page behaviour: hero window, small windows, charts, return calculator. No dependencies. */
(function () {
  "use strict";
  var motion = document.documentElement.classList.contains("motion");
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  // One mark per account, drawn on a 24-unit square. Used in the return section.
  var GLYPH = {
    doc: "M5 2h10l4 4v16H5zM15 2v4h4M8.5 11h7M8.5 15h7",
    person: "M12 3a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9zM3.5 21.5c0-4.6 3.6-7 8.5-7s8.5 2.4 8.5 7z",
    bubble: "M2.5 3.5h19v13.5H12l-5 4.5V17H2.5z",
    wave: "M3 9h3.4v6H3zM10.3 3h3.4v18h-3.4zM17.6 7H21v10h-3.4z"
  };

  /* ---------- nav, and hills that drift apart as you scroll ---------- */
  var nav = $(".nav"), links = $$(".nav nav a"), secs = links.map(function (l) { return $(l.getAttribute("href")); });
  var lands = $$(".land").map(function (l) { return { el: l, hills: $$("[data-depth]", l) }; }), queued = false;
  function onScroll() {
    queued = false;
    nav.classList.toggle("stuck", scrollY > 8);
    var on = -1; secs.forEach(function (s, i) { if (s.getBoundingClientRect().top < innerHeight * 0.4) on = i; });
    links.forEach(function (l, i) { l.classList.toggle("on", i === on); });
    if (motion) lands.forEach(function (l) {
      var r = l.el.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
      var p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
      l.hills.forEach(function (h) { h.setAttribute("transform", "translate(0 " + (p * 26 * h.dataset.depth).toFixed(1) + ")"); });
    });
  }
  addEventListener("scroll", function () { if (!queued) { queued = true; requestAnimationFrame(onScroll); } }, { passive: true });
  addEventListener("resize", onScroll); onScroll();

  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { rootMargin: "0px 0px -18% 0px" });
  $$(".gantt,.cases,.win").forEach(function (e) { io.observe(e); });

  /* ---------- hero window: plays the ten days once, then it's yours ---------- */
  var days = $$(".con [role=tab]"), logs = $$(".con-l li"), timer = 0, touched = false;
  function day(i) {
    days.forEach(function (b, k) { b.setAttribute("aria-selected", k === i); b.tabIndex = k === i ? 0 : -1; $("#p" + k).hidden = k !== i; });
    logs.forEach(function (l) { l.classList.toggle("wait", +l.dataset.at > i); });
  }
  function stop() { clearInterval(timer); timer = 0; }
  function take() { touched = true; stop(); }
  days.forEach(function (b, i) {
    b.addEventListener("click", function () { take(); day(i); });
    b.addEventListener("keydown", function (e) {
      var d = /ArrowDown|ArrowRight/.test(e.key) ? 1 : /ArrowUp|ArrowLeft/.test(e.key) ? -1 : 0; if (!d) return;
      e.preventDefault(); take(); var n = (i + d + days.length) % days.length; day(n); days[n].focus();
    });
  });
  $(".con").addEventListener("pointerenter", take);
  $(".con").addEventListener("focusin", take);
  if (motion) {
    var once = new IntersectionObserver(function (e) {
      if (!e[0].isIntersecting) return; once.disconnect(); if (touched) return; var i = 0;
      timer = setInterval(function () { i++; if (i >= days.length) { stop(); return; } day(i); }, 4200);
    }, { threshold: 0.4 });
    once.observe($(".con"));
  }

  /* ---------- what we run ---------- */
  var tabs = $$(".d-tab"), wide = matchMedia("(min-width:861px)");
  function open(b, toggle) {
    var was = b.getAttribute("aria-expanded") === "true";
    tabs.forEach(function (o) {
      var yes = o === b && !(toggle && was && !wide.matches);
      o.setAttribute("aria-expanded", yes); $("#" + o.getAttribute("aria-controls")).classList.toggle("on", yes);
    });
  }
  tabs.forEach(function (b) {
    b.addEventListener("click", function () { open(b, true); });
    b.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse" && wide.matches && b.getAttribute("aria-expanded") !== "true") open(b); });
  });

  /* ---------- closing section: dots that swell in a slow wave ---------- */
  (function () {
    var cv = $(".dots"), cx = cv.getContext("2d"), W, H, raf = 0, seen = false;
    function size() { var d = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0); }
    function draw(t) {
      cx.clearRect(0, 0, W, H); cx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--hi");
      for (var y = 14; y < H; y += 26) for (var x = 14; x < W; x += 26) {
        var away = Math.min(1, Math.abs(x - W / 2) / (W / 2)), w = Math.sin(x * 0.009 + t * 0.7) + Math.sin(y * 0.013 - t * 0.5 + x * 0.004);
        cx.globalAlpha = 0.08 + 0.55 * away * Math.max(0, w / 2); cx.beginPath(); cx.arc(x, y, 1.2 + away * Math.max(0, w) * 0.9, 0, 7); cx.fill();
      }
    }
    function loop(ts) { if (!seen) { raf = 0; return; } draw(ts / 1000); raf = requestAnimationFrame(loop); }
    size(); draw(1); addEventListener("resize", function () { size(); draw(1); });
    if (motion) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen && !raf) raf = requestAnimationFrame(loop); }).observe(cv);
  })();

  /* ---------- return ---------- */
  (function () {
    var box = $("[data-calc]"), c = JSON.parse(box.dataset.calc), units = $("[data-units]", box), sum = $("[data-sum]", box);
    var usd = function (n) { return "$" + (n >= 1e6 ? (n / 1e6).toFixed(2).replace(/0$/, "") + "M" : Math.round(n / 1000) + "K"); };
    var st = {}; $$("input", box).forEach(function (i) { st[i.dataset.k] = +i.value; });
    var fmt = { show: "%", close: "%", stake: "%" };
    function render() {
      Object.keys(st).forEach(function (k) {
        var o = $('[data-o="' + k + '"]', box); if (o) o.textContent = k === "value" ? "$" + st[k].toLocaleString("en-US") : st[k] + (fmt[k] || "");
      });
      var held = Math.round(st.sqls * st.show / 100), won = c.mode === "vc" ? 0 : st.sqls * st.show / 100 * st.close / 100;
      units.style.setProperty("--cols", st.sqls > 48 ? 16 : 10);
      while (units.children.length > st.sqls) units.lastChild.remove();
      while (units.children.length < st.sqls) units.insertAdjacentHTML("beforeend", '<svg viewBox="0 0 24 24"><path d="' + GLYPH[c.glyph] + '"/></svg>');
      var w = Math.round(won);
      Array.prototype.forEach.call(units.children, function (u, i) { u.setAttribute("class", i < w ? "u2" : i < held ? "u1" : ""); });
      if (c.mode === "vc") {
        sum.innerHTML = held + " founder meetings, at about " + usd(c.fee / held) + " each. You need one worth owning " + st.stake + "% of.<small>Against a " + usd(c.fee) + " fee over 90 days.</small>";
      } else {
        var rev = won * st.value, n = won < 10 ? (Math.round(won * 10) / 10) : w;
        sum.innerHTML = held + " meetings, about " + n + " new clients, " + usd(rev) + " in " + (c.metric === "First-project revenue" ? "first-project revenue" : c.metric === "Year-1 new ARR" ? "year-one ARR" : "year-one revenue") + "." +
          "<small>" + (rev / c.fee).toFixed(1) + "x the " + usd(c.fee) + " fee" + (st.years ? " in year one, and " + (rev * st.years / c.fee).toFixed(1) + "x (" + usd(rev * st.years) + ") if clients stay " + st.years + (st.years === 1 ? " year" : " years") : "") + ".</small>";
      }
    }
    $$("input", box).forEach(function (i) { i.addEventListener("input", function () { st[i.dataset.k] = +i.value; render(); }); });
    render();
  })();

  /* ---------- video, print ---------- */
  var vid = $("button.vid");
  if (vid) vid.addEventListener("click", function () {
    var src = vid.dataset.video; if (!src) return;
    var m = document.createElement("div"); m.className = "modal"; m.setAttribute("role", "dialog"); m.setAttribute("aria-label", "Walkthrough video");
    var el = document.createElement(/\.mp4($|\?)/.test(src) ? "video" : "iframe"); el.src = src; el.allow = "autoplay; fullscreen"; if (el.tagName === "VIDEO") { el.controls = true; el.autoplay = true; }
    var x = document.createElement("button"); x.type = "button"; x.textContent = "Close"; m.append(el, x); document.body.append(m); x.focus();
    function close() { m.remove(); removeEventListener("keydown", k); vid.focus(); } function k(e) { if (e.key === "Escape") close(); }
    x.addEventListener("click", close); m.addEventListener("click", function (e) { if (e.target === m) close(); }); addEventListener("keydown", k);
  });
  $("[data-print]").addEventListener("click", function () { print(); });
})();
