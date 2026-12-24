# Account offer pages

One tailored offer page per account, served at `/<slug>/` (e.g. `/creware/`). The hub at `/` lists them all.

## Edit or add a page

1. Edit the copy in `tools/accounts.py` (one dict per account; the rules for the copy are at the top of the file).
2. Run `python3 tools/build.py` to regenerate every `/<slug>/index.html`.
3. For a new account, also add an entry to `library.js` and a 1200×750 screenshot at `assets/thumbs/<slug>.jpg`.

## Walkthrough video

Each page has a "Watch the walkthrough" slot in the hero. Add `"video": "<embed URL or .mp4>"` to that account in
`tools/accounts.py` and rebuild. A Loom or YouTube *embed* URL plays in a lightbox. Until a URL is set, the slot shows "Coming soon".

## Structure

- `assets/offer/` — shared CSS and JS for the offer pages. The motion effects are adapted from
  [React Bits](https://github.com/DavidHDev/react-bits) (MIT + Commons Clause, © David Haz) and ported to plain JS.
- `assets/hub/` — styles and script for the hub page.
- Old `/research/<slug>/` links redirect to `/<slug>/` (see `vercel.json`).
