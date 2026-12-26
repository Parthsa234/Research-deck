#!/usr/bin/env python3
"""Build every account offer page and the library page that lists them.

    python3 tools/build.py            # writes /<slug>/index.html for each account

Copy per account: tools/accounts.py. Shared copy, results and colours: tools/deck.py.
Styling: /assets/offer/offer.css. Behaviour: /assets/offer/offer.js.
"""
import html
import json
import math
import os
import re
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accounts import ACCOUNTS  # noqa: E402
from deck import BRAND, CASES, CLIENTS, DELIVERABLES, DISCLAIMER, LATE_TOUCHES, LIBRARY_PATH, LOOK, PILOT_FAQ, QUOTES, TEAM_LEADS, TEAM_REST  # noqa: E402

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
  <symbol id="i-play" viewBox="0 0 16 16"><path d="M5 3v10l8-5z" fill="currentColor"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.6 4.6L19 7.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
</svg>"""


def landscape(look, seed, w=1600, h=900):
    """Flat layered hills with contour lines. No gradients: each hill is one colour, lines are the next one."""
    hills = look["hills"]
    out = [f'<rect width="{w}" height="{h}" fill="{look["sky"]}"/>',
           f'<circle cx="{w * (.24 + .19 * (seed % 4)):.0f}" cy="{h * .24:.0f}" r="{h * .1:.0f}" fill="{look["sun"]}"/>']
    for n, col in enumerate(hills):
        base = h * (.40 + .155 * n)
        amp = h * (.085 - .01 * n)
        f1, f2, ph = 1.1 + .35 * ((seed + n) % 3), 2.3 + .3 * n, seed * 1.7 + n * 2.1

        def y(x, d=0):
            t = x / w * math.pi * 2
            return base + amp * (math.sin(t * f1 * .5 + ph) + .45 * math.sin(t * f2 * .5 + ph * 1.6)) * (1 - d / (h * .9)) + d
        xs = range(-80, w + 81, 40)
        top = " ".join(f"{x},{y(x):.0f}" for x in xs)
        line = hills[n + 1] if n < 3 else hills[2]
        contours = "".join('<polyline points="' + " ".join(f"{x},{y(x, 10 + k * k * 1.9 + k * 9):.0f}" for x in xs) + '"/>' for k in range(9))
        out.append(f'<g data-depth="{n + 1}"><polygon fill="{col}" points="-80,{h + 80} {top} {w + 80},{h + 80}"/>'
                   f'<g fill="none" stroke="{line}" stroke-width="1.5" opacity=".55">{contours}</g></g>')
    return f'<svg class="land" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(out)}</svg>'


def bars(case):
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
    return f'<div class="chart"><p class="chart-t">{esc(case["chart"])}</p><ol class="bars">{"".join(out)}</ol></div>'


# The Tagthose logo, as on the main Tagthose site.
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#c8f53c"/><circle cx="10.5" cy="10.5" r="3.2" fill="#0a0d12"/>'
        '<circle cx="21.5" cy="10.5" r="1.8" fill="#0a0d12"/><path d="M10.5 21.5h5a6 6 0 0 0 6-6v-2.5" stroke="#0a0d12" stroke-width="3" fill="none" stroke-linecap="round"/></svg>'
        '<span>tagthose</span><small>GTM</small>')


def head(title, desc, css_vars, look):
    return f"""<!doctype html>
