#!/usr/bin/env python3
"""Build every account offer page from tools/accounts.py.

    python3 tools/build.py            # writes /<slug>/index.html for each account

Shared styling lives in /assets/offer/offer.css and behaviour in /assets/offer/offer.js.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accounts import ACCOUNTS, COMMON_TEAM  # noqa: E402

FEE_MONTH = 20000
MONTHS = 3
DATE = "December 2026"


def rich(s):
    """Allow the small markup set the copy uses; <v>x</v> becomes a placeholder chip."""
    return re.sub(r"<v>(.*?)</v>", r'<span class="v">\1</span>', s or "")


def plain(s):
    return html.escape(re.sub(r"<[^>]+>", "", s or ""), quote=True)


ICONS = """
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="i-arrow" viewBox="0 0 16 16"><path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-check" viewBox="0 0 16 16"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="i-x" viewBox="0 0 16 16"><path d="M4.5 4.5l7 7M11.5 4.5l-7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
  <symbol id="i-play" viewBox="0 0 16 16"><path d="M5 3.2v9.6L13 8z" fill="currentColor"/></symbol>
  <symbol id="i-print" viewBox="0 0 16 16"><path d="M4 6V2h8v4M4 12H2.5V7.5A1.5 1.5 0 0 1 4 6h8a1.5 1.5 0 0 1 1.5 1.5V12H12M4 10h8v4H4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 2.5l8 3v6.2c0 4.8-3.3 8.6-8 9.8-4.7-1.2-8-5-8-9.8V5.5z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M8.5 12l2.4 2.4 4.6-4.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="f-0" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="12" r="5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 12l6-6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/></symbol>
  <symbol id="f-1" viewBox="0 0 24 24"><path d="M3.5 5h17l-6.5 7.5V19l-4 2v-8.5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></symbol>
  <symbol id="f-2" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M4.5 20.5c.8-4 3.8-6.5 7.5-6.5s6.7 2.5 7.5 6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>
  <symbol id="f-3" viewBox="0 0 24 24"><path d="M3 11.5L21 3l-6.5 18-3.2-7.3z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M11.3 13.7L21 3" stroke="currentColor" stroke-width="1.6"/></symbol>
  <symbol id="f-4" viewBox="0 0 24 24"><circle cx="12" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9 10l2.2 2.2L15.2 8M8.5 15.5L7 22l5-2.5 5 2.5-1.5-6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
  <symbol id="f-5" viewBox="0 0 24 24"><path d="M2.5 11l4.5-4 4 1.5 4-1.5 6.5 5-7.5 7.5a2 2 0 0 1-2.8 0z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M11 8.5L8 11.5a1.8 1.8 0 0 0 2.5 2.5l2-1.8 3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></symbol>
