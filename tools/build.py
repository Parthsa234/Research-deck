#!/usr/bin/env python3
"""Build every account offer page as a nine-slide web deck.

    python3 tools/build.py            # writes /<slug>/index.html for each account

Copy per account: tools/accounts.py. Shared slides, results and colours: tools/deck.py.
Styling: /assets/offer/offer.css. Behaviour: /assets/offer/offer.js.
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accounts import ACCOUNTS  # noqa: E402
from deck import BRAND, CASES, DELIVERABLES, DISCLAIMER, LATE_TOUCHES, LOOK, QUOTES, TEAM_LEADS, TEAM_REST  # noqa: E402

FEE_MONTH = 20000
MONTHS = 3
esc = html.escape


def rich(s):
    """Allow the small markup set the copy uses; <v>x</v> becomes a placeholder."""
    return re.sub(r"<v>(.*?)</v>", r'<span class="v">\1</span>', s or "")


def plain(s):
    return html.escape(re.sub(r"<[^>]+>", "", s or ""), quote=True)


def cap(s):
    return s[0].upper() + s[1:]


def lis(items):
    return "".join(f"<li>{rich(x)}</li>" for x in items)


ICONS = """
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="i-prev" viewBox="0 0 16 16"><path d="M10 3L5 8l5 5" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
  <symbol id="i-next" viewBox="0 0 16 16"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
  <symbol id="i-play" viewBox="0 0 16 16"><path d="M4 2.5v11L13.5 8z" fill="currentColor"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path pathLength="1" d="M4 12.5l5.2 5.2L20 6.5" fill="none" stroke="currentColor" stroke-width="3"/></symbol>