<html lang="en" style="{css_vars}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#100f0e">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/inter-tight-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-tight-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/offer/offer.css">
<script>document.documentElement.classList.add('js');if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('motion');</script>
</head>"""


def page(a):
    c, slug = a["company"], a["slug"]
    look = LOOK[slug]
    short = c.split()[0]
    reps = a["reps"]
    singular = reps.endswith("team")
    mail = f'mailto:{BRAND["email"]}?subject={quote(f"{short}: 14-day pilot call")}'
    calc = dict(a["calc"], unit=a["unit"], glyph=look["glyph"])
    video = a.get("video", "")
    css_vars = ";".join(f"--{k}:{look[k]}" for k in ("accent", "on", "hi"))
    check = '<svg class="ck" aria-hidden="true"><use href="#i-check"/></svg>'
    book = f'<a class="btn" href="{mail}">Book your pilot call</a>'

    # hero window: the ten-day sequence
    late, m = LATE_TOUCHES[slug], a["messages"]
    touches = [(1, "Email", m[0]), (2, "LinkedIn", m[1]), (4, "Email", m[2]),
               (7, "Email", ("", "Same thread", m[2][2], late[0], "Something useful, with an easy way to say no.")),
               (10, "LinkedIn", ("", m[1][1], None, late[1], "The last touch. After this we leave them alone."))]
    days, panes = [], []
    for i, (d, ch, (_, to, subj, body, note)) in enumerate(touches):
        on = i == 0
        days.append(f'<button type="button" role="tab" id="t{i}" aria-controls="p{i}" aria-selected="{str(on).lower()}"{"" if on else " tabindex=-1"}><b>Day {d}</b><span>{ch}</span></button>')
        subj_row = f"<div><dt>Subject</dt><dd>{rich(subj)}</dd></div>" if subj else ""
        panes.append(f'<div class="msg" role="tabpanel" id="p{i}" aria-labelledby="t{i}"{"" if on else " hidden"}><dl><div><dt>To</dt><dd>{rich(to)}</dd></div>{subj_row}</dl>'
                     f'<div class="body">{rich(body)}</div><p class="note">{rich(note)}</p></div>')
    log = [(0, "Signal found", a["feed"][0][0]), (0, "Contact verified", a["feed"][0][1]), (0, "Copy approved by you", "Before anything is sent"), (0, "Email sent", "Day 1"),
           (1, "LinkedIn note sent", "Day 2"), (2, "Follow-up sent", "Day 4"), (3, "Follow-up sent", "Day 7"), (4, "Last note sent", "Day 10")]
    logs = "".join(f'<li data-at="{at}"{"" if at == 0 else " class=wait"}>{check}<span><b>{esc(t)}</b><small>{esc(x)}</small></span></li>' for at, t, x in log)

    # feature rows: what changes, each with a small working window
    feed = "".join(f'<li>{check}<span><b>{esc(t)}</b><small>{esc(w)}</small></span><em>{esc(st)}</em></li>' for t, w, st in a["feed"][:4])
    who = "a founder" if slug == "vcp" else "a buyer"
    reply = "".join(f"<li>{check}<span><b>{t}</b><small>{x}</small></span></li>" for t, x in [
        ("Reply arrives", f"From {who}, by email or LinkedIn"), ("Read and sorted", "By an AI agent, within minutes"),
        ("Questions answered", "By a person on our team"), ("Call booked", f"With {reps}")])
    card = "".join(f"<div><dt>{esc(k)}</dt><dd>{rich(v)}</dd></div>" for k, v in a["card"])
    wins = [f'<div class="win w-feed"><header><b>This week’s signals</b><small>Sample</small></header><ul>{feed}</ul></div>',
            f'<div class="win w-reply"><header><b>When someone replies</b></header><ul>{reply}</ul></div>',
            f'<div class="win w-card"><header><b>What {esc(reps)} {"receives" if singular else "receive"}</b><small>Sample</small></header><dl>{card}</dl></div>']
    rows = "".join(f'<article class="row"><div class="row-t"><h2>{rich(t)}</h2><p class="was">{rich(p)}</p><p>{rich(f)}</p></div>'
                   f'<div class="row-m">{landscape(look, i + 1, 900, 900)}{wins[i]}</div></article>' for i, (t, p, f) in enumerate(a["solutions"]))

    # what we run
    build = []
    for i, (t, out, inc, tools, steps) in enumerate(DELIVERABLES):
        here = [a["flow"][s][1] + "." for s in steps] or [rich(a.get("anon", f"The name {c} never appears in a message, and neither do your product names or your clients."))]
        sel = "true" if i == 0 else "false"
        build.append(f'<div class="d-item"><button type="button" class="d-tab" aria-expanded="{sel}" aria-controls="d{i}">{esc(t)}</button>'
                     f'<div class="d-panel{" on" if i == 0 else ""}" id="d{i}"><h3>{esc(out)}</h3><ul>{"".join(f"<li>{check}<span>{esc(x)}</span></li>" for x in inc)}</ul>'
                     f'<dl><div><dt>For {esc(short)}</dt><dd>{" ".join(here)}</dd></div><div><dt>Run on</dt><dd>{esc(tools)}</dd></div></dl></div></div>')

    # 90 days
    plan, lane = [], 0
    for l, s, e, kind, n in a["timeline"]:
        label, txt = l, n + "."
        if kind == "live":
            _, _, label, who_, why = a["plays"][lane]
            lane += 1
            txt = f"{who_} {why}"
        plan.append(f'<li class="{kind}"><div class="g-l"><b>{rich(label)}</b><p>{rich(txt)}</p></div><div class="g-t"><i style="--s:{s};--e:{e}"><span>{"Free" if kind == "setup" else f"Weeks {s} to {e}"}</span></i></div></li>')
    weeks = "".join(f"<span>{w}</span>" for w in range(1, 13))

    # results
    cs = []
    for i, (key, why) in enumerate(look["cases"]):
        k = CASES[key]
        facts = f'<ul class="facts">{"".join(f"<li><b>{v}</b> {esc(t)}</li>" for v, t in k["facts"])}</ul>' if k["facts"] and (i == 0 or not k["rows"]) else ""
        cs.append(f'<article class="case c{i}"><p class="c-big"><b>{k["big"]}</b>{esc(k["big_label"])}</p><h3>{esc(k["client"])}</h3><p class="c-sec">{esc(k["sector"])}</p>'
                  f'<p class="c-why">{esc(why)}</p>{bars(k)}{facts}</article>')
    q, by = QUOTES[look["quote"]]

    # return
    def slider(label, key, lo, hi, step, val, note=""):
        n = f"<small>{esc(note)}</small>" if note else ""
        return f'<label><span>{esc(label)}</span><output data-o="{key}"></output><input type="range" min="{lo}" max="{hi}" step="{step}" value="{val}" data-k="{key}">{n}</label>'
    if calc["mode"] == "vc":
        sl = (slider("Founder introductions", "sqls", 10, 40, 1, calc["sqls"]) + slider("Founders who take the meeting", "show", 40, 100, 5, calc["show"])
              + slider("Your entry stake", "stake", 10, 80, 5, calc["stake"]))
        legend = '<li class="k0">Introduced</li><li class="k1">Met</li>'
        m_title, m_sub = "What the introductions could look like", "An example, not a promise. Move the sliders to your own deal pace."
    else:
        sl = (slider(f'{a["unit"]} in a quarter', "sqls", 10, 80, 1, calc["sqls"]) + slider("Show rate", "show", 40, 100, 5, calc["show"])
              + slider("Close rate on held meetings", "close", 5, 40, 1, calc["close"])
              + slider(calc["value_label"], "value", 5000, 100000, 1000, calc["value"], calc["value_note"])
              + (slider("Years a client stays", "years", 1, 8, 1, calc["years"]) if calc.get("years") else ""))
        legend = '<li class="k0">Delivered</li><li class="k1">Meeting held</li><li class="k2">New client</li>'
        m_title, m_sub = "What the calls could be worth", "An example quarter, not a promise. Move the sliders to your own numbers."

    # team
    resp = {"nishkarsh": ["Owns the engagement and your weekly review", "Your contact from the first call"], "dai": a["team"]["D"], "mubarak": a["team"]["M"]}
    leads = "".join(f'<li><img src="/assets/offer/img/team-{k}.jpg" alt="" width="72" height="72" loading="lazy"><b>{esc(n)}</b><span>{esc(r)}</span><p>{esc(". ".join(resp[k]))}.</p></li>' for k, n, r in TEAM_LEADS)
    rest = "".join(f'<li><img src="/assets/offer/img/team-{k}.jpg" alt="{esc(n)}" title="{esc(n)}" width="40" height="40" loading="lazy"></li>' for k, n in TEAM_REST)
    faq = "".join(f"<details><summary>{esc(qq)}</summary><p>{rich(ans)}</p></details>" for qq, ans in PILOT_FAQ + a["faq"])
    names = "".join(f"<li>{esc(n)}</li>" for n in CLIENTS)
    vid = (f'<button type="button" class="btn alt vid" data-video="{esc(video)}"><svg aria-hidden="true"><use href="#i-play"/></svg>Watch the walkthrough</button>' if video
           else '<span class="btn alt vid off"><svg aria-hidden="true"><use href="#i-play"/></svg>Walkthrough video soon</span>')

    return head(f"{plain(a['title'])} | {BRAND['name']} for {plain(c)}", plain(a["sub"]), css_vars, look) + f"""
