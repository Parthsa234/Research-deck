/* Account offer pages · behaviour.
   Effects adapted from React Bits (MIT + Commons Clause, (c) David Haz,
   https://github.com/DavidHDev/react-bits), ported to plain JS for this site:
   BlurText, RotatingText, CountUp, SpotlightCard, AnimatedList, DotGrid. */
(function () {
  "use strict";
  var motion = document.documentElement.classList.contains("motion");
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- BlurText: split the headline into words ---------- */
  $$(".blur-text").forEach(function (el) {
    var i = 0;
    var walk = function (node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var s = document.createElement("span");
            s.className = "w"; s.style.setProperty("--i", i++); s.textContent = part;
            frag.appendChild(s);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1) { walk(n); }
      });
    };
    walk(el);
    requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("in"); }); });
  });

  /* ---------- RotatingText ---------- */
  $$(".rot").forEach(function (rot) {
    var words = $$(".rot-word", rot), k = 0;
    if (!words.length) return;
    words[0].classList.add("on");
    if (!motion || words.length < 2) return;
    setInterval(function () {
      var cur = words[k]; k = (k + 1) % words.length; var nxt = words[k];
      cur.classList.remove("on"); cur.classList.add("off");
      nxt.classList.remove("off"); nxt.classList.add("on");
      setTimeout(function () { cur.classList.remove("off"); }, 600);
    }, 2400);
  });

  /* ---------- reveal on scroll ---------- */
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      if (e.target.hasAttribute("data-count")) countUp(e.target);
      io.unobserve(e.target);
    });
  }, { threshold: 0.18, rootMargin: "0px 0px -6% 0px" }) : null;
  $$("[data-reveal], [data-flow], [data-count]").forEach(function (el, idx) {
    var sib = el.parentElement ? $$(":scope > [data-reveal]", el.parentElement).indexOf(el) : 0;
    if (sib > 0) el.style.setProperty("--d", Math.min(sib, 6) * 80 + "ms");
    if (io) io.observe(el); else el.classList.add("in");
  });

  /* ---------- CountUp ---------- */
  function countUp(el) {
    var to = parseFloat(el.getAttribute("data-count"));
    if (!motion || !isFinite(to) || to === 0) return;
    var t0 = null, dur = 1400;
    var step = function (t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(to * e);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* ---------- SpotlightCard ---------- */
  document.addEventListener("pointermove", function (ev) {
    var card = ev.target.closest && ev.target.closest(".spot");
    if (!card) return;
    var r = card.getBoundingClientRect();
    card.style.setProperty("--mx", ev.clientX - r.left + "px");
    card.style.setProperty("--my", ev.clientY - r.top + "px");
  }, { passive: true });

  /* ---------- nav: solid on scroll, progress, active link ---------- */
  var nav = $("#nav"), bar = $("#progress"), links = $$(".nav-links a");
  var sections = links.map(function (a) { return $(a.getAttribute("href")); });
  var onScroll = function () {
    var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    nav.classList.toggle("solid", y > 40);
    if (bar) bar.style.width = (h > 0 ? (y / h) * 100 : 0) + "%";
    var cur = -1;
    sections.forEach(function (s, i) { if (s && s.getBoundingClientRect().top < innerHeight * 0.4) cur = i; });
    links.forEach(function (a, i) { a.classList.toggle("on", i === cur); });
  };
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------- AnimatedList: the hero feed ---------- */
  var feed = $(".feed");
  if (feed && motion) {
    var items = $$(".feed-item", feed);
    var visible = 4;
    // Items waiting off-screen; the one that leaves at the bottom joins the back of the queue,
    // so nothing shows twice at once.
    var queue = items.filter(function (it, i) { if (i >= visible) { it.remove(); return true; } return false; });
    var ticks = { signals: $('[data-tick="signals"]'), convos: $('[data-tick="convos"]'), sqls: $('[data-tick="sqls"]') };
    var bump = function (el, by) { if (el) el.textContent = parseInt(el.textContent, 10) + by; };
    setInterval(function () {
      if (document.hidden || !queue.length) return;
      var node = queue.shift();
      node.classList.add("enter");
      feed.insertBefore(node, feed.firstChild);
      requestAnimationFrame(function () { requestAnimationFrame(function () { node.classList.remove("enter"); }); });
      var kids = $$(".feed-item", feed);
      if (kids.length > visible) { var gone = kids[kids.length - 1]; gone.remove(); queue.push(gone); }
      bump(ticks.signals, 3 + Math.floor(Math.random() * 5));
      if (Math.random() > 0.4) bump(ticks.convos, 1);
      var st = node.querySelector(".badge").getAttribute("data-status");
      if (/Qualified|booked|Intro/.test(st)) bump(ticks.sqls, 1);
    }, 2600);
  }

  /* ---------- DotGrid background (canvas) ---------- */
  var cv = $(".dots");
  if (cv && cv.getContext) {
    var ctx = cv.getContext("2d"), W, H, dpr, mx = -999, my = -999, accent;
    var gap = 28;
    var size = function () {
      dpr = Math.min(2, devicePixelRatio || 1);
      W = cv.offsetWidth; H = cv.offsetHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      accent = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#5b8cff";
      draw();
    };
    var draw = function () {
      ctx.clearRect(0, 0, W, H);
      for (var x = gap / 2; x < W; x += gap) for (var y = gap / 2; y < H; y += gap) {
        var d = Math.hypot(x - mx, y - my), near = Math.max(0, 1 - d / 160);
        ctx.fillStyle = near > 0 ? accent : "rgba(255,255,255,.13)";
        ctx.globalAlpha = near > 0 ? 0.25 + near * 0.75 : 1;
        ctx.beginPath(); ctx.arc(x, y, 1.1 + near * 1.8, 0, 6.283); ctx.fill();
      }
      ctx.globalAlpha = 1;
    };
    var raf = 0;
    var hero = cv.parentElement;
    hero.addEventListener("pointermove", function (e) {
      var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top;
      if (!raf) raf = requestAnimationFrame(function () { raf = 0; draw(); });
    }, { passive: true });
    hero.addEventListener("pointerleave", function () { mx = my = -999; draw(); });
    addEventListener("resize", size); size();
  }

  /* ---------- message tabs ---------- */
  $$(".mail").forEach(function (box) {
    var tabs = $$('[role="tab"]', box);
    var select = function (t) {
      tabs.forEach(function (x) {
        var on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
        $("#" + x.getAttribute("aria-controls")).hidden = !on;
      });
    };
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!d) return; var n = tabs[(i + d + tabs.length) % tabs.length]; select(n); n.focus();
      });
    });
  });

  /* ---------- return calculator ---------- */
  var money = function (n) { return n >= 1e6 ? "$" + (n / 1e6).toFixed(n % 1e6 ? 2 : 0).replace(/\.?0+$/, "") + "M" : "$" + Math.round(n / 1000) + "K"; };
  $$("[data-calc]").forEach(function (box) {
    var cfg = JSON.parse(box.getAttribute("data-calc"));
    var inputs = $$("input[data-k]", box);
    var out = function (k, v) { var o = $('[data-o="' + k + '"]', box); if (o) o.textContent = v; };
    var res = function (k, v) { var o = $('[data-r="' + k + '"]', box); if (o) o.textContent = v; };
    var fun = function (i, pct, label) { var b = $('[data-f="' + i + '"]', box), l = $('[data-fl="' + i + '"]', box); if (b) b.style.width = Math.max(2, pct) + "%"; if (l) l.textContent = label; };
    var run = function () {
      var v = {};
      inputs.forEach(function (inp) {
        v[inp.getAttribute("data-k")] = parseFloat(inp.value);
        var p = (inp.value - inp.min) / (inp.max - inp.min) * 100; inp.style.setProperty("--p", p + "%");
      });
      out("sqls", v.sqls); out("show", v.show + "%");
      var meetings = v.sqls * v.show / 100;
      res("meetings", "~" + Math.round(meetings));
      if (cfg.mode === "vc") {
        out("stake", v.stake + "%");
        res("per", "$" + Math.round(cfg.fee / Math.max(1, meetings)).toLocaleString("en-US"));
        var bar = $('[data-r="stakebar"]', box); if (bar) bar.style.width = v.stake + "%";
        res("stakenote", "At a " + v.stake + "% stake, one added company carries the whole quarter.");
        fun(0, 100, v.sqls + " introductions"); fun(1, v.show, Math.round(meetings) + " first meetings"); fun(2, 100 / v.sqls, "1 company you'd want to own");
        return;
      }
      out("close", v.close + "%"); out("value", "$" + v.value.toLocaleString("en-US"));
      var clients = meetings * v.close / 100, lo = Math.floor(clients), hi = Math.ceil(clients);
      if (lo === hi) hi = lo; if (lo < 0) lo = 0;
      res("clients", lo === hi ? String(lo) : lo + "–" + hi);
      var rng = function (a, b) { return a === b ? money(a) : money(a) + "–" + money(b); };
      var x = function (a, b) { var f = function (n) { return (n / cfg.fee).toFixed(1) + "x"; }; return (a === b ? f(a) : f(a) + "–" + f(b)) + " the fee"; };
      res("rev", rng(lo * v.value, hi * v.value)); res("revx", x(lo * v.value, hi * v.value));
      if (cfg.years) {
        out("years", v.years);
        res("life", rng(lo * v.value * v.years, hi * v.value * v.years)); res("lifex", x(lo * v.value * v.years, hi * v.value * v.years));
      } else {
        res("pipe", money(v.sqls * v.value));
      }
      fun(0, 100, v.sqls + " " + (cfg.unit || "SQLs")); fun(1, v.show, "~" + Math.round(meetings) + " held meetings"); fun(2, Math.max(4, clients / v.sqls * 100), (lo === hi ? lo : lo + "–" + hi) + " new clients");
    };
    inputs.forEach(function (i) { i.addEventListener("input", run); });
    run();
  });

  /* ---------- video slot ---------- */
  $$(".video").forEach(function (btn) {
    var src = btn.getAttribute("data-video");
    if (src) btn.setAttribute("data-has", "");
    btn.addEventListener("click", function () {
      if (!src) { var s = btn.querySelector(".video-soon"); if (s) { s.textContent = "Recording now"; } return; }
      var wrap = document.createElement("div"); wrap.className = "video-frame"; wrap.setAttribute("role", "dialog"); wrap.setAttribute("aria-label", "Walkthrough video");
      var media = /\.(mp4|webm)(\?|$)/.test(src) ? '<video src="' + src + '" controls autoplay playsinline></video>'
        : '<iframe src="' + src + '" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="Walkthrough video"></iframe>';
      wrap.innerHTML = media + '<button type="button" aria-label="Close video"><svg><use href="#i-x"/></svg></button>';
      var close = function () { wrap.remove(); btn.focus(); document.removeEventListener("keydown", esc); };
      var esc = function (e) { if (e.key === "Escape") close(); };
      wrap.addEventListener("click", function (e) { if (e.target === wrap || e.target.closest("button")) close(); });
      document.addEventListener("keydown", esc);
      document.body.appendChild(wrap); wrap.querySelector("button").focus();
    });
  });

  /* ---------- one-page checklist as PDF ---------- */
  $$("[data-print]").forEach(function (b) {
    b.addEventListener("click", function () {
      document.body.classList.add("print-one");
      setTimeout(function () { window.print(); document.body.classList.remove("print-one"); }, 50);
    });
  });
})();