</svg>"""


def section_head(no, label, title, intro=""):
    i = f'<p class="intro" data-reveal>{intro}</p>' if intro else ""
    return (f'<div class="sec-head" data-reveal><span class="no">{no:02d}</span><span class="tag">{label}</span></div>'
            f'<h2 data-reveal>{title}</h2>{i}')


def page(a):
    c = a["company"]
    slug = a["slug"]
    fee_total = FEE_MONTH * MONTHS
    contact = f"/contact?ref={slug}"
    calc = dict(a["calc"], fee=fee_total, unit=a["unit"])

    # ---------- hero feed (AnimatedList-style)
    feed = "".join(
        f'<li class="feed-item"><span class="pulse" aria-hidden="true"></span><div><b>{html.escape(s)}</b><small>{html.escape(w)}</small></div>'
        f'<span class="badge" data-status="{html.escape(st)}">{html.escape(st)}</span></li>'
        for s, w, st in a["feed"])

    marquee_items = "".join(f'<li><span class="dot" aria-hidden="true"></span>{html.escape(m)}</li>' for m in a["marquee"])

    rotating = "".join(f'<span class="rot-word">{html.escape(r)}</span>' for r in a["rotating"])

    # ---------- checklist
    do = "".join(f'<li data-reveal><span class="tick"><svg><use href="#i-check"/></svg></span>{rich(x)}</li>' for x in a["checklist_do"])
    never = "".join(f'<li data-reveal><span class="cross"><svg><use href="#i-x"/></svg></span>{rich(x)}</li>' for x in a["checklist_never"])
    ask = "".join(f"<li>{rich(x)}</li>" for x in a["only_ask"])

    # ---------- solutions
    sols = "".join(
        f'<article class="spot sol" data-reveal><span class="sol-n">0{i+1}</span><h3>{rich(t)}</h3>'
        f'<p class="pain"><span>Today</span>{rich(p)}</p><p class="fix"><span>With us</span>{rich(f)}</p></article>'
        for i, (t, p, f) in enumerate(a["solutions"]))

    # ---------- flow
    flow = "".join(
        f'<li class="node" style="--i:{i}"><span class="node-ic"><svg><use href="#f-{i}"/></svg></span>'
        f'<span class="node-n">{i+1:02d}</span><b>{html.escape(t)}</b><small>{rich(d)}</small></li>'
        for i, (t, d) in enumerate(a["flow"]))
    signals = "".join(f'<li>{html.escape(m)}</li>' for m in a["marquee"])

    # ---------- plays
    plays = "".join(
        f'<article class="spot play" data-reveal><header><span class="chip">{html.escape(tag)}</span><span class="weeks">{html.escape(wk)}</span></header>'
        f'<h3>{rich(t)}</h3><p>{rich(who)}</p><p class="why"><b>Why</b> {rich(why)}</p></article>'
        for tag, wk, t, who, why in a["plays"])
    markets = "".join(f'<li><svg viewBox="0 0 12 16" aria-hidden="true"><path d="M6 15s5-5.2 5-9A5 5 0 0 0 1 6c0 3.8 5 9 5 9z" fill="currentColor"/><circle cx="6" cy="6" r="1.8" fill="var(--ink)"/></svg>{html.escape(m)}</li>' for m in a["markets"])

    # ---------- messages
    tabs, panes = [], []
    for i, (label, to, subj, body, note) in enumerate(a["messages"]):
        sel = "true" if i == 0 else "false"
        tabs.append(f'<button type="button" role="tab" id="mt{i}" aria-controls="mp{i}" aria-selected="{sel}"{"" if i == 0 else " tabindex=\"-1\""}>{html.escape(label)}</button>')
        subj_row = f'<div><span>Subject</span>{rich(subj)}</div>' if subj else ""
        chan = "LinkedIn" if subj is None else "Neutral brand · separate domain"
        panes.append(
            f'<div class="pane" role="tabpanel" id="mp{i}" aria-labelledby="mt{i}"{"" if i == 0 else " hidden"}>'
            f'<div class="mail-meta"><div><span>From</span>{chan}</div><div><span>To</span>{rich(to)}</div>{subj_row}</div>'
            f'<div class="mail-body">{rich(body)}</div><p class="mail-note"><svg><use href="#i-shield"/></svg>{rich(note)}</p></div>')
    card = "".join(f'<div><dt>{html.escape(k)}</dt><dd>{rich(v)}</dd></div>' for k, v in a["card"])

    # ---------- timeline
    weeks = "".join(f"<span>W{w}</span>" for w in range(1, 13))
    rows = "".join(
        f'<div class="g-row"><div class="g-label"><b>{html.escape(l)}</b><small>{html.escape(n)}</small></div>'
        f'<div class="g-track"><span class="g-bar {k}" style="--s:{s};--e:{e}"></span></div></div>'
        for l, s, e, k, n in a["timeline"])

    # ---------- numbers
    stats = "".join(
        f'<div class="stat spot" data-reveal><div class="v"><span data-count="{v}">{v}</span></div><b>{html.escape(l)}</b><small>{html.escape(d)}</small></div>'
        for v, l, d in a["stats"])

    if calc["mode"] == "vc":
        calc_html = f"""
        <div class="calc-in">
          <label>Founder introductions <output data-o="sqls"></output><input type="range" min="10" max="40" step="1" value="{calc['sqls']}" data-k="sqls"></label>
          <label>Founders who take the meeting <output data-o="show"></output><input type="range" min="40" max="100" step="5" value="{calc['show']}" data-k="show"></label>
          <label>Your entry stake <output data-o="stake"></output><input type="range" min="10" max="80" step="5" value="{calc['stake']}" data-k="stake"></label>
        </div>
        <div class="calc-out">
          <div><span>First meetings held</span><b data-r="meetings"></b></div>
          <div><span>Fee per founder meeting</span><b data-r="per"></b></div>
          <div class="wide"><span>One added company at your stake</span><div class="stake-bar"><i data-r="stakebar"></i></div><small data-r="stakenote"></small></div>
        </div>"""
    else:
        years = (f'<label>Years a client stays <output data-o="years"></output><input type="range" min="1" max="8" step="1" value="{calc["years"]}" data-k="years"></label>'
                 if calc.get("years") else "")
        extra = (f'<div><span>{html.escape(calc["metric_years"])}</span><b data-r="life"></b><small data-r="lifex"></small></div>' if calc.get("years")
                 else '<div><span>Qualified pipeline</span><b data-r="pipe"></b><small>SQLs × value, our calculation</small></div>')
        calc_html = f"""
        <div class="calc-in">
          <label>{html.escape(a['unit'])} delivered <output data-o="sqls"></output><input type="range" min="10" max="80" step="1" value="{calc['sqls']}" data-k="sqls"></label>
          <label>Show rate <output data-o="show"></output><input type="range" min="40" max="100" step="5" value="{calc['show']}" data-k="show"></label>
          <label>Close rate on held meetings <output data-o="close"></output><input type="range" min="5" max="40" step="1" value="{calc['close']}" data-k="close"></label>
          <label>{html.escape(calc['value_label'])} <output data-o="value"></output><input type="range" min="5000" max="100000" step="1000" value="{calc['value']}" data-k="value"><small>{html.escape(calc['value_note'])}</small></label>
          {years}
        </div>
        <div class="calc-out">
          <div><span>Held meetings</span><b data-r="meetings"></b></div>
          <div><span>New clients</span><b data-r="clients"></b></div>
          <div><span>{html.escape(calc['metric'])}</span><b data-r="rev"></b><small data-r="revx"></small></div>
          {extra}
        </div>"""

    team = "".join(
        f'<article class="person spot" data-reveal><span class="avatar">{k}</span><div><b>{COMMON_TEAM[k][0]}</b><small>{COMMON_TEAM[k][1]}</small>'
        f'<ul>{"".join(f"<li>{html.escape(x)}</li>" for x in a["team"][k])}</ul></div></article>'
        for k in ("D", "M"))
    faq = "".join(f'<details data-reveal><summary>{html.escape(q)}<span aria-hidden="true">+</span></summary><p>{rich(ans)}</p></details>' for q, ans in a["faq"])

    video = a.get("video", "")
    nav = [("offer", "The offer"), ("how", "How it works"), ("handoff", "Handoff"), ("numbers", "Numbers"), ("next", "Next step")]
    navlinks = "".join(f'<a href="#{i}">{t}</a>' for i, t in nav)

    return f"""<!doctype html>
