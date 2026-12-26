# Account offer pages

One tailored offer page per account, served at `/<slug>/` (e.g. `/creware/`). The library page lists them all. Its address is `LIBRARY_PATH` in `tools/deck.py`; the bare domain shows no names.

## Edit or add a page

1. Edit the copy in `tools/accounts.py` (one dict per account; the rules for the copy are at the top of the file).
2. Run `python3 tools/build.py` to regenerate every `/<slug>/index.html` and the library page.
3. For a new account, also add its headline, colours and results to `LOOK`, and its late messages to `LATE_TOUCHES`, in `tools/deck.py`.

## Where things live

- `tools/accounts.py`: the copy for each account.
- `tools/deck.py`: who the pages are from (`BRAND`), what we deliver, client results, team, and each account's colours.
  Results come from the SparqLabs case study, company and pilot decks. Two clients there are name-withheld: keep them that way.

Offer: the pages lead with the free 14-day pilot. No price and no promised number of leads or meetings.

Design: a dark scrolling site whose layout follows deck.co (huge headline, a working window in a landscape, alternating rows).
Copy, code, illustrations and colours are our own. Flat colour only, no gradients. The landscapes are drawn by `landscape()` in `tools/build.py`.

## Walkthrough video

Each page has a "Watch the walkthrough" slot beside the main button. Add `"video": "<embed URL or .mp4>"` to that account in
`tools/accounts.py` and rebuild. A Loom or YouTube *embed* URL plays in a lightbox. Until a URL is set, the slot shows "Walkthrough video soon".

## Structure

- `assets/offer/` — shared CSS and JS for every page. Plain CSS and JS, no dependencies.
- Old `/research/<slug>/` links redirect to `/<slug>/` (see `vercel.json`).
- `.vercelignore` keeps `tools/` and this file off the live site, because they name every prospect.
