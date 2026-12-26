# Account offer pages

One tailored nine-slide web deck per account, served at `/<slug>/` (e.g. `/creware/`). The hub at `/` lists them all.

## Edit or add a page

1. Edit the copy in `tools/accounts.py` (one dict per account; the rules for the copy are at the top of the file).
2. Run `python3 tools/build.py` to regenerate every `/<slug>/index.html`.
3. For a new account, also add an entry to `library.js` and a 1200×750 screenshot at `assets/thumbs/<slug>.jpg`.

## Where things live

- `tools/accounts.py`: the copy for each account.
- `tools/deck.py`: who the pages are from (`BRAND`), what we deliver, client results, team, and each account's colours.
  Results come from the SparqLabs case study, company and pilot decks. Two clients there are name-withheld: keep them that way.

Design rules: flat colour, no gradients, no floating cards. Each slide has one idea and one motion.
Arrow keys move between slides; F or "Present" goes full screen.

## Walkthrough video

Each page has a "Watch the walkthrough" slot on the cover. Add `"video": "<embed URL or .mp4>"` to that account in
`tools/accounts.py` and rebuild. A Loom or YouTube *embed* URL plays in a lightbox. Until a URL is set, the slot shows "Coming soon".

## Structure

- `assets/offer/` — shared CSS and JS for the offer pages. Plain CSS and JS, no dependencies.
- `assets/hub/` — styles and script for the hub page.
- Old `/research/<slug>/` links redirect to `/<slug>/` (see `vercel.json`).