<html lang="en" style="--accent:{a['accent']};--accent-2:{a['accent2']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{plain(a['title'])} · Prepared for {plain(c)}</title>
<meta name="description" content="{plain(a['sub'])}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0a0c11">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/hanken-grotesk-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/offer/offer.css">
<script>document.documentElement.classList.add('js');if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('motion');</script>
</head>
<body>
{ICONS}
<a class="skip" href="#offer">Skip to the offer</a>

<header class="nav" id="nav">
  <div class="wrap nav-in">
    <a class="brand" href="#top"><i aria-hidden="true"></i>Tagthose GTM<span class="for">for {html.escape(c)}</span></a>
    <nav class="nav-links" aria-label="Sections">{navlinks}</nav>
    <a class="btn btn-accent btn-sm" href="{contact}" data-cta="nav">Book 20 minutes</a>
  </div>
  <div class="progress" aria-hidden="true"><span id="progress"></span></div>
</header>

<main>
<!-- 01 · HERO -->
<section class="hero" id="top" aria-labelledby="hero-h">
  <canvas class="dots" aria-hidden="true"></canvas>
  <div class="aurora" aria-hidden="true"><i></i><i></i><i></i></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow"><span class="live" aria-hidden="true"></span>{html.escape(a['eyebrow'])} · {DATE}</p>
      <h1 id="hero-h" class="blur-text">{a['headline']}</h1>
      <p class="sub">{rich(a['sub'])}</p>
      <p class="rotator" aria-label="Who we reach: {plain(', '.join(a['rotating']))}">We reach <span class="rot" aria-hidden="true">{rotating}</span></p>
      <div class="cta-row">
        <a class="btn star" href="{contact}" data-cta="hero"><span>Book 20 minutes</span><svg><use href="#i-arrow"/></svg></a>
        <a class="btn btn-ghost" href="#offer">See the offer on one page</a>
      </div>
      <button type="button" class="video" data-video="{html.escape(video)}" aria-label="Play the walkthrough video recorded for {plain(c)}">
        <span class="video-thumb" aria-hidden="true"><span class="play-btn"><svg><use href="#i-play"/></svg></span><span class="wave"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span></span>
        <span class="video-txt"><b>Watch the walkthrough</b><small>Recorded for {html.escape(c)} · about 3 min</small></span>
        <span class="video-soon">Coming soon</span>
      </button>
    </div>

    <div class="console" data-reveal aria-label="Illustration: what the outbound lane looks like week to week">
      <div class="console-bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>{html.escape(c)} lane · live view</span><span class="tagline">Sample</span></div>
      <div class="kpis">
        <div><small>Signals this week</small><b data-tick="signals">148</b></div>
        <div><small>Conversations</small><b data-tick="convos">37</b></div>
        <div><small>{html.escape(a['unit'])} to {html.escape(a['reps'])}</small><b data-tick="sqls">4</b></div>
      </div>
      <svg class="spark" viewBox="0 0 300 60" preserveAspectRatio="none" aria-hidden="true">
        <defs><linearGradient id="sg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".45"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>
        <path class="spark-fill" d="M0 52 L25 48 L50 50 L75 41 L100 44 L125 35 L150 37 L175 27 L200 30 L225 20 L250 22 L275 12 L300 8 L300 60 L0 60Z" fill="url(#sg)"/>
        <path class="spark-line" d="M0 52 L25 48 L50 50 L75 41 L100 44 L125 35 L150 37 L175 27 L200 30 L225 20 L250 22 L275 12 L300 8" fill="none" stroke="var(--accent)" stroke-width="2"/>
      </svg>
      <ul class="feed" aria-live="off">{feed}</ul>
      <p class="console-foot">Illustrative data. Every signal is public; every message is sent under a neutral brand.</p>
    </div>
  </div>
  <div class="marquee" aria-label="Signals we track"><ul class="m-track">{marquee_items}</ul><ul class="m-track" aria-hidden="true">{marquee_items}</ul></div>
