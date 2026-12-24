"""Judged pass: T691 item 5 with the reviewed code's conventions for every step the report leaves open."""
import math, random, re, statistics, sys
from collections import Counter

ROOT = __file__.rsplit('/', 2)[0]
UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
SWAPS = [{'k': 't', 't': 'k', 'ch': 'sh', 'sh': 'ch'}, {'o': 'a', 'a': 'o', 'r': 'l', 'l': 'r'}]

def load(reading):
    hand, lang, rows = {}, {}, []
    for raw in open(f'{ROOT}/dl/ivtff/{reading}-n.txt', encoding='utf-8'):
        m = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if m:
            var = dict(re.findall(r'\$(\w)=(\w+)', m[2]))
            hand[m[1]], lang[m[1]] = var.get('H'), var.get('L')
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.')
        start = '<%>' in t or m[2] == '@'
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        words = [tuple(UNIT.findall(w)) for w in t.split('.') if re.fullmatch(r'[a-z]+', w)]
        if words and lang.get(m[1]) in ('A', 'B'):
            rows.append((lang[m[1]], m[1], words, start))
    return hand, lang, rows

def paragraphs(rows, language):
    out = []
    for lg, page, words, start in rows:
        if lg != language:
            continue
        if start or not out or out[-1][0] != page:
            out.append((page, []))
        out[-1][1].append(words)
    return out

def eligible(paras, minw=6):
    return [(pi, li) for pi, (_, ls) in enumerate(paras) for li, l in enumerate(ls) if li and len(l) >= minw]

def strata(paras, keys):
    out = {}
    for i, (pi, li) in enumerate(keys):
        page, ls = paras[pi]
        out.setdefault((page, li == len(ls) - 1), []).append(i)
    return list(out.values())

LOG = [0.0] + [n * math.log(n) for n in range(1, 60000)]

def key_z(paras, seed, draws=1000):
    """z of the information between a line's opening glyph and the glyphs of its words 3-5."""
    keys = eligible(paras)
    lines = [paras[pi][1][li] for pi, li in keys]
    opening = [l[0][0] for l in lines]
    top = [g for g, _ in Counter(opening).most_common(7)]
    cls = [top.index(g) if g in top else 7 for g in opening]
    ids = {}
    later = [[ids.setdefault(g, len(ids)) for w in l[2:5] for g in w] for l in lines]
    cols = Counter(g for x in later for g in x)
    n = sum(cols.values())
    fixed = LOG[n] - sum(LOG[c] for c in cols.values())
    groups = strata(paras, keys)

    def mi(labels):
        table = [[0] * len(ids) for _ in range(8)]
        for c, gs in zip(labels, later):
            r = table[c]
            for g in gs:
                r[g] += 1
        return (sum(LOG[x] for r in table for x in r) - sum(LOG[sum(r)] for r in table) + fixed) / n

    rng, obs, null = random.Random(seed), mi(cls), []
    for _ in range(draws):
        lab = cls[:]
        for g in groups:
            vals = [cls[i] for i in g]
            rng.shuffle(vals)
            for i, x in zip(g, vals):
                lab[i] = x
        null.append(mi(lab))
    return (obs - statistics.mean(null)) / statistics.pstdev(null)

def with_openings(paras, new):
    out = [(page, ls[:]) for page, ls in paras]
    for (pi, li), g in new:
        line = out[pi][1][li][:]
        line[0] = (g,) + line[0][1:]
        out[pi][1][li] = line
    return out

def fresh(paras, rng):
    keys = eligible(paras)
    new = []
    for g in strata(paras, keys):
        vals = [paras[keys[i][0]][1][keys[i][1]][0][0] for i in g]
        rng.shuffle(vals)
        new += [(keys[i], x) for i, x in zip(g, vals)]
    return with_openings(paras, new)

def plant(paras, rng):
    ranked = [g for g, _ in Counter(l[0][0] for _, ls in paras for l in ls[1:]).most_common()]
    swap = {ranked[1]: SWAPS[0], ranked[2]: SWAPS[1]}
    out = []
    for page, ls in paras:
        new = ls[:1]
        for line in ls[1:]:
            sw = swap.get(line[0][0])
            if rng.random() < .5 and sw:
                line = [line[0]] + [tuple(sw.get(g, g) for g in w) for w in line[1:]]
            new.append(line)
        out.append((page, new))
    return out

def gate(paras, tag, obs_seed):
    planted, unplanted = [], []
    for k in range(20):
        rng = random.Random(f'{tag}-{k}')
        f = fresh(paras, rng)
        p = plant(fresh(paras, rng), rng)
        unplanted.append(key_z(f, obs_seed))
        planted.append(key_z(p, obs_seed))
    return planted, unplanted

def show(planted, unplanted):
    s = sorted(round(x, 1) for x in planted)
    return (f'found {sum(x >= 3 for x in planted)} false {sum(x >= 3 for x in unplanted)} '
            f'range {s[0]} {s[-1]} median {s[10]}')

def main():
    for reading in ('ZL3b', 'IT2a'):
        hand, lang, rows = load(reading)
        for group in ('1', '2', '3', '5', 'A-1'):
            def inside(page):
                h = hand.get(page)
                if h is None:
                    return False
                return (lang.get(page) == 'A' and h != '1') if group == 'A-1' else h == group
            mine = [r for r in rows if inside(r[1])]
            paras = paragraphs(mine, 'A') + paragraphs(mine, 'B')
            used = len(eligible(paras))
            print(reading, group, 'lines', len(mine), 'used', used, flush=True)
            if used < 100:
                continue
            tag = f'{reading} {group}'
            print(tag, 'gate', show(*gate(paras, f'691-{reading}-5-{group}', 11)), flush=True)
            print(tag, 'owngate', show(*gate(paras, f'1720-{reading}-{group}', 1720)), flush=True)
            own = [key_z(paras, f'1720-{reading}-{group}-obs-{k}') for k in range(20)]
            print(tag, 'z %.6f ownmean %.4f s %.4f' % (key_z(paras, 11), statistics.mean(own), statistics.stdev(own)), flush=True)
        a, b = paragraphs(rows, 'A'), paragraphs(rows, 'B')
        za, zb = key_z(a, 11), key_z(b, 12)
        print(reading, 'pooled combined %.3f' % ((za + zb) / math.sqrt(2)), flush=True)
        print(reading, 'onelayout z %.3f used %d' % (key_z(a + b, 11), len(eligible(a + b))), flush=True)

main()
