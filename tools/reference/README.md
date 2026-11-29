# The reference résumé

Word-made PDFs of the current layout, one set: `parvez_ahmed_<version>_<date>.pdf`.
`tools/fitcheck.py` measures against these, and so does anyone asking "does it still
fit on one page?". The build never moves this folder; it only archives `dist/`.

- **Now:** the 2026-11-21 set. They're one page each, made by Word on the laptop from
  `content.js` as of commit `e1aaa01` (unchanged since).
- **Replace it only when a layout changes:** margins, the header, spacing or slots in
  `lib/v1.js`, `v2.js` or `v3.js`. Wording changes don't count. Copy the three new PDFs
  from a laptop build's `dist/`, delete the old set, and recalibrate `fitcheck.py`
  (see `CLAUDE.md` at the repo root).
- **The old reference** (the 2026-08-01 set) is in `dist/archive/`. That layout no
  longer exists.
