"""Down-page position of twin words with paragraph-opening lines removed.

usage: t1662.py <data folder> <output json>
"""
import collections
import json
import pathlib
import random
import re
import statistics
import sys
from operator import mul

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOCUS = re.compile(r'<(f[^.>]+)\.[^,>]+,(.)(\w)[^>]*>\s*(.*)')
PAIRS = ('ch/sh', 'o/qo', 't/k')
SIGN = {'ch/sh': 1, 'o/qo': 1, 't/k': -1}
UNIT = re.compile(r'@\d+;|.')


def load(path, table=None, keep_bang=False):
    """Paragraph lines by page; each is (words, has <%>, at-locator, has <$>)."""
    pages = collections.OrderedDict()
    for raw in path.read_text(encoding='latin-1').splitlines():
        m = LOCUS.match(raw)
        if not m or m.group(3) != 'P' or m.group(2) not in '@+':
            continue
        page, locator, _, text = m.groups()
        start, end = '<%>' in text, '<$>' in text
        text = re.sub(r'<[-~]>', '.', text)
        text = re.sub(r'<[^>]*>', '', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        text = text.replace('{', '').replace('}', '')
        words = []
        for w in re.split(r'[.,]', text):
            w = w.strip()
            if not w:
                continue
            if table is None:
                if '?' in w or '!' in w:
                    continue
                words.append(w)
            else:
                out = ''.join(table.get(u, '?') for u in UNIT.findall(w))
                if '?' in out or '?' in w or ('!' in w and not keep_bang):
                    continue
                words.append(out)
        pages.setdefault(page, []).append((words, start, locator == '@', end))
    return pages


def build(raw, opening='both', drop=True, after=False):
    """Entering pages as lists of word lists, plus the number of opening lines dropped."""
    out, dropped = [], 0
    for lines in raw.values():
        if not after and len(lines) < 8:
            continue
        kept = []
        for i, (words, start, at, _) in enumerate(lines):
            is_open = start
            if opening in ('both', 'top'):
                is_open = start or at
            if opening == 'top':
                is_open = is_open or i == 0 or lines[i - 1][3]
            if not (drop and is_open):
                kept.append(words)
        if len(kept) < (8 if after else 2):
            continue
        dropped += len(lines) - len(kept)
        out.append(kept)
    return out, dropped


def mid(words):
    return words[1:-1] if len(words) >= 4 else []


def twins(pages):
    count = collections.Counter(w for p in pages for l in p for w in mid(l))
    big = sorted(w for w in count if count[w] >= 30)
    big_set = set(big)
    pairs = {k: [] for k in PAIRS}
    for w in big:
        if w.startswith('ch') and 'sh' + w[2:] in big_set:
            pairs['ch/sh'].append((w, 'sh' + w[2:]))
        if w.startswith('o') and 'q' + w in big_set:
            pairs['o/qo'].append((w, 'q' + w))
        for i, c in enumerate(w):
            if c == 't' and w[:i] + 'k' + w[i + 1:] in big_set:
                pairs['t/k'].append((w, w[:i] + 'k' + w[i + 1:]))
    return pairs


def ranks(n):
    return [k / (n - 1) for k in range(n)]


def describe(pages, pairs):
    """Exact values and the per-word weight of D."""
    total = collections.Counter()
    num = collections.Counter()
    for p in pages:
        for r, l in zip(ranks(len(p)), p):
            for w in mid(l):
                total[w] += r
                num[w] += 1
    weight = {p: num[p[0]] + num[p[1]] for p in pairs}
    W = sum(weight.values())
    A = sum(weight[p] * total[p[0]] / num[p[0]] for p in pairs) / W
    B = sum(weight[p] * total[p[1]] / num[p[1]] for p in pairs) / W
    coef = collections.defaultdict(float)
    for p in pairs:
        coef[p[0]] += weight[p] / W / num[p[0]]
        coef[p[1]] -= weight[p] / W / num[p[1]]
    return A, B, dict(coef)


def line_coefs(pages, coef):
    return [[sum(coef.get(w, 0.0) for w in mid(l)) for l in p] for p in pages]


def dot(coefs):
    return sum(sum(map(mul, c, ranks(len(c)))) for c in coefs)


def null(rng, lengths, coef_sets, draws=1000):
    """D under whole-line shuffles within pages, one stream for all coefficient sets."""
    base = [ranks(n) for n in lengths]
    out = [[] for _ in coef_sets]
    for _ in range(draws):
        sums = [0.0] * len(coef_sets)
        for i, r in enumerate(base):
            s = r[:]
            rng.shuffle(s)
            for j, cs in enumerate(coef_sets):
                sums[j] += sum(map(mul, cs[i], s))
        for j, v in enumerate(sums):
            out[j].append(v)
    return out


def bars(values, d):
    s = sorted(values)
    q95, q99 = s[949], s[989]
    hits = sum(v >= d for v in values)
    return q95, q99, hits


def result(d, q95, q99):
    return 'passes' if d > q99 else 'beyond q95 only' if d > q95 else 'short of q95'


def call(results):
    """results holds one label per scored pair; a pair not scored is None."""
    def rule(rs):
        if sum(r == 'passes' for r in rs) >= 2:
            return 'supported'
        if all(r == 'short of q95' for r in rs):
            return 'refuted'
        return 'mixed'
    if all(r is None for r in results):
        return 'control-failed'
    opts = [[r] if r else ['passes', 'beyond q95 only', 'short of q95'] for r in results]
    seen = {rule((a, b, c)) for a in opts[0] for b in opts[1] for c in opts[2]}
    return seen.pop() if len(seen) == 1 else 'undecided'


def score(pages, pairs, seed=1640, sweep=False):
    lengths = [len(p) for p in pages]
    exact = {k: describe(pages, pairs[k]) for k in PAIRS}
    cs = [line_coefs(pages, {w: SIGN[k] * v for w, v in exact[k][2].items()}) for k in PAIRS]
    draws = null(random.Random(seed), lengths, cs)
    out = {}
    for k, c, values in zip(PAIRS, cs, draws):
        A, B = exact[k][0], exact[k][1]
        d = dot(c)
        q95, q99, hits = bars(values, d)
        per = []
        for p in pairs[k]:
            a, b, _ = describe(pages, [p])
            per.append(SIGN[k] * (a - b) > 0)
        out[k] = {'pairs': len(pairs[k]), 'A': A, 'B': B, 'D': A - B, 'q95': SIGN[k] * q95,
                  'q99': SIGN[k] * q99, 'hits': hits, 'p': (1 + hits) / 1001,
                  'twins': sum(per), 'result': result(d, q95, q99)}
    if sweep:
        runs = {k: {'q95': [], 'q99': [], 'hits': [], 'result': []} for k in PAIRS}
        ds = [dot(c) for c in cs]
        for s in range(100):
            for k, d, values in zip(PAIRS, ds, null(random.Random(s), lengths, cs)):
                q95, q99, hits = bars(values, d)
                for name, v in zip(('q95', 'q99', 'hits', 'result'), (q95, q99, hits, result(d, q95, q99))):
                    runs[k][name].append(v)
        for k in PAIRS:
            r = runs[k]
            out[k]['sweep'] = {
                'sd_q95': statistics.stdev(r['q95']), 'sd_q99': statistics.stdev(r['q99']),
                'pass99': sum(x == 'passes' for x in r['result']),
                'pass95': sum(x != 'short of q95' for x in r['result']),
                'p_long': sum(r['hits']) / 100000}
    return out


def stream(tag, name, pair, purpose):
    return random.Random(f'1640:{tag}:{name}:{pair}:{purpose}')


def control(pages, pairs, tag, pair):
    sign = SIGN[pair]
    coef = describe(pages, pairs)[2]
    coef = {w: sign * v for w, v in coef.items()}
    a_forms = {p[0] for p in pairs}
    in_pairs = {w for p in pairs for w in p}

    def prepare(rng):
        base, sources, slots = [], [], []
        for page in pages:
            lines = page[:]
            rng.shuffle(lines)
            base.append([sum(coef.get(w, 0.0) for w in mid(l)) for l in lines])
            src, free = [], []
            for i, l in enumerate(lines):
                for w in mid(l):
                    if w in a_forms:
                        src.append((i, coef[w]))
                    if w not in in_pairs:
                        free.append(i)
            sources.append(src)
            slots.append(free)
        return base, sources, slots

    def plant(prepared, P, rng):
        base, sources, slots = prepared
        out = []
        for c, src, free in zip(base, sources, slots):
            c = c[:]
            free = free[:]
            for i, v in src:
                if rng.random() >= P:
                    continue
                if sign > 0:
                    ok = [n for n, j in enumerate(free) if j > i]
                else:
                    ok = [n for n, j in enumerate(free) if j < i]
                if not ok:
                    continue
                j = free.pop(rng.choice(ok))
                c[i] -= v
                c[j] += v
            out.append(c)
        return out

    calib = [prepare(stream(tag, 'base', pair, f'calib{n}')) for n in range(200)]

    def mean_d(P):
        return sum(dot(plant(c, P, stream(tag, 'plant', pair, f'calib{n}')))
                   for n, c in enumerate(calib)) / len(calib)

    lo, hi = 0.0, 1.0
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if mean_d(m) < 0.05 else (lo, m)
    P = (lo + hi) / 2
    lengths = [len(p) for p in pages]
    rows = []
    for n in range(20):
        prepared = prepare(stream(tag, 'base', pair, f'copy{n}'))
        planted = plant(prepared, P, stream(tag, 'plant', pair, f'copy{n}'))
        row = []
        for label, c in (('planted', planted), ('unplanted', prepared[0])):
            values = null(stream(tag, 'null', pair, f'{label}{n}'), lengths, [c])[0]
            q99 = sorted(values)[989]
            row += [dot(c), q99, dot(c) > q99]
        rows.append(row)
    ds, qs = [r[0] for r in rows], [r[1] for r in rows]
    res = {'P': P, 'planted_D': statistics.mean(ds), 'sd_D': statistics.stdev(ds),
           'q99': statistics.mean(qs), 'sd_q99': statistics.stdev(qs),
           'planted': sum(r[2] for r in rows), 'unplanted': sum(r[5] for r in rows)}
    res['gate'] = 'passes' if res['planted'] >= 18 and res['unplanted'] <= 1 else 'fails'
    return res


def shares(pages):
    hit, all_ = [0] * 5, [0] * 5
    for p in pages:
        for r, l in zip(ranks(len(p)), p):
            f = min(int(5 * r), 4)
            for w in l:
                all_[f] += sum(c in 'ktpf' for c in w)
                hit[f] += sum(c in 'pf' for c in w)
    return [h / a for h, a in zip(hit, all_)]


def open_shares(raw):
    hit, all_ = [0, 0], [0, 0]
    for lines in raw.values():
        if len(lines) < 8:
            continue
        for words, start, at, _ in lines:
            i = 0 if (start or at) else 1
            for w in words:
                all_[i] += sum(c in 'ktpf' for c in w)
                hit[i] += sum(c in 'pf' for c in w)
    return [h / a for h, a in zip(hit, all_)]


def main():
    data, target = pathlib.Path(sys.argv[1]).expanduser(), pathlib.Path(sys.argv[2])
    table = json.loads((ROOT / 'results/t442/t442b_tables.json').read_text())['GC']
    out = {}
    for name, fname, tab in (('GC2a', 'GC2a-n.txt', table), ('IT2a', 'IT2a-n.txt', None)):
        raw = load(data / 'ivtff' / fname, tab)
        pages, dropped = build(raw)
        kept, _ = build(raw, drop=False)
        pairs, own = twins(pages), twins(kept)
        at_only = sum(1 for l in raw.values() for _, start, at, _ in l if at and not start)
        res = {'pages': len(pages), 'lines': sum(map(len, pages)), 'dropped': dropped,
               'pages_kept': len(kept), 'lines_kept': sum(map(len, kept)),
               'at_without_start': at_only, 'pair_list': pairs,
               'main': score(pages, pairs, sweep=True),
               'kept_own': score(kept, own), 'kept_same': score(kept, pairs),
               'control': {k: control(pages, pairs[k], name, k) for k in PAIRS}}
        res['call'] = call([res['main'][k]['result'] if res['control'][k]['gate'] == 'passes'
                            and len(pairs[k]) >= 5 else None for k in PAIRS])
        if name == 'GC2a':
            alts = {'only_start': build(raw, opening='start'), 'top': build(raw, opening='top'),
                    'after8': build(raw, after=True),
                    'bang': build(load(data / 'ivtff' / fname, tab, keep_bang=True))}
            res['readings'] = {}
            for key, (pg, _) in alts.items():
                r = score(pg, pairs, sweep=key == 'only_start')
                res['readings'][key] = {'pages': len(pg), 'main': r,
                                        'call': call([r[k]['result'] for k in PAIRS])}
            res['shares_kept'] = shares(kept)
            res['shares_dropped'] = shares(pages)
            res['shares_open_other'] = open_shares(raw)
            every = twins([[l[0] for l in lines] for lines in raw.values()])
            res['twins_all_pages'] = {k: len(v) for k, v in every.items()}
        out[name] = res
        print(name, 'done', flush=True)
    target.write_text(json.dumps(out, indent=1) + '\n')


main()