<body class="t-{slug}">
{ICONS}
<a class="skip" href="#offer">Skip to the offer</a>
<header class="nav"><div class="wrap">
  <a class="logo" href="#top" aria-label="{BRAND['name']}">{LOGO}</a>
  <nav aria-label="Sections"><a href="#offer">The offer</a><a href="#changes">What changes</a><a href="#run">What we run</a><a href="#plan">The pilot</a><a href="#results">Results</a><a href="#return">Return</a></nav>
  {book}
</div></header>

<main>
<section class="hero" id="top">
  <div class="wrap">
    <h1>{look['hero']}</h1>
    <div class="hero-row"><p><b>Free for 14 days, with no retainer.</b> {rich(a['sub'])}</p><div class="acts">{book}{vid}</div></div>
  </div>
  <div class="stage">{landscape(look, 0)}
    <div class="wrap"><div class="con">
      <aside><span class="con-h">Outreach for {esc(c)}</span><div role="tablist" aria-label="Ten-day outreach" aria-orientation="vertical">{''.join(days)}</div><small>Sample messages. You approve every word.</small></aside>
      <div class="con-m">{''.join(panes)}</div>
      <div class="con-l"><span class="con-h">Activity</span><ol>{logs}</ol></div>
    </div></div>
  </div>
  <div class="wrap clients"><p>Teams we’ve run outbound for</p><div class="mq"><ul>{names}</ul><ul aria-hidden="true">{names}</ul></div></div>
