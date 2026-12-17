# Notes for Claude

Parvez's résumé: one `content.js`, three layouts (v1, v2, v3), built to DOCX and PDF.
`README.md` has the details. **If your memory disagrees with this file or the README,
the repo is right: update your memory.** Last updated 2026-11-30.

## Which résumé is the reference

The layout changed on 2026-11-21. The reference for "does it still fit on one page" is
now **the 2026-11-21 Word-made PDFs in `tools/reference/`**. That folder holds exactly
one set, and the build never moves it. They're one page each and match the current
`content.js`, which hasn't changed since commit `e1aaa01`.

- **Not `dist/*_2026-08-01.pdf`.** That was the old reference, for a layout that no
  longer exists. Since 2026-11-21 every build moves older sets from `dist/` to
  `dist/archive/`, which is why those files "moved". Treat them as history.
- **Not "whatever is newest in `dist/`".** `dist/` changes with every build. A
  `--no-pdf` build on the office desktop leaves a DOCX-only set there and moves the
  last PDFs to `dist/archive/`.

## Two machines

|                | Laptop                                   | Office desktop                          |
| -------------- | ---------------------------------------- | --------------------------------------- |
| Word           | yes                                      | no                                      |
| Build          | `npm run build` (DOCX + PDF)             | `node build.js --no-pdf` (DOCX only)    |
| One-page check | the build warns if a PDF runs over a page | `python tools/fitcheck.py` (below) |

Both push to the same GitHub repo. Commit or stash local work, then `git pull`, before
starting. If `tools/fitcheck.py` conflicts, take the pulled version and redo your
change on top. PDFs for recruiters, and any new reference set, come from the laptop.

## What changed on 2026-11-21

Commits `e1aaa01`, `ce193f3` and `d9e8bbb`.

1. **A website line in all three headers:** `contact.website` in `content.js`
   (`parvez-ahmed-nud.pages.dev`), with its URL in `links`. Since 2026-12-18 the line
   reads "Notebook" (what the site calls itself), linked to that URL, not the bare domain. To make room:
   - **v1:** a website box under the GitHub one (no icon), and the SKILLS sidebar moved
     down one row.
   - **v2:** margins 0.3in all round (were 680 twips at the sides, 560 at top and
     bottom), so the text is 24.8pt wider. The contact details are on two lines.
   - **v3:** the website line sits under GitHub. The contact lines lost their 3pt gaps,
     so the block is the same height, and the spacing was retuned (`SPACE` in
     `lib/v3.js`).

   Keep the website line. If something has to give, shorten text.
2. **Wording:** a shorter TradeSchool bullet, and "Tezpur University, Assam".
3. **`dist/` keeps only the latest set.** Older sets move to `dist/archive/` once a new
   build passes the parity check.
4. **The laptop's full build copies the PDFs into the personal site**
   (`personal-site/public/resume/`). It's skipped with `--no-pdf`, with `--job`, or
   when `personal-site/` isn't there, so the office desktop doesn't need that repo.
5. **One-off résumés go in `jobs/<company>-<role>/` and are deleted after applying**
   (see `jobs/README.md`). The Apple one is gone; it's in git history.

**Room left on the page (reference set):**
- v2: about 35pt, two or three lines.
- v3: about 45pt in the left column (fitcheck's "v3 sidebar", the skills) and about
  20pt in the right (its "v3 main").
- v1: not measured. Its sidebar had about no room on 2026-08-01, and it now starts a
  row lower, so don't lengthen the skills.

## fitcheck.py (office desktop)

Recalibrated on 2026-11-30 against the 2026-11-21 reference set (`CALIBRATED_TO`).
On the current `content.js` it says FITS, with no ambiguous paragraphs.

- **`MAIN`, `SIDE`, `BASELINE`** come from `python tools/calibrate.py`. It finds every
  line break in `tools/reference/` and the widths at which fitcheck breaks in the same
  place. v2 came out at 538.70–543.33pt, its old range plus about 25pt; the v1 and v3
  ranges sit inside their 2026-08-01 ones.
- **`SLACK`**, in lines beyond the baseline, from the room above: v1 main 3 (about
  44pt above the footer band), v2 2, v3 main 1, v3 sidebar 3, v1 sidebar 0.
- v3 project names are bold links, so they're measured in Century Gothic Bold, read
  from the reference PDF.

"PROBABLY FITS" means over the baseline but inside the slack. That's fine for a
DOCX on the office desktop, but confirm it with a laptop build before sending PDFs.

## When a layout changes again

Do it on the laptop: build, check the PDFs, and replace the set in `tools/reference/`
(see its README). Update the dates and the room numbers here. Then, on the office
desktop, run `python tools/calibrate.py` on the `content.js` the new PDFs were made
from. Paste its ranges and totals into `fitcheck.py`, review `SLACK` against the free
space it prints, and set `CALIBRATED_TO`. Until that's done, fitcheck stops instead of
answering: keep edits length-neutral (swap words, don't add lines).

## This repo is public

Pay, notice period, form answers and anything else private stay in the private career
feed (`career-feeds/`). The personal site is in `personal-site/`. Both are separate
repos, ignored here, and the résumé builds without either.
