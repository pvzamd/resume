#!/usr/bin/env python3
"""One-page check without Word: simulate Word's line wrapping for content.js and
compare line totals per layout with the reference Word-made PDFs in tools/reference/.

    python tools/fitcheck.py [content.js]

Needs Node (to read content.js), fontTools and PyMuPDF. Calibri / Calibri Light
come from C:/Windows/Fonts; Century Gothic and Century Gothic Bold (v3) are read from
the embedded subsets in the v3 reference PDF.

The numbers below (MAIN, SIDE, BASELINE, SLACK) are measured on the reference set
named by CALIBRATED_TO, and the check stops if tools/reference/ holds a different set.
`python tools/calibrate.py` re-measures them from every line break in the reference
PDFs; when a layout changes, replace the reference set (see its README), run that,
and paste its output here. Paragraph count per column must stay the same for a fair
comparison: moving a bullet between jobs is fine, adding a bullet overall is not.
"""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import fitz
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
# The reference: Word-made PDFs of the current layout, one set, which the build never
# moves (it only archives dist/). The numbers below must be measured on that set.
REF = ROOT / 'tools' / 'reference'
CALIBRATED_TO = '2026-11-21'  # date of the reference set the numbers below came from


def ref_pdf(version):
    found = sorted(REF.glob(f'parvez_ahmed_{version}_*.pdf'))
    if len(found) != 1:
        sys.exit(f'fitcheck: expected one v{version} PDF in tools/reference/, found {len(found)}.')
    return found[0]


V3_PDF = ref_pdf(3)

# Line totals of the reference PDFs, which Word rendered on one page.
BASELINE = {'v1 main': 31, 'v2 main': 26, 'v3 main': 39, 'v1 sidebar': 25, 'v3 sidebar': 23}
# Lines that still fit beyond the baseline, from the free space under each column in
# the reference PDFs (CLAUDE.md lists it): v1 main ~44pt above the footer band at
# 13.2pt a line; v2 ~35pt at 13pt; v3 main ~20pt and v3 sidebar ~45pt at 12.25pt.
# v1's sidebar already runs into the footer band, so it gets none.
SLACK = {'v1 main': 3, 'v2 main': 2, 'v3 main': 1, 'v1 sidebar': 0, 'v3 sidebar': 3}


def load_font(src):
    f = TTFont(src) if isinstance(src, str) else TTFont(io.BytesIO(src))
    return {'cmap': f.getBestCmap() or {}, 'hmtx': f['hmtx'].metrics, 'upm': f['head'].unitsPerEm}


def embedded(pdf, name):
    """The largest embedded subset of font `name` (e.g. 'CenturyGothic') in the PDF."""
    doc, best = fitz.open(str(pdf)), None
    for xref, _, _, base, _, _ in doc[0].get_fonts():
        if base.endswith('+' + name):
            f = load_font(doc.extract_font(xref)[3])
            if best is None or len(f['cmap']) > len(best['cmap']):
                best = f
    if best is None:
        sys.exit(f'fitcheck: no embedded {name} in {pdf.name}')
    return best


FONTS = {
    'calibri': load_font('C:/Windows/Fonts/calibri.ttf'),
    'calibri-b': load_font('C:/Windows/Fonts/calibrib.ttf'),
    'calibri-l': load_font('C:/Windows/Fonts/calibril.ttf'),
    'gothic': embedded(V3_PDF, 'CenturyGothic'),
    'gothic-b': embedded(V3_PDF, 'CenturyGothic-Bold'),
}
# A glyph missing from a PDF subset borrows from these, in order, before the last resort.
FALLBACK = {'gothic-b': ['gothic'], 'gothic': []}


def width(text, font, size):
    f, w = FONTS[font], 0.0
    for ch in text:
        for name in [font] + FALLBACK.get(font, []):
            g = FONTS[name]['cmap'].get(ord(ch))
            if g is not None:
                w += FONTS[name]['hmtx'][g][0] / FONTS[name]['upm'] * size
                break
        else:  # missing from the subsets (e.g. a new symbol): approximate from Calibri
            c = FONTS['calibri']
            g2 = c['cmap'].get(ord(ch))
            w += (c['hmtx'][g2][0] / c['upm'] * 1.25 if g2 else 0.5) * size
    return w


# Break opportunities: after spaces, and after a hyphen or en dash inside a word.
PIECE_RE = re.compile(r'[^ \-\u2013]*[\-\u2013]+(?=[^ ])|[^ ]+ *| +')


def runs(markup, font, bold_font=None, link_font=None):
    out = []
    for m in re.finditer(r'\*\*([\s\S]*?)\*\*|\[\[([\s\S]*?)\]\]|([^*\[]+|[*\[])', markup):
        if m.group(1) is not None:
            out.append((m.group(1), bold_font or font))
        elif m.group(2) is not None:
            out.append((m.group(2), link_font or font))
        else:
            out.append((m.group(3), font))
    return out


