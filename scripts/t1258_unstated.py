#!/usr/bin/env python3
"""Effect of each unstated parse step: change one convention at a time, count differing exact values."""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1258_recount as R


def load(name, off=None):
    pages, lang, rows = {}, {}, []
    folio = r'f\w+' if off == 'rosettes' else r'f\d+[rv]\d?'
    for raw in (R.DATA / R.FILES[name]).read_text(encoding='utf-8').splitlines():
        head = re.match(rf'<({folio})>\s*<!(.*)>', raw)
        if head:
            pages[head[1]] = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            lang[head[1]] = pages[head[1]].get('L')
            continue
        locus = re.match(rf'<({folio})\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not locus:
            continue
        page, mark = locus[1], locus[2]
        text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', locus[3]).replace('<->', '.')
        if off == 'tilde':
            text = text.replace('<~>', '.')
        start = '<%>' in text or (mark == '@' and off != 'at')
        end = '<$>' in text
        text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text))
        if off != 'comma':
            text = text.replace(',', '.')
        words = [w for w in text.split('.') if re.fullmatch('[a-z]+', w)]
        code = R.first_class(words[0]) if words else 0
        if off == 'rawfirst':
            code = R.first_class(locus[3])
        if words or off == 'keeplines':
            rows.append((lang.get(page), page, code, start, end))
    paragraphs = []
    for wanted in ('all',) if off == 'language' else ('A', 'B'):
        current = None
        for language, page, code, start, end in rows:
            if wanted != 'all' and language != wanted:
                continue
            if start or current is None or current[0] != page:
                current = (page, [])
                paragraphs.append(current)
            current[1].append(code)
            if end and off == 'end':
                current = None
    return pages, paragraphs


def exact_values(off):
    out = {}
    sections = {p: h.get('I') for p, h in load('ZL3b', off)[0].items()}
    for name in R.FILES:
        pages, paragraphs = load(name, off)
        members = {}
        for page, p in paragraphs:
            hand, sec = pages[page].get('H'), sections.get(page)
            if hand is None:
                continue
            keys = [hand + '|' + sec, '*|' + sec]
            if sec == 'H' and pages[page].get('L') == 'B' and hand in ('2', '3'):
                keys.append('2+3|H-B')
            for key in keys:
                members.setdefault(key, []).append(p)
        for key, ps in members.items():
            out[name, key, 'paragraphs'] = len(ps)
            out[name, key, 'lines'] = sum(map(len, ps))
            if len(ps) >= 30:
                observed, exact = R.total(ps), sum(R.expectation(ps))
                out[name, key, 'observed'] = observed
                out[name, key, 'expected'] = round(exact, 1)
                out[name, key, 'ratio'] = round(observed / exact, 3)
    return out


STEPS = [
    ('language', 'Only pages with $L are read; A paragraphs then B', 'read every page in file order'),
    ('keeplines', 'A line with no word made only of a-z is dropped', 'keep every line'),
    ('rawfirst', "A line's class comes from its first all a-z word", 'use the first glyph of the raw line'),
    ('tilde', '<~> is removed and joins the words around it', 'treat <~> as a space'),
    ('comma', 'A comma splits words', 'comma does not split'),
    ('end', 'A paragraph starts at <%>, an @ locus or a new page; <$> does not close it', '<$> also closes'),
    ('at', 'An @ locus starts a paragraph', 'only <%> or a new page starts one'),
    ('rosettes', 'Folio names must be f<number><r|v>, so fRos is left out', 'include fRos'),
]


def main():
    base = exact_values(None)
    rows = []
    for off, convention, other in STEPS:
        alt = exact_values(off)
        keys = sorted(set(base) | set(alt))
        diff = [k for k in keys if base.get(k) != alt.get(k)]
        observed = [k for k in diff if k[2] == 'observed']
        example = ''
        if diff:
            k = (observed or diff)[0]
            example = f'; e.g. {k[0]} {k[1]} {k[2]} {base.get(k)} -> {alt.get(k)}'
        rows.append((convention, other, f'{len(diff)} of {len(keys)} exact values change{example}'))
    rows += [
        ('Planted target uses the unrounded ratio 647 / pooled expectation', 'use 1.3701',
         'no planted target changes (checks.csv planted rows)'),
        ('Plant: from the 20 false-positive shuffles, one swap at a time, uniform over all gaining swaps that '
         'do not overshoot; stops when none is left', 'random swaps until the target is reached (first pass)',
         'affects Completed and Detected only; first.json has 20 of 20 in every gated group'),
        ('Shuffles: Random(701) per group for gate and score; paragraphs under 5 lines untouched',
         'own seed 1258', 'draw-based values only, judged within tolerance'),
        ('Gallows benches cth, ckh, cph, cfh count as t, k, p, f', 'first character c',
         'none: neither form is in the seven pairs'),
        ('A plant counts as detected only if it reached the target and has p < .01', 'count any plant with p < .01',
         'IT2a 1|P and *|P Detected would exceed Completed (20 v 17 here); no gate label changes'),
        ('Cut is the smallest total with p < .01 against the null', 'same as first pass', 'none'),
    ]
    with open(sys.argv[1], 'w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(('convention in reviewed code', 'natural alternative', 'effect'))
        writer.writerows(rows)


if __name__ == '__main__':
    main()