</section>

<section class="sec offer" id="offer"><div class="wrap">
  <div class="sh"><h2>Your first 14 days are free</h2><button type="button" class="lnk" data-print>Save as PDF</button></div>
  <div class="offer-g">
    <div><h3>We do all of this</h3><ul class="cl">{"".join(f"<li>{check}<span>{rich(x)}</span></li>" for x in a['checklist_do'])}</ul></div>
    <div><h3>You send us nothing</h3><ul class="no">{lis(a['checklist_never'])}</ul><h3>You do three things</h3><ol class="as">{lis(a['only_ask'])}</ol></div>
  </div>
  <dl class="terms"><div><dd>14 days free</dd><dt>No retainer during the pilot</dt></div><div><dd>You decide after</dd><dt>Having seen every conversation</dt></div><div><dd>Price set with you</dd><dt>On the call, for your market and deal size</dt></div><div><dd>No tools</dd><dt>for you to buy or manage</dt></div></dl>
  <p class="fine">The pilot is for teams we’re a good fit for, with someone ready to take the calls. We don’t promise a number of {'introductions' if slug == 'vcp' else 'meetings'}. You judge us on what lands.</p>
</div></section>

<section class="sec rows" id="changes" aria-label="What changes"><div class="wrap">{rows}</div></section>

<section class="sec" id="run"><div class="wrap">
  <div class="sh"><h2>One team runs the whole engine</h2></div>
  <div class="d-list">{''.join(build)}</div>
</div></section>

<section class="sec" id="plan"><div class="wrap">
  <div class="sh"><h2>Two weeks free. Continue only if it works</h2><p>Weeks 3 to 12 show how we’d grow it if you carry on.</p></div>
  <div class="gantt"><div class="g-h"><span>Week</span><div>{weeks}</div></div><ol>{''.join(plan)}</ol></div>
  <p class="fine"><b>Where:</b> {esc(', '.join(a['markets']))}. <b>Who:</b> {rich(a['buyers'])}</p>
