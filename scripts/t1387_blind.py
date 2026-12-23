"""Blind recount of last-two-glyph endings of paragraph-final and other line-final words."""
import collections, json, math, re, sys

PAGE = re.compile(r'^<(f[0-9A-Za-z]+)>\s+<!(.*)>')
LOCUS = re.compile(r'^<(f[0-9A-Za-z]+)\.(\w+),(.)(\w\w)(;\w)?>\s*(.*)$')


def clean(text):
    text = re.sub(r'<!.*?>', '', text)
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').replace("'", '')
    return re.sub(r'@\d+;', '?', text)


def read(path):
    lang = None
    words = {(l, f): [] for l in 'AB' for f in (True, False)}
    for line in open(path, encoding='latin-1'):
        if line.startswith('#'):
            continue
        page = PAGE.match(line)
        if page:
            found = re.search(r'\$L=(\w)', page.group(2))
            lang = found.group(1) if found else None
            continue
        locus = LOCUS.match(line.rstrip('\n'))
        if not locus or lang not in ('A', 'B') or not locus.group(4).startswith('P'):
            continue
        raw = locus.group(6)
        tokens = [t for t in re.split(r'[.,\s]+', clean(raw)) if t]
        if not tokens:
            continue
        word = tokens[-1].lower()
        if not re.fullmatch('[a-z]{2,}', word):
            continue
        words[lang, '<$>' in raw].append(word)
    return words


def fisher_greater(a, n1, b, n2):
    k, total = a + b, n1 + n2
    top = sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(k, n1) + 1))
    return top / math.comb(total, k)


def count(words):
    out = {}
    for lang in 'AB':
        final = collections.Counter(w[-2:] for w in words[lang, True])
        other = collections.Counter(w[-2:] for w in words[lang, False])
        n1, n2 = sum(final.values()), sum(other.values())
        endings = sorted((e for e in final if final[e] >= 20), key=lambda e: (-final[e], e))
        rows = []
        for e in endings:
            a, b = final[e], other[e]
            p = fisher_greater(a, n1, b, n2)
            rows.append({'ending': e, 'final': a, 'final_share': 100 * a / n1, 'other': b,
                         'other_share': 100 * b / n2, 'ratio': (a / n1) / (b / n2) if b else None,
                         'p': p, 'p_adj': min(1.0, p * len(endings))})
        out[lang] = {'n_final': n1, 'n_other': n2, 'rows': rows}
    return out


if __name__ == '__main__':
    json.dump(count(read(sys.argv[1])), sys.stdout, indent=1, sort_keys=True)
    print()
