/* Research library hub: renders deck + shelf from window.LIBRARY. */
(function () {
  "use strict";
  var LIB = window.LIBRARY || [];
  var EMPTY = window.LIBRARY_EMPTY_SLOTS == null ? 2 : window.LIBRARY_EMPTY_SLOTS;
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var pad = function (n) { return (n < 10 ? "0" : "") + n; };
  var url = function (e) { return "/research/" + e.slug + "/"; };
  var thumb = function (e) { return "/research/assets/thumbs/" + e.slug + ".jpg"; };
  var statusChip = function (e) { return e.status === "draft" ? '<span class="chip draft">Draft</span>' : '<span class="chip g">Ready to send</span>'; };

  // totals
  $("t-files").textContent = LIB.length;
  $("t-sources").textContent = LIB.reduce(function (a, e) { return a + (+e.sources || 0); }, 0);

  // ---- deck ----
  var slides = $("slides"), tabs = $("deckTabs"), cur = 0;
  LIB.forEach(function (e, i) {
    var t = document.createElement("button");
    t.type = "button"; t.setAttribute("role", "tab"); t.id = "dt-" + e.slug;
    t.innerHTML = '<span class="n">' + pad(i + 1) + "</span>" + esc(e.company);
    t.addEventListener("click", function () { go(i, true); });
    tabs.appendChild(t);

    var s = document.createElement("article");
    s.className = "slide"; s.id = "slide-" + e.slug; s.hidden = true;
    s.setAttribute("aria-roledescription", "slide"); s.setAttribute("aria-label", (i + 1) + " of " + LIB.length + ": " + e.company);
    s.innerHTML =
      '<a class="frame" href="' + url(e) + '" aria-label="Open the ' + esc(e.company) + ' research file">' +
        '<div class="frame-bar"><i></i><i></i><i></i><span>tagthosegtm.vercel.app' + url(e) + "</span></div>" +
        '<img src="' + thumb(e) + '" alt="First screen of the ' + esc(e.company) + ' research file" width="1200" height="750" loading="' + (i === 0 ? "eager" : "lazy") + '">' +
      "</a>" +
      '<div class="info">' +
        '<div class="row"><span class="label">' + esc(e.file) + '</span><span class="chip">' + esc(e.sector) + "</span>" + statusChip(e) + "</div>" +
        "<h2>" + esc(e.company) + "</h2>" +
        '<p class="head">' + esc(e.headline) + "</p>" +
        "<dl><div><dt>Prepared for</dt><dd>" + esc(e.preparedFor) + "</dd></div>" +
        "<div><dt>Markets</dt><dd>" + esc(e.markets) + "</dd></div>" +
        "<div><dt>Sources</dt><dd>" + esc(e.sources) + " public sources, footnoted</dd></div></dl>" +
        '<div class="kstats">' + (e.stats || []).slice(0, 3).map(function (k) { return "<div><b>" + esc(k.v) + "</b><span>" + esc(k.l) + "</span></div>"; }).join("") + "</div>" +
        '<div class="cta-row"><a class="btn btn-primary" href="' + url(e) + '">Open research file <svg><use href="#i-arrow"/></svg></a>' +
        '<button type="button" class="btn btn-ghost" data-copy="' + url(e) + '"><svg><use href="#i-link"/></svg>Copy link</button><span class="copied" aria-live="polite"></span></div>' +
      "</div>";
    slides.appendChild(s);
  });

  function go(i, focusTab) {
    if (!LIB.length) return;
    cur = (i + LIB.length) % LIB.length;
    LIB.forEach(function (e, k) {
      $("slide-" + e.slug).hidden = k !== cur;
      var t = $("dt-" + e.slug);
      t.setAttribute("aria-selected", k === cur ? "true" : "false");
      t.tabIndex = k === cur ? 0 : -1;
    });
    $("deckCount").textContent = pad(cur + 1) + " / " + pad(LIB.length);
    if (focusTab) $("dt-" + LIB[cur].slug).focus();
    if (history.replaceState) history.replaceState(null, "", "#" + LIB[cur].slug);
  }
  $("prev").addEventListener("click", function () { go(cur - 1); });
  $("next").addEventListener("click", function () { go(cur + 1); });
  document.addEventListener("keydown", function (ev) {
    if ($("deck").hidden || /input|textarea|select/i.test(ev.target.tagName)) return;
    if (ev.key === "ArrowRight") { go(cur + 1); }
    if (ev.key === "ArrowLeft") { go(cur - 1); }
  });

  // copy link
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-copy]"); if (!b) return;
    var full = location.origin + b.getAttribute("data-copy"), note = b.parentNode.querySelector(".copied");
    function done(msg) { if (note) { note.textContent = msg; note.classList.add("on"); setTimeout(function () { note.classList.remove("on"); }, 1800); } }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(full).then(function () { done("Link copied"); }, function () { done(full); });
    else done(full);
  });

  // ---- shelf ----
  var grid = $("shelfGrid");
  LIB.forEach(function (e, i) {
    var a = document.createElement("a");
    a.className = "card-file"; a.href = url(e);
    a.innerHTML = '<img src="' + thumb(e) + '" alt="" width="1200" height="750" loading="lazy">' +
      '<div class="body"><div class="row" style="display:flex;gap:8px;flex-wrap:wrap"><span class="label">' + pad(i + 1) + " · " + esc(e.file) + "</span>" + statusChip(e) + "</div>" +
      "<h3>" + esc(e.company) + "</h3><p>" + esc(e.headline) + "</p>" +
      '<div class="foot-row"><span>' + esc(e.sector) + " · " + esc(e.sources) + ' sources</span><b>Open <svg><use href="#i-arrow"/></svg></b></div></div>';
    grid.appendChild(a);
  });
  for (var j = 0; j < EMPTY; j++) {
    var s = document.createElement("div");
    s.className = "slot";
    s.innerHTML = '<div><svg aria-hidden="true"><use href="#g-plus"/></svg></div><div><b>Empty slot</b><span>Next research file goes here</span></div>';
    grid.appendChild(s);
  }

  // ---- view toggle ----
  var vt = [$("tab-deck"), $("tab-shelf")];
  function view(which) {
    var deck = which === "deck";
    $("deck").hidden = !deck; $("shelf").hidden = deck;
    vt[0].setAttribute("aria-selected", deck); vt[1].setAttribute("aria-selected", !deck);
    vt[0].tabIndex = deck ? 0 : -1; vt[1].tabIndex = deck ? -1 : 0;
    if (!deck && history.replaceState) history.replaceState(null, "", "#shelf");
    if (deck) go(cur);
  }
  vt[0].addEventListener("click", function () { view("deck"); });
  vt[1].addEventListener("click", function () { view("shelf"); });
  vt.forEach(function (b, i) { b.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); var o = vt[1 - i]; o.click(); o.focus(); } }); });

  // start: #shelf, #<slug>, or first file
  var h = location.hash.slice(1);
  var idx = LIB.findIndex(function (e) { return e.slug === h; });
  if (h === "shelf") view("shelf"); else go(idx >= 0 ? idx : 0);
})();
