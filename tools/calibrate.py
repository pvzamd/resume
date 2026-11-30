#!/usr/bin/env python3
"""Measure fitcheck.py's numbers from the reference PDFs in tools/reference/.

    python tools/calibrate.py [content.js]

content.js must be the text the reference PDFs were made from. For every paragraph
fitcheck models (profile, bullets, projects, skill rows), this finds the paragraph's
lines in the PDF and, from each line break, the text widths at which fitcheck's
wrapping puts the break in the same place: a line has to fit, and the line plus the
next word must not. The intersection over all paragraphs is the width range for
MAIN / SIDE, and the line totals are BASELINE. SLACK (spare room) is a judgement
from the page, so it is printed as free space for you to convert.
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitcheck as F  # noqa: E402

# Where each column's lines are on the page: x of the line start, and the y band.
COLUMNS = {
    'v1 main': (1, lambda x, y: 160 <= x < 200 and y > 95),
    'v1 sidebar': (1, lambda x, y: x < 160 and y > 170),
    'v2 main': (2, lambda x, y: x < 100 and y > 95),
    'v3 main': (3, lambda x, y: x >= 185 and y > 95),
    'v3 sidebar': (3, lambda x, y: x < 185 and y > 195),
}


def norm(s):
    s = unicodedata.normalize('NFKC', s).replace('’', "'").replace('‘', "'")
    s = ''.join(ch for ch in s if not ('' <= ch <= ''))  # icon glyphs
    s = s.strip().lstrip('•·').strip()
    return s


def squash(s):
    return re.sub(r'\s+', '', s)


def pdf_lines(version, keep):
    page = F.fitz.open(str(F.ref_pdf(version)))[0]
    out = []
    for b in page.get_text('dict')['blocks']:
        for ln in b.get('lines', []):
            t = norm(''.join(s['text'] for s in ln['spans']))
            x0, y0, _, y1 = ln['bbox']
            if t and keep(x0, y0):
                out.append((y0, x0, y1, t))
    return sorted(out)


def split_lines(markup, lines):
    """Consecutive PDF lines, from the start, that make up this paragraph's text."""
    want = squash(re.sub(r'\*\*|\[\[|\]\]', '', markup))
    for start in range(len(lines)):
        got, i = '', start
        while i < len(lines) and want.startswith(got + squash(lines[i][3])):
            got += squash(lines[i][3])
            i += 1
            if got == want:
                return start, [ln[3] for ln in lines[start:i]]
    raise SystemExit(f'calibrate: paragraph not found in the PDF: {markup[:60]!r}')


def bounds(toks, texts):
    """Width bounds (first line, continuation lines) from where the PDF broke."""
    first, cont, k = [0.0, float('inf')], [0.0, float('inf')], 0
    for n, text in enumerate(texts):
        target, got, start = squash(text), '', k
        while got != target:
            if k >= len(toks) or not target.startswith(got + squash(toks[k][0])):
                raise SystemExit(f'calibrate: the PDF breaks inside a word fitcheck cannot break: {text!r}')
            got += squash(toks[k][0])
            k += 1
        fit = sum(t[1] for t in toks[start:k - 1]) + toks[k - 1][2]
        rng = first if n == 0 else cont
        rng[0] = max(rng[0], fit)
        if n < len(texts) - 1:  # the next word must not have fitted
            rng[1] = min(rng[1], sum(t[1] for t in toks[start:k]) + toks[k][2])
    return first, cont


def meet(a, b):
    return [max(a[0], b[0]), min(a[1], b[1])]


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else F.ROOT / 'content.js').resolve()
    C = F.load_content(path)
    baseline, ok = {}, True

    for L, (font, size, bold, _, _, _) in F.MAIN.items():
        version, keep = COLUMNS[f'{L} main']
        lines, used, total = pdf_lines(version, keep), 0, 0
        per_kind = {}
        for name, m, ex, link in F.main_paras(C, L):
            start, texts = split_lines(m, lines[used:])
            used += start + len(texts)
            first, cont = bounds(F.tokens(m, font, size, bold, link), texts)
            w = meet(first, cont)
            kind = name.split(' ')[0] if name.startswith(('profile', 'project')) else 'bullet'
            per_kind[kind] = meet(per_kind.get(kind, [0.0, float('inf')]), [w[0] - ex, w[1] - ex])
            total += len(texts)
        rng = [0.0, float('inf')]
        for kind, r in per_kind.items():
            print(f'{L} {kind:8} width {r[0]:.2f} .. {r[1]:.2f}')
            rng = meet(rng, r)
        print(f'{L} MAIN width range ({rng[0]:.2f}, {rng[1]:.2f})  line total {total}')
        ok &= rng[0] < rng[1]
        baseline[f'{L} main'] = total

    for L, (font, _, _) in F.SIDE.items():
        version, keep = COLUMNS[f'{L} sidebar']
        lines, used, total = pdf_lines(version, keep), 0, 0
        first, cont = [0.0, float('inf')], [0.0, float('inf')]
        for name, m in F.side_paras(C):
            start, texts = split_lines(m, lines[used:])
            used += start + len(texts)
            f1, c1 = bounds(F.tokens(m, font, 10.0), texts)
            first, cont = meet(first, f1), meet(cont, c1)
            total += len(texts)
        cont = [cont[0], min(cont[1], 400.0)]  # rows with no continuation line set no top
        print(f'{L} SIDE first ({first[0]:.2f}, {first[1]:.2f})  continuation ({cont[0]:.2f}, {cont[1]:.2f})'
              f'  line total {total}')
        ok &= first[0] < first[1] and cont[0] < cont[1]
        baseline[f'{L} sidebar'] = total

    print('BASELINE =', baseline)
    for v in (1, 2, 3):
        page = F.fitz.open(str(F.ref_pdf(v)))[0]
        print(f'v{v}: page height {page.rect.height:.1f}pt; lowest text ends at '
              f'{max(ln["bbox"][3] for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])):.1f}pt')
    if not ok:
        raise SystemExit('calibrate: no single width reproduces every break; check the column filters.')


if __name__ == '__main__':
    main()
