"""Blind recount of first-line page-unique word shares. Usage: t1501_blind.py DL REPO"""
import gzip, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL, REPO = Path(sys.argv[1]), Path(sys.argv[2])
LETTERS = re.compile(r'[^\W\d_]+')


def voynich():
    pages = {}
    for line in (DL / 'ivtff/ZL3b-n.txt').read_text(encoding='latin-1').splitlines():
        m = re.match(r'<(f\d+[rv]\d*)\.\d+\w*,.(P)\w*[^>]*>\s*(.*)', line)
        if not m:
            continue
        t = m.group(3).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'[{}]', '', t)
        words = [w.strip() for w in re.split(r'[.,]', t)]
        words = [w for w in words if w and '?' not in w]
        if words:
            pages.setdefault(m.group(1), []).append(words)
    return pages


def folio(p):
    return int(re.match(r'f(\d+)', p).group(1))


def dioscorides(notes=False):
    import xml.etree.ElementTree as ET
    root = ET.parse(DL / 'dioscorides/dioscorides.xml').getroot()
    skip = {'head'} if notes else {'note', 'head'}

    def text(e):
        out = [e.text or '']
        for c in e:
            if c.tag.split('}')[-1] not in skip:
                out.append(text(c))
            out.append(c.tail or '')
        return ''.join(out)

    pages = {}
    for i, d in enumerate(e for e in root.iter() if e.get('subtype') == 'chapter'):
        w = LETTERS.findall(unicodedata.normalize('NFC', text(d).lower()))
        pages[i] = [w[k:k + 10] for k in range(0, len(w), 10)]
    return pages


def macer():
    s = gzip.decompress((REPO / 'research/2026-11-18-noms-dans-les-notices/historique/source.wiki.gz').read_bytes()).decode()
    parts = re.split(r'(?m)^==\s*[IVXLCDM]+\..*==\s*$', s)[1:]
    pages = {}
    for i, block in enumerate(parts):
        body = re.search(r'<poem>(.*?)</poem>', block, re.S).group(1)
        body = re.sub(r'\{\{Versus\|\d+\}\}', ' ', body)
        body = unicodedata.normalize('NFD', body.lower())
        body = ''.join(c for c in body if not unicodedata.combining(c))
        pages[i] = [w for w in (LETTERS.findall(l) for l in body.splitlines()) if w]
    return pages


def score(name, pages):
    pages = {k: v for k, v in pages.items() if len(v) >= 2}
    seen = Counter(w for v in pages.values() for w in {w for l in v for w in l})
    first = [w for v in pages.values() for w in v[0]]
    later = [w for v in pages.values() for l in v[1:] for w in l]
    a = sum(seen[w] == 1 for w in first)
    b = sum(seen[w] == 1 for w in later)
    fa, lb = a / len(first), b / len(later)
    print(f'{name}: pages {len(pages)} first {a}/{len(first)} {100*fa:.2f}% later {b}/{len(later)} {100*lb:.2f}% ratio {fa/lb:.4f}')


v = voynich()
score('dioscorides', dioscorides())
score('dioscorides_footnotes_kept', dioscorides(notes=True))
score('macer', macer())
score('herbal', {p: x for p, x in v.items() if folio(p) <= 57})
score('nonherbal', {p: x for p, x in v.items() if folio(p) >= 58})
score('all', v)
