"""Blind recount of the interval-coded chant measures."""
import collections, csv, math, os, random, re, sys

DL = os.path.expanduser('~/Source/voynich-log/dl')
csv.field_size_limit(10**9)
SCALE = '89abcdefghjklmnopqrs'
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def chants():
    rows = [r for r in csv.DictReader(open(DL + '/cantus/csv/chant.csv', encoding='utf-8'))
            if r['volpiano'] and r['full_text_manuscript']]
    keep = sorted(random.Random(1).sample(range(len(rows)), 1659))
    return [rows[i]['volpiano'] for i in keep]


def code(vols, unit, coding):
    out = []
    for v in vols:
        prev, units = None, []
        for g in re.split(r'-{3,}' if unit == 'word' else r'-+', v):
            u = []
            for c in g:
                c = c.lower() if c.isalpha() else c
                if c not in SCALE:
                    continue
                n = SCALE.index(c)
                if coding == 'pitch':
                    u.append(c)
                elif prev is not None:
                    u.append(max(-4, min(4, n - prev)))
                prev = n
            if u:
                units.append(tuple(u))
        if units:
            out.append(units)
    return out


def voynich(braces):
    pages, lang = collections.OrderedDict(), {}
    for line in open(DL + '/ivtff/ZL3b-n.txt', encoding='utf-8', errors='replace'):
        m = re.match(r'<(f[^.>]+)>\s*(.*)', line)
        if m:
            l = re.search(r'\$L=(\w)', m[2])
            lang[m[1]] = l[1] if l else '?'
            continue
        m = re.match(r'<(f[^.>]+)\.[^>]*>\s*(.*)', line)
        if not m:
            continue
        t = re.sub(r'<[^>]*>', '.', m[2].strip())
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if braces == 'delete' else re.sub(r'[{}]', '', t)
        for w in re.split(r'[.,\s]+', t):
            if re.fullmatch(r'[a-z]+', w):
                pages.setdefault(m[1], []).append(tuple(GLYPH.findall(w)))
    return {x: [u for p, u in pages.items() if lang[p] == x] for x in 'AB'}


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def mi(pairs):
    return (entropy(collections.Counter(a for a, _ in pairs))
            + entropy(collections.Counter(b for _, b in pairs))
            - entropy(collections.Counter(pairs)))


def edit1(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    i = 0
    while i < min(la, lb) and a[i] == b[i]:
        i += 1
    if la == lb:
        return a[i + 1:] == b[i + 1:]
    return a[i + 1:] == b[i:] if la > lb else a[i:] == b[i + 1:]


def neighbor_rates(docs):
    n = rep = one = 0
    for d in docs:
        for i in range(1, len(d)):
            n += 1
            rep += d[i] == d[i - 1]
            one += edit1(d[i], d[i - 1])
    return rep / n, one / n


def near(docs):
    cache, hit, n = {}, 0, 0
    for d in docs:
        for i, u in enumerate(d):
            n += 1
            for v in d[max(0, i - 10):i]:
                k = (u, v)
                r = cache.get(k)
                if r is None:
                    r = cache[k] = edit1(u, v)
                if r:
                    hit += 1
                    break
    return hit / n


def shuffled(docs, rng):
    return [rng.sample(d, len(d)) for d in docs]


def static(docs):
    units = [u for d in docs for u in d]
    pairs = [(a, b) for u in units for a, b in zip(u, u[1:])]
    pc = collections.Counter(p for p in pairs if p[0] != p[1])
    major = total = two = 0
    for (a, b), n in pc.items():
        m = pc.get((b, a), 0)
        if m and str(a) > str(b):
            continue
        s = n + m
        total += s
        major += max(n, m)
        two += s if min(n, m) / s >= 0.10 else 0
    sym = collections.Counter(s for u in units for s in u)
    pos = [(s, 'only' if len(u) == 1 else 'first' if i == 0 else 'last' if i == len(u) - 1
            else 'middle') for u in units for i, s in enumerate(u)]
    nsym = sum(sym.values())
    return {
        'units': len(units),
        'pair_order': 100 * major / total,
        'place_info': 100 * mi(pos) / entropy(sym),
        'two_way': 100 * two / total,
        'next_bits': entropy(collections.Counter(pairs))
        - entropy(collections.Counter(a for a, _ in pairs)),
        'len': nsym / len(units),
        'top5': 100 * sum(v for _, v in sym.most_common(5)) / nsym,
        'within_mi': mi(pairs),
    }


def drawn(docs, seed, nshuf, nedge, nnear, edges=True):
    rng = random.Random(seed)
    real = neighbor_rates(docs)
    sh = [neighbor_rates(shuffled(docs, rng)) for _ in range(nshuf)]
    out = {'repeats': real[0] / (sum(a for a, _ in sh) / nshuf),
           'one_off': real[1] / (sum(b for _, b in sh) / nshuf)}

    def edge(ds):
        return mi([(a[-1], b[0]) for d in ds for a, b in zip(d, d[1:])])
    if edges:
        out['edge'] = edge(docs) - sum(edge(shuffled(docs, rng)) for _ in range(nedge)) / nedge
    out['near'] = 100 * (near(docs) - sum(near(shuffled(docs, rng)) for _ in range(nnear)) / nnear)
    return out


def main():
    vols = chants()
    texts = {}
    v = voynich('delete')
    texts['voy_A'], texts['voy_B'] = v['A'], v['B']
    for unit in ('word', 'neume'):
        for coding in ('pitch', 'interval'):
            texts[unit + '_' + coding] = code(vols, unit, coding)
    res = {}
    for name, docs in texts.items():
        r = static(docs)
        r.update(drawn(docs, 0, 20, 20, 5))
        r['R'] = r['edge'] / r['within_mi']
        res[name] = r
    keys = ['pair_order', 'place_info', 'two_way', 'next_bits', 'len', 'top5', 'repeats', 'one_off']
    for name, r in res.items():
        ok = 0
        for k in keys:
            lo, hi = sorted((res['voy_A'][k], res['voy_B'][k]))
            ok += 0.85 * lo <= r[k] <= 1.15 * hi
        r['score'] = ok
    print('text,key,value')
    for name, r in res.items():
        for k, val in r.items():
            print('%s,%s,%s' % (name, k, val if isinstance(val, int) else '%.4f' % val))


main()