</svg>"""


def bars(case, size="sm"):
    if not case["rows"]:
        return ""
    top = max(r[2] for r in case["rows"])
    out = []
    for r in case["rows"]:
        name, detail, val, hot = r[:4]
        num = r[4] if len(r) > 4 else f"{val:g}{case['unit']}"
        if case["unit"] == "%" and len(r) < 5 and case["client"] in ("MZ Media", "Sufix Tech"):
            num = f"{val:.2f}%"
        out.append(f'<li class="{"hot" if hot else ""}"><span class="b-name">{esc(name)}<small>{esc(detail)}</small></span>'
                   f'<span class="b-track"><i style="--w:{val / top * 100:.1f}%"></i><b>{num}</b></span></li>')
    return f'<div class="chart {size}"><p class="chart-t">{esc(case["chart"])}</p><ol class="bars">{"".join(out)}</ol></div>'


def page(a):
    c, slug = a["company"], a["slug"]
    look = LOOK[slug]
    short = c.split()[0]
    mail = f'mailto:{BRAND["email"]}?subject={quote(f"{short}: 20 minutes on the 90-day offer")}'
    fee_total = FEE_MONTH * MONTHS
    calc = dict(a["calc"], fee=fee_total, unit=a["unit"], glyph=look["glyph"])
    video = a.get("video", "")
    css_vars = ";".join(f"--{k}:{look[k]}" for k in ("main", "on", "ink", "tint", "hi", "deep"))

    # 1 cover: data for the field animation
    field = json.dumps({"glyph": look["glyph"], "n": int(a["commit"]), "signals": [f[0] for f in a["feed"]],
                        "steps": [f"{cap(look['world'])} in your market", "Something just changed at these",
                                  "These fit what you sell" if slug != "vcp" else "These fit your thesis",
                                  f"{a['commit']} {a['unit']} with {a['reps']}"]})

    # 2 checklist
    tick = '<svg class="tick" aria-hidden="true"><use href="#i-check"/></svg>'
    do = "".join(f'<li style="--i:{i}">{tick}<span>{rich(x)}</span></li>' for i, x in enumerate(a["checklist_do"]))

    # 3 what changes
    change = "".join(f'<li><p class="was">{rich(p)}</p><div class="now"><h3>{rich(t)}</h3><p>{rich(f)}</p></div></li>'
                     for t, p, f in a["solutions"])

    # 4 deliverables
    build = []
    for i, (t, out, inc, tools, steps) in enumerate(DELIVERABLES):
        here = [a["flow"][s][1] for s in steps]
        if i == 0:
            here = [a["flow"][0][1] + ".", a["flow"][1][1] + "."]
        elif i == 1:
            here = [rich(a.get("anon", f"The name {c} never appears in a message, and neither do your product names or your clients."))]
        else:
            here = [h + "." for h in here]
        sel = "true" if i == 0 else "false"
        build.append(
            f'<div class="d-item"><button type="button" class="d-tab" aria-expanded="{sel}" aria-controls="d{i}">{esc(t)}</button>'
            f'<div class="d-panel{" on" if i == 0 else ""}" id="d{i}"><p class="d-out">{esc(out)}</p><ul>{lis(inc)}</ul>'
            f'<dl><div><dt>For {esc(short)}</dt><dd>{" ".join(here)}</dd></div><div><dt>Run on</dt><dd>{esc(tools)}</dd></div></dl></div></div>')

    # 5 sequence
    late = LATE_TOUCHES[slug]
    m = a["messages"]
    touches = [(1, "Email", m[0]), (2, "LinkedIn", m[1]), (4, "Email", m[2]),
               (7, "Email", ("", "Same thread", m[2][2], late[0], "Something useful, with an easy way to say no.")),
               (10, "LinkedIn", ("", m[1][1], None, late[1], "The last touch. After this we leave them alone."))]
    days, panes = [], []
    for i, (d, ch, (_, to, subj, body, note)) in enumerate(touches):
        on = i == 0
        days.append(f'<button type="button" role="tab" id="t{i}" aria-controls="p{i}" aria-selected="{str(on).lower()}" {"" if on else "tabindex=-1"} style="--d:{d}"><b>Day {d}</b><span>{ch}</span></button>')
        subj_row = f"<div><dt>Subject</dt><dd>{rich(subj)}</dd></div>" if subj else ""
        panes.append(f'<div class="msg" role="tabpanel" id="p{i}" aria-labelledby="t{i}"{"" if on else " hidden"}>'
                     f'<dl><div><dt>To</dt><dd>{rich(to)}</dd></div>{subj_row}</dl><div class="body">{rich(body)}</div><p class="note">{rich(note)}</p></div>')
    card = "".join(f"<div><dt>{esc(k)}</dt><dd>{rich(v)}</dd></div>" for k, v in a["card"])

    # 6 plan
    rows, lane = [], 0
    for l, s, e, kind, n in a["timeline"]:
        if kind == "live":
            _, _, t, who, why = a["plays"][lane]
            lane += 1
            if slug == "lucidya" and lane == 3:
                l = "Tier 3: semi-government"
            label, txt = t, f"{who} {why}"
        else:
            label, txt = l, n + "."
        rows.append(f'<li class="{kind}"><div class="g-l"><b>{rich(label)}</b><p>{rich(txt)}</p></div>'
                    f'<div class="g-t"><i style="--s:{s};--e:{e}"><span>{"Week" if s == e else "Weeks"} {s} to {e}</span></i></div></li>')
    weeks = "".join(f"<span>{w}</span>" for w in range(1, 13))

    # 7 proof
    def fact_list(k):
        return f'<ul class="facts">{"".join(f"<li><b>{v}</b> {esc(t)}</li>" for v, t in k["facts"])}</ul>' if k["facts"] else ""
    cs = []
    for i, (key, why) in enumerate(look["cases"]):
        k = CASES[key]
        cs.append(f'<article class="case c{i}"><header><p class="c-big"><b>{k["big"]}</b> {esc(k["big_label"])}</p>'
                  f'<h3>{esc(k["client"])}<small>{esc(k["sector"])}</small></h3><p class="c-why">{esc(why)}</p></header>{bars(k, "lg" if i == 0 else "sm")}{fact_list(k) if i == 0 or not k["rows"] else ""}</article>')
    q, by = QUOTES[look["quote"]]

    # 8 maths
    def slider(label, key, lo, hi, step, val, note=""):
        n = f"<small>{esc(note)}</small>" if note else ""
        return f'<label><span>{esc(label)}</span><output data-o="{key}"></output><input type="range" min="{lo}" max="{hi}" step="{step}" value="{val}" data-k="{key}">{n}</label>'
    if calc["mode"] == "vc":
        sl = (slider("Founder introductions", "sqls", 10, 40, 1, calc["sqls"]) + slider("Founders who take the meeting", "show", 40, 100, 5, calc["show"])
              + slider("Your entry stake", "stake", 10, 80, 5, calc["stake"]))
        legend = '<li class="k0">Introduced</li><li class="k1">Met</li>'
        m_title = "What 20 introductions look like."
    else:
        sl = (slider(f'{a["unit"]} delivered', "sqls", 10, 80, 1, calc["sqls"]) + slider("Show rate", "show", 40, 100, 5, calc["show"])
              + slider("Close rate on held meetings", "close", 5, 40, 1, calc["close"])
              + slider(calc["value_label"], "value", 5000, 100000, 1000, calc["value"], calc["value_note"])
              + (slider("Years a client stays", "years", 1, 8, 1, calc["years"]) if calc.get("years") else ""))
        legend = '<li class="k0">Delivered</li><li class="k1">Meeting held</li><li class="k2">New client</li>'
        m_title = f"What {a['commit']} SQLs could be worth. Put in your own numbers."

    # 9 team and close
    resp = {"nishkarsh": ["Owns the engagement and your weekly review", "Your contact from the first call"], "dai": a["team"]["D"], "mubarak": a["team"]["M"]}
    leads = "".join(f'<li><img src="/assets/offer/img/team-{k}.jpg" alt="" width="88" height="88" loading="lazy"><div><b>{esc(n)}</b><span>{esc(r)}</span><p>{esc(". ".join(resp[k]))}.</p></div></li>'
                    for k, n, r in TEAM_LEADS)
    rest = "".join(f'<li><img src="/assets/offer/img/team-{k}.jpg" alt="{esc(n)}" title="{esc(n)}" width="44" height="44" loading="lazy"></li>' for k, n in TEAM_REST)
    faq = "".join(f"<details><summary>{esc(qq)}</summary><p>{rich(ans)}</p></details>" for qq, ans in a["faq"])

    names = ["Cover", "The offer", "What changes", "What we run", "The outreach", "The 90 days", "Results", "The return", "Next step"]
    ids = ["cover", "offer", "change", "run", "outreach", "plan", "results", "return", "next"]
    ticks = "".join(f'<a href="#{i}" title="{n}" aria-label="Slide {k + 1}: {n}"></a>' for k, (i, n) in enumerate(zip(ids, names)))
    vid_note = "3 minutes" if video else "Recording soon"

    return f"""<!doctype html>