</div></section>

<section class="sec" id="results"><div class="wrap">
  <div class="sh"><h2>{look['proof_title'].rstrip('.')}</h2></div>
  <div class="cases">{''.join(cs)}</div>
  <p class="fine">{DISCLAIMER}</p>
</div></section>

<section class="sec" id="return" data-calc='{esc(json.dumps(calc), quote=True)}'><div class="wrap">
  <div class="sh"><h2>{esc(m_title)}</h2><p>{m_sub}</p></div>
  <div class="ret-g"><div class="sliders">{sl}</div>
    <div><div class="units" data-units aria-hidden="true"></div><ul class="legend">{legend}</ul><p class="sum" data-sum aria-live="polite"></p></div></div>
  <p class="fine"><b>{esc(a['upside_label'])}.</b> {rich(a['upside'])}</p>
</div></section>

<section class="sec" id="team"><div class="wrap">
  <div class="sh"><h2>The people doing the work</h2><div class="rest"><ul>{rest}</ul><p>And eight more. Certified on Clay, Instantly and Salesforce CPQ.</p></div></div>
  <ul class="leads">{leads}</ul>
  <div class="q-g"><blockquote><p>“{esc(q)}”</p><cite>{esc(by)}</cite></blockquote><div class="faq">{faq}</div></div>
</div></section>

<section class="end" id="next"><canvas class="dots" aria-hidden="true"></canvas><div class="wrap">
  <h2>{a['next_title'].rstrip('.')}</h2><p>{rich(a['next_text'])}</p>
  <div class="acts">{book}<a class="btn alt" href="tel:{BRAND['phone'].replace(' ', '')}">{BRAND['phone']}</a></div>
</div></section>
</main>

<footer class="foot"><div class="wrap">
  <p class="for" style="--n:{max(len(short), 5)}" aria-hidden="true">{esc(short)}</p>
  <div><span>Prepared by {BRAND['name']} for {esc(a['prepared_for'])}</span><span><a href="mailto:{BRAND['email']}">{BRAND['email']}</a> <a href="https://{BRAND['site']}">{BRAND['site']}</a></span></div>
</div></footer>
<script src="/assets/offer/offer.js" defer></script>
</body>
</html>
"""


def hub():
    items = "".join(
        f'<li><a href="/{a["slug"]}/"><span class="h-m">{landscape(LOOK[a["slug"]], 0, 900, 560)}</span><span class="h-t"><b>{esc(a["company"])}</b><span>{esc(LOOK[a["slug"]]["hero"])}</span>'
        f'<small>For {esc(a["prepared_for"])}. Free 14-day pilot.</small></span></a></li>' for a in ACCOUNTS)
    look = LOOK["vcp"]
    return head("Offer library | Tagthose GTM", "One tailored offer page per account.", f"--accent:{look['accent']};--on:{look['on']};--hi:{look['hi']}", look) + f"""
<body class="hub">
<header class="nav"><div class="wrap"><span class="logo">{LOGO}</span><span>Private, not indexed</span></div></header>
<main class="wrap"><h1>Offer library</h1><p class="hub-p">One page per account. Open any of them to see what the client sees.</p><ul class="h-l">{items}</ul></main>
</body>
</html>
"""


def front():
    """The bare domain. Says nothing about who the pages are for."""
    look = LOOK["vcp"]
    return head("Tagthose GTM", "Private page.", f"--accent:{look['accent']};--on:{look['on']};--hi:{look['hi']}", look) + """
<body class="hub">
<header class="nav"><div class="wrap"><span class="logo">""" + LOGO + """</span></div></header>
<main class="wrap"><h1>This page is private</h1><p class="hub-p">Please use the full link you were sent.</p></main>
</body>
</html>
"""


def main():
    for path, text in [(os.path.join(a["slug"], "index.html"), page(a)) for a in ACCOUNTS] + [(os.path.join(LIBRARY_PATH, "index.html"), hub()), ("index.html", front())]:
        out = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", path)


if __name__ == "__main__":
    main()
