/* Offer deck behaviour: slide navigation, the cover field, the outreach sequence, the return calculator. */
(function () {
  "use strict";
  var root = document.documentElement, motion = root.classList.contains("motion");
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var css = function (n) { return getComputedStyle(root).getPropertyValue(n).trim(); };

  // One mark per account, drawn on a 24-unit square. Used on the cover and in the return slide.
  var GLYPH = {
    doc: "M5 2h10l4 4v16H5zM15 2v4h4M8.5 11h7M8.5 15h7",
    person: "M12 3a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9zM3.5 21.5c0-4.6 3.6-7 8.5-7s8.5 2.4 8.5 7z",
    bubble: "M2.5 3.5h19v13.5H12l-5 4.5V17H2.5z",
    wave: "M3 9h3.4v6H3zM10.3 3h3.4v18h-3.4zM17.6 7H21v10h-3.4z"
  };

  /* ---------- slides ---------- */
  var slides = $$(".slide"), ticks = $$(".ticks a"), now = $("[data-now]"), title = $("[data-title]"), cur = 0;
  function mark(i) {
    cur = i;
    ticks.forEach(function (t, k) { t.classList.toggle("on", k <= i); if (k === i) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current"); });
    now.textContent = i + 1; title.textContent = slides[i].dataset.name;
    $("[data-go='-1']").disabled = i === 0; $("[data-go='1']").disabled = i === slides.length - 1;
  }
  function go(i) { i = Math.max(0, Math.min(slides.length - 1, i)); slides[i].scrollIntoView({ behavior: motion ? "smooth" : "auto", block: "start" }); }
  function locate() {
    var mid = innerHeight * 0.45, best = 0;
    slides.forEach(function (s, i) { if (s.getBoundingClientRect().top <= mid) best = i; });
    if (scrollY + innerHeight >= root.scrollHeight - 4) best = slides.length - 1;
    mark(best);
  }
  addEventListener("scroll", locate, { passive: true }); addEventListener("resize", locate); locate();
  $$("[data-go]").forEach(function (b) { b.addEventListener("click", function () { go(cur + +b.dataset.go); }); });
  addEventListener("keydown", function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest("input,[role=tablist],.modal")) return;
    if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); go(cur + 1); }
    else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); go(cur - 1); }
    else if (e.key === "f") present();
  });
  function present() { if (document.fullscreenElement) document.exitFullscreen(); else if (root.requestFullscreen) root.requestFullscreen(); }
  var pb = $("[data-present]"); if (root.requestFullscreen) pb.addEventListener("click", present); else pb.remove();

  var onEnter = {};
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in"); io.unobserve(e.target);
      if (onEnter[e.target.id]) onEnter[e.target.id]();
    });
  }, { rootMargin: "0px 0px -28% 0px" });
  slides.forEach(function (s) { io.observe(s); });

  /* ---------- cover: a market narrows to the leads we hand over ---------- */
  (function () {
    var fig = $(".field"), cfg = JSON.parse(fig.dataset.field), cv = $("canvas", fig), cx = cv.getContext("2d"), cap = $("figcaption b", fig);
    var path = new Path2D(GLYPH[cfg.glyph]), W, H, marks = [], N = cfg.n, t0 = 0, raf = 0, visible = true;
    var on = css("--on"), ink = css("--ink"), main = css("--main"), HOLD = 14;
    var rnd = (function (s) { return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; })(4242);
    function layout() {
      var r = fig.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
      W = r.width; H = r.height; cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0);
      var foot = 84, right = Math.max(20, innerWidth * 0.05 > 80 ? 80 : innerWidth * 0.05), top = 28;
      var iw = W - right, ih = H - foot - top, cell = Math.sqrt(iw * ih / (N * 7));
      var cols = Math.floor(iw / cell), rows = Math.floor(ih / cell), cw = iw / cols, ch = ih / rows;
      var gc = N === 30 ? 6 : N === 20 ? 4 : 5; if (iw > ih * 1.25) gc = N === 40 ? 8 : N === 20 ? 5 : 6;
      var gr = Math.ceil(N / gc), g = Math.min(iw / gc, ih / gr), ox = (iw - g * gc) / 2, oy = top + (ih - g * gr) / 2;
      marks = [];
      for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) marks.push({ x: x * cw + cw / 2, y: top + y * ch + ch / 2, s: Math.min(cw, ch) * 0.56, r: rnd(), d: rnd() });
      marks.slice().sort(function (a, b) { return a.r - b.r; }).forEach(function (m, i) {
        m.sig = i < N * 2.2; m.fit = i < N; m.lab = i < 3 ? i : -1;
      });
      marks.filter(function (m) { return m.fit; }).sort(function (a, b) { return a.y - b.y || a.x - b.x; }).forEach(function (m, i) {
        m.tx = ox + (i % gc + 0.5) * g; m.ty = oy + (Math.floor(i / gc) + 0.5) * g; m.ts = g * 0.66;
      });
    }
    var ease = function (p) { p = Math.max(0, Math.min(1, p)); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
    function draw(t) {
      cx.clearRect(0, 0, W, H);
      var labels = [];
      marks.forEach(function (m) {
        var lit = m.sig ? ease((t - 1.2 - m.d * 1.6) / 0.35) : 0, out = m.fit ? 0 : ease((t - (m.sig ? 4.4 : 3.9) - m.d * 0.6) / 0.6);
        var mv = m.fit ? ease((t - 5.6 - m.d * 0.7) / 1.1) : 0;
        if (out >= 1) return;
        var x = m.x, y = m.y, s = m.s;
        if (m.fit) { x += (m.tx - x) * mv; y += (m.ty - y) * mv; s += (m.ts - s) * mv; }
        cx.save(); cx.translate(x - s / 2, y - s / 2); cx.scale(s / 24, s / 24);
        cx.globalAlpha = (0.5 + 0.5 * lit) * (1 - out);
        cx.lineWidth = 1.7; cx.strokeStyle = lit > 0.5 ? (cfg.glyph === "person" ? ink : on) : on;
        if (lit > 0) { cx.save(); cx.globalAlpha *= lit; cx.fillStyle = on; cx.fill(path); cx.restore(); if (cfg.glyph === "doc" && lit > 0.5) cx.strokeStyle = main; }
        cx.stroke(path); cx.restore();
        if (m.lab >= 0) { var a = Math.min(ease((t - 2.4 - m.lab * 0.5) / 0.3), 1 - ease((t - 5.3) / 0.3)); if (a > 0) labels.push([m, a, cfg.signals[m.lab]]); }
      });
      cx.font = "500 15px Poppins, sans-serif"; cx.textBaseline = "middle";
      labels.forEach(function (l) {
        var w = cx.measureText(l[2]).width + 24, x = Math.min(l[0].x + l[0].s * 0.8, W - w - 20), y = l[0].y;
        cx.save(); cx.beginPath(); cx.rect(x, y - 17, w * l[1], 34); cx.clip();
        cx.fillStyle = ink; cx.fillRect(x, y - 17, w, 34); cx.fillStyle = "#fff"; cx.fillText(l[2], x + 12, y + 1); cx.restore();
      });
      var step = t < 1.3 ? 0 : t < 4 ? 1 : t < 5.8 ? 2 : 3;
      if (cap.textContent !== cfg.steps[step]) cap.textContent = cfg.steps[step];
    }
    function frame(ts) {
      if (!visible) { raf = 0; return; }
      if (!t0) t0 = ts; var t = (ts - t0) / 1000;
      if (t > HOLD + 7) { t0 = ts; t = 0; }
      draw(t); raf = requestAnimationFrame(frame);
    }
    function start() { layout(); if (!motion) { draw(99); return; } if (!raf) raf = requestAnimationFrame(frame); }
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; if (visible && motion && !raf) raf = requestAnimationFrame(frame); }).observe(fig);
    addEventListener("resize", function () { layout(); if (!motion) draw(99); });
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(start);
  })();

  /* ---------- what we run ---------- */
  var tabs = $$(".d-tab"), wide = matchMedia("(min-width:1000px)");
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

  /* ---------- ten-day sequence: plays once, then it's yours ---------- */
  var days = $$(".days button"), rail = $(".rail"), timer = 0;
  function day(i) {
    days.forEach(function (b, k) {
      b.setAttribute("aria-selected", k === i); b.tabIndex = k === i ? 0 : -1; b.classList.toggle("past", k < i);
      $("#p" + k).hidden = k !== i;
    });
    rail.style.setProperty("--at", i === days.length - 1 ? "100%" : days[i].offsetLeft + 9 + "px");
  }
  function stop() { clearInterval(timer); timer = 0; }
  days.forEach(function (b, i) {
    b.addEventListener("click", function () { stop(); day(i); });
    b.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
      e.preventDefault(); stop(); var n = (i + d + days.length) % days.length; day(n); days[n].focus();
    });
  });
  $(".desk").addEventListener("pointerenter", stop);
  onEnter.outreach = function () {
    if (!motion) return; var i = 0;
    timer = setInterval(function () { i++; if (i >= days.length) { stop(); day(0); return; } day(i); }, 4200);
  };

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
  var vid = $(".vid");
  vid.addEventListener("click", function () {
    var src = vid.dataset.video; if (!src) return;
    var m = document.createElement("div"); m.className = "modal"; m.setAttribute("role", "dialog"); m.setAttribute("aria-label", "Walkthrough video");
    var el = document.createElement(/\.mp4($|\?)/.test(src) ? "video" : "iframe"); el.src = src; el.allow = "autoplay; fullscreen"; if (el.tagName === "VIDEO") { el.controls = true; el.autoplay = true; }
    var x = document.createElement("button"); x.type = "button"; x.textContent = "Close"; m.append(el, x); document.body.append(m); x.focus();
    function close() { m.remove(); removeEventListener("keydown", k); vid.focus(); } function k(e) { if (e.key === "Escape") close(); }
    x.addEventListener("click", close); m.addEventListener("click", function (e) { if (e.target === m) close(); }); addEventListener("keydown", k);
  });
  $("[data-print]").addEventListener("click", function () { print(); });
})();