def tokens(markup, font, size, bold_font=None, link_font=None):
    """Unbreakable pieces as [text, width, width without trailing spaces]."""
    toks = []
    for text, f in runs(markup, font, bold_font, link_font):
        for p in PIECE_RE.findall(text):
            toks.append([p, width(p, f, size), width(p.rstrip(' '), f, size)])
    merged = []  # glue pieces split only by a run boundary
    for t in toks:
        if merged and not merged[-1][0].endswith(' ') and not re.search(r'[\-\u2013]$', merged[-1][0]):
            m = merged[-1]
            merged[-1] = [m[0] + t[0], m[1] + t[1], m[1] + t[2]]
        else:
            merged.append(t)
    return merged


def lines(markup, font, size, w, w_first=None, bold_font=None, link_font=None):
    n, cur, limit = 0, 0.0, (w_first or w)
    started = False
    for p, wt, wc in tokens(markup, font, size, bold_font, link_font):
        if started and cur + wc > limit + 1e-6:
            n, cur, limit = n + 1, 0.0, w
        cur += wt
        started = True
    return n + 1 if started else 0


# Calibrated text widths in pt, as [lo, hi) ranges; a paragraph whose line count
# differs across the range is reported as ambiguous.
MAIN = {  # bullet text width; unindented paragraphs get the extra width
    # layout: (font, size, bold font, project link font, width range, extra width)
    'v1': ('calibri-l', 10.0, None, None, (429.72, 431.02), {'profile': 0.0, 'project': 0.0}),
    'v2': ('calibri', 9.5, 'calibri-b', None, (538.70, 543.33), {'profile': 11.35, 'project': 0.0}),
    'v3': ('gothic', 10.0, None, 'gothic-b', (393.64, 394.34), {'profile': 9.0, 'project': 9.0}),
}
SIDE = {  # skills rows: font, first-line width range, continuation-line width range
    'v1': ('calibri-l', (108.52, 117.07), (118.52, 122.56)),  # the first line starts after an icon
    'v3': ('gothic', (150.59, 153.28), (150.59, 153.28)),  # no indent: both ranges measured, intersected
}


def spread(rng):
    lo, hi = rng
    return [lo + 0.01, (lo + hi) / 2, hi - 0.01]


def load_content(path):
    return json.loads(subprocess.run(
        ['node', '-e', f'console.log(JSON.stringify(require({json.dumps(str(path))})))'],
        capture_output=True, text=True, check=True).stdout)


def main_paras(C, layout):
    """Main-column paragraphs in page order: (name, markup, extra width, link font)."""
    _, _, _, plink, _, extra = MAIN[layout]
    out = [('profile', C['profile'], extra['profile'], None)]
    out += [(f"{j['company'][:12]} #{i + 1}", b, 0.0, None)
            for j in C['jobs'] for i, b in enumerate(j['bullets'])]
    out += [(f'project #{i + 1}', p, extra['project'], plink) for i, p in enumerate(C['projects'])]
    return out


def side_paras(C):
    return [(f'skills "{label}"', f'**{label}:** {val}') for label, val in C['skills']]


def main():
    if not V3_PDF.stem.endswith(CALIBRATED_TO):
        sys.exit(f'fitcheck: its numbers are for the {CALIBRATED_TO} layout, but the reference in '
                 f'tools/reference/ is {V3_PDF.name}. Run tools/calibrate.py and paste its numbers '
                 'into MAIN, SIDE and BASELINE, review SLACK, then set CALIBRATED_TO (see CLAUDE.md).')
    path = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'content.js').resolve()
    C = load_content(path)

    totals, ambiguous = {}, []
    for L, (font, size, bold, _, rng, _) in MAIN.items():
        total = 0
        for name, m, ex, link in main_paras(C, L):
            ns = {lines(m, font, size, w + ex, bold_font=bold, link_font=link) for w in spread(rng)}
            total += max(ns)
            if len(ns) > 1:
                ambiguous.append(f'{L} {name}: {min(ns)} or {max(ns)} lines')
        totals[f'{L} main'] = total
    for L, (font, first, cont) in SIDE.items():
        total = 0
        for name, m in side_paras(C):
            ns = {lines(m, font, 10.0, wc, wf) for wf, wc in zip(spread(first), spread(cont))}
            total += max(ns)
            if len(ns) > 1:
                ambiguous.append(f'{L} {name}: {min(ns)} or {max(ns)} lines')
        totals[f'{L} sidebar'] = total

    worst = 'ok'
    for k, n in totals.items():
        over = n - BASELINE[k]
        if over <= 0:
            verdict = 'ok'
        elif over <= SLACK[k]:
            verdict, worst = f'+{over} (inside estimated slack of {SLACK[k]})', 'check' if worst == 'ok' else worst
        else:
            verdict, worst = f'+{over} OVER', 'over'
        print(f'{k:11} {n:3} lines (baseline {BASELINE[k]})  {verdict}')
    for a in ambiguous:
        print('  ambiguous: ' + a)
    print({'ok': 'FITS: no layout exceeds its proven baseline.',
           'check': 'PROBABLY FITS: over the baseline but inside the estimated slack; confirm with a real PDF.',
           'over': 'DOES NOT FIT: trim the paragraphs above.'}[worst])
    sys.exit(1 if worst == 'over' else 0)


if __name__ == '__main__':
    main()
