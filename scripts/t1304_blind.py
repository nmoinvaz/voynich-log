"""Blind pass for T1304: GC2a comma counts and last-gap odds from T680's write-up alone."""
import collections
import pathlib
import re
import sys
from fractions import Fraction

LOCUS = re.compile(r'<(f[^.>]+)\.(\w+),.(..)[^>]*>\s*(.*)')
PAGE = re.compile(r'<(f[^.>]+)>\s*<!(.*)>')
TOKEN = re.compile(r'@\d+;|.')
CLOSERS = set('ynrlmsg')


def read(path):
    pages, loci = {}, []
    for line in path.read_text(encoding='latin-1').splitlines():
        head = PAGE.match(line)
        if head:
            found = re.search(r'\$L=(\w)', head[2])
            pages[head[1]] = found[1] if found else ''
            continue
        m = LOCUS.match(line)
        if m:
            loci.append((m[1], m[2], m[3], m[4]))
    return pages, loci


def clean(text):
    """Return the text without markup, and the gap positions taken by drawings."""
    text = re.sub(r'<!.*?>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('<->', '|').replace('<~>', '|')
    return re.sub(r'<.*?>', '', text).strip()


def split(text):
    parts = re.split(r'([.,|])', text)
    return parts[0::2], parts[1::2]


def inventory(loci, pages):
    out = collections.Counter()
    for page, _, kind, raw in loci:
        text = clean(raw)
        words, seps = split(text)
        out['text commas'] += text.count(',')
        numeric = re.match(r'f\d', page)
        if not numeric:
            out['rosette commas'] += text.count(',')
            continue
        out['numeric-page commas'] += text.count(',')
        if kind[0] == 'P':
            out['paragraph commas'] += text.count(',')
            out['paragraph commas ' + pages.get(page, '')] += text.count(',')
    return out


def lines(loci, pages):
    for page, num, kind, raw in loci:
        if kind[0] == 'P' and re.match(r'f\d', page):
            words, seps = split(clean(raw))
            yield page, num, pages.get(page, ''), '<$>' in raw, words, seps


def readable(word):
    return bool(word) and '?' not in word


def glyph_map(gc, zl):
    other = {(p, n): w for p, n, _, _, w, _ in lines(zl[1], zl[0])}
    votes = collections.defaultdict(collections.Counter)
    for page, num, _, _, words, _ in lines(gc[1], gc[0]):
        mate = other.get((page, num))
        if mate and len(mate) == len(words):
            for a, b in zip(words, mate):
                if readable(a) and re.search(r'[a-z]$', b):
                    votes[TOKEN.findall(a)[-1]][b[-1]] += 1
    return {g: c.most_common(1)[0][0] for g, c in votes.items()}


def tables(reading, mapping, back):
    cells = collections.defaultdict(lambda: [0, 0, 0, 0])
    for _, _, _, final, words, seps in lines(reading[1], reading[0]):
        if final or sum(map(readable, words)) < 4:
            continue
        target = len(words) - 1 - back
        for i, sep in enumerate(seps):
            if sep == '|' or not (readable(words[i]) and readable(words[i + 1])):
                continue
            last = TOKEN.findall(words[i])[-1]
            last = mapping.get(last, '') if mapping is not None else last
            cls = 'o' if last == 'o' else 'closer' if last in CLOSERS else 'other'
            cells[cls][(0 if i + 1 == target else 2) + (0 if sep == ',' else 1)] += 1
    return cells


def odds(cells):
    top = sum(Fraction(a * d, a + b + c + d) for a, b, c, d in cells.values())
    bottom = sum(Fraction(b * c, a + b + c + d) for a, b, c, d in cells.values())
    return top / bottom


def main():
    data = pathlib.Path(sys.argv[1])
    gc, zl = read(data / 'GC2a-n.txt'), read(data / 'ZL3b-n.txt')
    for name, reading in (('GC2a', gc), ('ZL3b', zl)):
        for key, value in sorted(inventory(reading[1], reading[0]).items()):
            print(f'{name}\t{key}\t{value}')
    mapping = glyph_map(gc, zl)
    for name, reading, m in (('GC2a', gc, mapping), ('ZL3b', zl, None)):
        for back in (0, 1):
            cells = tables(reading, m, back)
            flat = ' '.join(f'{k}={v}' for k, v in sorted(cells.items()))
            print(f'{name}\tback {back}\tOR {float(odds(cells)):.6f}\t{flat}')


if __name__ == '__main__':
    main()