<html lang="en" style="{css_vars}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{plain(a['title'])} | {BRAND['name']} for {plain(c)}</title>
<meta name="description" content="{plain(a['sub'])}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="{look['main']}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/space-grotesk-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/poppins-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/offer/offer.css">
<script>document.documentElement.classList.add('js');if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('motion');</script>
</head>
<body class="t-{slug}">
{ICONS}
<a class="skip" href="#offer">Skip to the offer</a>
<main id="deck">

<section class="slide cover" id="cover" data-name="{names[0]}">
  <div class="cover-l">
    <p class="from"><span class="logo" role="img" aria-label="{BRAND['name']}"></span><span>for {esc(c)}</span></p>
    <h1>{a['headline']}</h1>
    <p class="lead">{rich(a['sub'])}</p>
    <div class="cta">
      <a class="btn" href="{mail}">Book 20 minutes</a>
      <button type="button" class="vid" data-video="{esc(video)}"{"" if video else " disabled"}><span class="vid-i"><svg aria-hidden="true"><use href="#i-play"/></svg></span><span><b>Watch the walkthrough</b><small>{vid_note}</small></span></button>
    </div>
  </div>
  <figure class="field" data-field='{esc(field, quote=True)}'>
    <canvas role="img" aria-label="Illustration: out of a whole market, the companies where something just changed are picked out, filtered, and {a['commit']} of them reach {esc(a['reps'])}"></canvas>
    <figcaption><b aria-live="off"></b><span>One mark is one {look['mark']}. Illustration.</span></figcaption>
  </figure>
</section>

<section class="slide offer" id="offer" data-name="{names[1]}">
  <h2>The whole offer, on one page.</h2>
  <div class="offer-g">
    <div class="we"><h3>We do all of this</h3><ul class="checks">{do}</ul></div>
    <div class="you">
      <h3>You send us nothing</h3><ul class="nots">{lis(a['checklist_never'])}</ul>
      <h3>You do three things</h3><ol class="asks">{lis(a['only_ask'])}</ol>
      <button type="button" class="link" data-print>Save this page as a PDF</button>
    </div>
  </div>
  <dl class="terms">
    <div><dt>Committed minimum</dt><dd>{a['commit']} {esc(a['unit'])}</dd></div>
    <div><dt>Term</dt><dd>90 days</dd></div>
    <div><dt>Fee</dt><dd>$20K a month</dd></div>
    <div><dt>Tools for you to buy</dt><dd>None</dd></div>
  </dl>