</section>

<!-- 02 · ONE-PAGE CHECKLIST -->
<section class="sec checklist" id="offer" aria-labelledby="offer-h">
  <div class="wrap">
    {section_head(2, "The offer on one page", f'<span id="offer-h">Everything in the offer, <em>on one page.</em></span>', f"We find the buyers, run the outreach and qualify every reply. A lead only reaches {html.escape(a['reps'])} once it is ready for a call.")}
    <div class="bento">
      <article class="spot b-do" data-reveal>
        <header><span class="chip chip-accent">What we do</span><button type="button" class="print" data-print><svg><use href="#i-print"/></svg>Save as PDF</button></header>
        <ul class="list-do">{do}</ul>
      </article>
      <article class="spot b-never" data-reveal>
        <header><span class="chip">What we need from your team</span></header>
        <p class="big-zero">Nothing.</p>
        <ul class="list-never">{never}</ul>
        <div class="asks"><span>The only asks</span><ul>{ask}</ul></div>
      </article>
      <article class="spot b-price" data-reveal>
        <div><small>Fee</small><b>$20K<span>/ month</span></b></div>
        <div><small>Term</small><b>90<span> days</span></b></div>
        <div><small>Committed</small><b>{html.escape(a['commit'])}<span> {html.escape(a['unit'])}, minimum</span></b></div>
        <div><small>Your name in outreach</small><b>Never</b></div>
      </article>
    </div>
  </div>
</section>

<!-- 03 · SOLUTION (pain points folded in) -->
<section class="sec" id="solution" aria-labelledby="sol-h">
  <div class="wrap">
    {section_head(3, "What changes", f'<span id="sol-h">What changes for {html.escape(c)}</span>')}
    <div class="grid-3">{sols}</div>
  </div>
</section>

<!-- 04 · HOW IT WORKS -->
<section class="sec dark" id="how" aria-labelledby="how-h">
  <div class="wrap">
    {section_head(4, "How it works", '<span id="how-h">A signal engine that runs <em>every week.</em></span>', "Every message is triggered by something that just changed at the buyer. We never use a bought list.")}
    <ol class="flow" data-flow>{flow}<span class="flow-line" aria-hidden="true"><i></i></span></ol>
    <div class="anon" data-reveal>
      <svg class="anon-ic"><use href="#i-shield"/></svg>
      <div><b>Your name stays out of it.</b><p>Outreach runs under a separate, neutral brand on separate domains. {rich(a.get("anon", f"The name {html.escape(c)} never appears in a message, and neither do your product names or your clients."))} Your team only meets a lead once it's qualified.</p></div>
    </div>
    <ul class="pills" data-reveal aria-label="Signals we track">{signals}</ul>
  </div>
</section>

