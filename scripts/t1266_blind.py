"""T1266 blind pass: Voynich counts from T677's plan, report and tables only.
Usage: t1266_blind.py DL OUT.json"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1266_stats import Null, bh, observed

LOCUS = re.compile(r'^<(f\w+)\.(\w+),([^>]*)>\s*(.*)$')
FIRST = re.compile(r'c[tkpf]h|ch|sh|.')


def read(path):
    """Paragraphs of line openings: P loci, a new paragraph at <%> or a new page."""
    paragraphs, page = [], None
    for raw in Path(path).read_text(encoding='latin-1').splitlines():
        m = LOCUS.match(raw)
        if not m or m[3][1] != 'P':
            continue
        text = m[4]
        start = '<%>' in text or m[1] != page
        page = m[1]
        text = re.sub(r'<[^>]*>|\{[^}]*\}', '', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        word = re.split(r'[.,]', text.strip())[0]
        glyph = FIRST.match(word)
        glyph = glyph[0] if glyph else '?'
        if len(glyph) == 3:
            glyph = glyph[1]
        if start or not paragraphs:
            paragraphs.append([])
        paragraphs[-1].append(glyph)
    return paragraphs


def score(paragraphs):
    counts = Counter(g for p in paragraphs for g in p)
    named = sorted(counts, key=lambda g: (-counts[g], g))[:11]
    coded = [[g if g in named else 'other' for g in p] for p in paragraphs]
    seen = observed(coded)
    rows = []
    for a in named + ['other']:
        for b in named + ['other']:
            if a == b:
                continue
            null = Null(coded, a, b)
            if null.expected < 5:
                continue
            k = seen[a, b]
            rows.append({'above': a, 'below': b, 'observed': k, 'expected': float(null.expected),
                         'upper': null.upper(k), 'lower': null.lower(k), 'two': null.two_sided(k)})
    for row, q in zip(rows, bh([r['two'] for r in rows])):
        row['q'] = q
        row['pass'] = q <= .05
    return {'paragraphs': len(coded), 'lines': sum(map(len, coded)), 'named': named, 'eligible': len(rows),
            'excess': sum(r['pass'] and r['observed'] > r['expected'] for r in rows),
            'shortage': sum(r['pass'] and r['observed'] < r['expected'] for r in rows), 'rows': rows}


if __name__ == '__main__':
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {name: score(read(dl / 'ivtff' / f'{name}.txt')) for name in ('ZL3b-n', 'GC2a-n', 'IT2a-n')}
    out.write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8', newline='\n')
    for name, r in result.items():
        print(name, {k: r[k] for k in ('paragraphs', 'lines', 'eligible', 'excess', 'shortage', 'named')})