</section>

<section class="slide change" id="change" data-name="{names[2]}">
  <header><p>Today</p><h2>With us</h2></header>
  <ol>{change}</ol>
</section>

<section class="slide run dark" id="run" data-name="{names[3]}">
  <h2>What we build and run for you.</h2>
  <div class="d-list">{''.join(build)}</div>
</section>

<section class="slide outreach" id="outreach" data-name="{names[4]}">
  <h2>Five touches in ten days. You approve the words first.</h2>
  <div class="days" role="tablist" aria-label="Outreach sequence"><span class="rail" aria-hidden="true"><i></i></span>{''.join(days)}</div>
  <div class="desk">
    <div class="sheet">{''.join(panes)}</div>
    <aside class="hand"><h3>They say yes. {cap(a['reps'])} {'gets' if a['reps'].endswith('team') else 'get'} this.</h3><dl>{card}</dl><p>{"Within one business day" if slug == "vcp" else "The same business day"}, by email or Slack.</p></aside>
  </div>
</section>

<section class="slide plan" id="plan" data-name="{names[5]}">
  <h2>Live in week 3, then a new lane every few weeks.</h2>
  <div class="gantt">
    <div class="g-h"><span>Week</span><div>{weeks}</div></div>
    <ol>{''.join(rows)}</ol>
  </div>
  <p class="where"><b>Where:</b> {esc(', '.join(a['markets']))}. <b>Who:</b> {rich(a['buyers'])}</p>
</section>

<section class="slide results dark" id="results" data-name="{names[6]}">
  <h2>{look['proof_title']}</h2>
  <div class="cases">{''.join(cs)}</div>
  <p class="src">{DISCLAIMER}</p>
</section>

<section class="slide return" id="return" data-name="{names[7]}" data-calc='{esc(json.dumps(calc), quote=True)}'>
  <h2>{esc(m_title)}</h2>
  <div class="ret-g">
    <div class="sliders">{sl}</div>
    <div class="ret-out">
      <div class="units" data-units aria-hidden="true"></div>
      <ul class="legend">{legend}</ul>
      <p class="sum" data-sum aria-live="polite"></p>
    </div>
  </div>
  <p class="caveat"><b>{esc(a['upside_label'])}.</b> {rich(a['upside'])}{"" if calc["mode"] == "vc" else " Show and close rates are planning assumptions, not promises."}</p>
</section>

<section class="slide next" id="next" data-name="{names[8]}">
  <div class="next-l">
    <h2>The people doing the work.</h2>
    <ul class="leads">{leads}</ul>
    <div class="rest"><ul>{rest}</ul><p>And eight more across outbound, automation, RevOps and design. Certified on Clay, Instantly and Salesforce CPQ.</p></div>
    <div class="faq">{faq}</div>
  </div>
  <div class="next-r">
    <h2>{a['next_title']}</h2>
    <p>{rich(a['next_text'])}</p>
    <a class="btn" href="{mail}">Book 20 minutes</a>
    <blockquote><p>“{esc(q)}”</p><cite>{esc(by)}</cite></blockquote>
    <p class="contact"><a href="mailto:{BRAND['email']}">{BRAND['email']}</a><a href="tel:{BRAND['phone'].replace(' ', '')}">{BRAND['phone']}</a><a href="https://{BRAND['site']}">{BRAND['site']}</a></p>
  </div>
</section>
</main>

<nav class="bar" aria-label="Slides">
  <a class="logo" href="#cover" aria-label="{BRAND['name']}, back to the cover"></a>
  <p class="where-am"><b data-now>1</b> / 9 <span data-title>{names[0]}</span></p>
  <div class="ticks">{ticks}</div>
  <button type="button" class="present" data-present>Present</button>
  <button type="button" class="step" data-go="-1" aria-label="Previous slide"><svg><use href="#i-prev"/></svg></button>
  <button type="button" class="step" data-go="1" aria-label="Next slide"><svg><use href="#i-next"/></svg></button>
</nav>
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