<!-- 05 · WHO WE GO AFTER -->
<section class="sec" id="who" aria-labelledby="who-h">
  <div class="wrap">
    {section_head(5, "Who we go after", '<span id="who-h">Three lanes, <em>in the order they pay off.</em></span>')}
    <div class="grid-3">{plays}</div>
    <div class="markets" data-reveal><span class="tag">Markets</span><ul>{markets}</ul><p>{rich(a['buyers'])}</p></div>
  </div>
</section>

<!-- 06 · HANDOFF -->
<section class="sec tint" id="handoff" aria-labelledby="ho-h">
  <div class="wrap">
    {section_head(6, "The handoff", f'<span id="ho-h">We start the conversation. <em>{html.escape(a["reps"][0].upper() + a["reps"][1:])} take it from there.</em></span>', "Draft copy below. You approve every template before launch.")}
    <div class="handoff">
      <div class="mail" data-reveal>
        <div class="mail-tabs" role="tablist" aria-label="Sample messages">{''.join(tabs)}</div>
        {''.join(panes)}
      </div>
      <div class="handoff-arrow" aria-hidden="true"><span>qualified</span><svg viewBox="0 0 60 20"><path d="M2 10h52M46 3l8 7-8 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
      <div class="sqlcard" data-reveal>
        <header><span class="chip chip-accent">{html.escape(a['card_title'])}</span><span class="stamp">Ready for {html.escape(a['reps'])}</span></header>
        <dl>{card}</dl>
        <footer><svg><use href="#i-check"/></svg>Delivered the same business day</footer>
      </div>
    </div>
  </div>
</section>

<!-- 07 · TIMELINE -->
<section class="sec" id="timeline" aria-labelledby="tl-h">
  <div class="wrap">
    {section_head(7, "The 90 days", '<span id="tl-h">Live in week 3. <em>Reviewed in month 3.</em></span>')}
    <div class="gantt" data-reveal role="img" aria-label="90-day timeline: setup in weeks 1 and 2, outreach live from week 3, handoffs from week 3 to week 12">
      <div class="g-row g-head"><div class="g-label"></div><div class="g-track g-weeks">{weeks}</div></div>
      {rows}
      <div class="g-legend"><span><i class="setup"></i>Setup</span><span><i class="live"></i>Live outreach</span><span><i class="out"></i>Handoffs to {html.escape(a['reps'])}</span></div>
    </div>
  </div>
</section>

<!-- 08 · NUMBERS -->
<section class="sec dark" id="numbers" aria-labelledby="num-h">
  <div class="wrap">
    {section_head(8, "The numbers", '<span id="num-h">Numbers you can <em>hold us to.</em></span>', "Show and close rates are our planning assumptions. Move the sliders to your own numbers.")}
    <div class="grid-3 stats">{stats}</div>
    <div class="calc" data-calc='{html.escape(json.dumps(calc), quote=True)}' data-reveal>
      <header><b>Return calculator</b><span>Against a ${fee_total:,} fee · $20K a month for 3 months</span></header>
      <div class="calc-grid">{calc_html}</div>
      <div class="funnel" aria-hidden="true"><div><i data-f="0"></i><span data-fl="0"></span></div><div><i data-f="1"></i><span data-fl="1"></span></div><div><i data-f="2"></i><span data-fl="2"></span></div></div>
      <p class="upside"><b>{html.escape(a['upside_label'])}.</b> {rich(a['upside'])}</p>
    </div>
  </div>
</section>

<!-- 09 · TEAM, SAFEGUARDS, NEXT STEP -->
<section class="sec" id="next" aria-labelledby="next-h">
  <div class="wrap">
    {section_head(9, "Team and next step", '<span id="next-h">Two people, <em>accountable to you.</em></span>')}
    <div class="team-faq">
      <div class="team">{team}</div>
      <div class="faq">{faq}</div>
    </div>
    <div class="final" data-reveal>
      <div class="aurora" aria-hidden="true"><i></i><i></i></div>
      <h2>{a['next_title']}</h2>
      <p>{rich(a['next_text'])}</p>
      <a class="btn star" href="{contact}" data-cta="final"><span>Book 20 minutes</span><svg><use href="#i-arrow"/></svg></a>
    </div>
  </div>
</section>
</main>

<footer class="foot"><div class="wrap"><span>Tagthose GTM · Prepared for {html.escape(a['prepared_for'])} · {DATE}</span><span>Private page · not indexed</span></div></footer>
<script src="/assets/offer/offer.js" defer></script>
</body>
</html>
"""


def main():
    for a in ACCOUNTS:
        out = os.path.join(ROOT, a["slug"], "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(a))
        print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
