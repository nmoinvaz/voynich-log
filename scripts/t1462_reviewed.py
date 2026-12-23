"""T1462: the recount under the reviewed code's conventions, written separately from that code.
Usage: t1462_reviewed.py DL OUT.json [replay]
replay reuses the reviewed code's seeds and random call order; otherwise the streams are independent."""
import json, math, random, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

DS = (-3, -2, 0, 2, 3)
BENCH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
CODE = {'cth': 'T', 'ckh': 'K', 'cph': 'P', 'cfh': 'F', 'ch': 'C', 'sh': 'S'}
NE, NA, NC, RUNS = 1000, 400, 100, 10


def load(path):
    lang, out = {}, []
    for raw in path.read_text(encoding='utf-8').splitlines():
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[3]).replace('<->', '.|.')
        start, end = '<%>' in t or m[2] == '@', '<$>' in t
        t = re.sub(r'<[^>]*>', '', t).replace('{', '').replace('}', '').replace(',', '.')
        words, gapped, pending = [], False, False
        for x in t.split('.'):
            if x == '|':
                pending = True
            elif re.fullmatch('[a-z]+', x):
                gapped |= pending and bool(words)
                words.append(''.join(CODE.get(u, u) for u in BENCH.findall(x)))
                pending = False
        if words:
            out.append(dict(L=lang[m[1]], page=m[1], w=words, ok=not gapped, start=start, end=end))
    return out


def same_para(L, i, j):
    return (all(L[k]['page'] == L[j]['page'] for k in range(i, j + 1)) and
            not any(L[k]['start'] for k in range(i + 1, j + 1)) and not any(L[k]['end'] for k in range(i, j)))


def adjacent(L, i):
    return same_para(L, i - 1, i) and L[i - 1]['ok'] and L[i]['ok']


def starts(words):
    out, x = [], 0
    for w in words:
        out.append(x)
        x += len(w) + 1
    return out, x - 1


def covering(off, at):
    return max(k for k in range(len(off)) if off[k] <= at)


def pairs(upper, lower, parity):
    """(stratum, upper line, covering index, lower word) for each middle word of the lower line."""
    ou = starts(upper['w'])[0]
    ol, length = starts(lower['w'])
    for k in range(1, len(lower['w']) - 1):
        at = ol[k] + len(lower['w'][k]) - 1
        yield ((lower['page'], min(4, 5 * at // max(length, 1)), parity), upper['w'], covering(ou, at), lower['w'][k])


def collect(L, rng):
    out = defaultdict(list)
    by_page = defaultdict(list)
    for i, l in enumerate(L):
        if l['ok']:
            by_page[l['page']].append(i)
    def middle(upper, lower, parity):
        return [(s, u[j], w) for s, u, j, w in pairs(upper, lower, parity) if 0 < j < len(u) - 1]
    for i in range(1, len(L)):
        if not adjacent(L, i):
            continue
        out['above'] += middle(L[i - 1], L[i], i % 2)
        if i >= 2 and same_para(L, i - 2, i) and L[i - 2]['ok']:
            out['two_up'] += middle(L[i - 2], L[i], (i // 2) % 2)
        far = [j for j in by_page[L[i]['page']] if abs(j - i) > 2 and j % 2 != i % 2]
        if far:
            out['other'] += middle(L[rng.choice(far)], L[i], i % 2)
    return out


def mean(v):
    return sum(v) / len(v)


def psd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / len(v))


def strata(keys):
    g = defaultdict(list)
    for x, k in enumerate(keys):
        g[k].append(x)
    return list(g.values())


def permute(words, groups, rng):
    out = words[:]
    for g in groups:
        v = [words[x] for x in g]
        rng.shuffle(v)
        for x, w in zip(g, v):
            out[x] = w
    return out


def oe(P, nperm, rng, f):
    upper, words, groups = [p[1] for p in P], [p[2] for p in P], strata([p[0] for p in P])

    def rate(ws):
        n = hit = 0
        for u, w in zip(upper, ws):
            if u != w and u[0] != w[0]:
                n += 1
                hit += f(u) == f(w)
        return hit / n, n

    obs, n = rate(words)
    null = [rate(permute(words, groups, rng))[0] for _ in range(nperm)]
    m, s = mean(null), psd(null)
    ratio, z = obs / m, (obs - m) / s
    return dict(n=n, oe=ratio, z=z, se_oe=ratio * s / (m * math.sqrt(nperm)), se_z=math.sqrt((1 + z * z / 2) / nperm))


def e_row(P, nperm, rng):
    a = oe(P, nperm, rng, lambda w: w[-1])
    b = oe(P, nperm, rng, len)
    return dict(pairs=a['n'], oe=a['oe'], z=a['z'], se_oe=a['se_oe'], se_z=a['se_z'], se_pairs=0.0,
                loe=b['oe'], lz=b['z'], se_loe=b['se_oe'], se_lz=b['se_z'])


def widen(row, reps):
    """Add the spread over redraws of the plant to the permutation SE."""
    for f in ('pairs', 'oe', 'z', 'loe', 'lz'):
        row['se_' + f] = math.hypot(row['se_' + f], psd([r[f] for r in reps]))


def bible(dl, name):
    text = (dl / 'bible' / f'{name}.xml').read_text(encoding='utf-8')
    out = []
    swap = {'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", text, re.S):
        for w in re.findall(r'[^\W\d_]+', seg.lower()):
            w = ''.join(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c) != 'Mn')
            w = ''.join(swap.get(c, c) for c in w)
            w = ''.join(c for c in w if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
            if w:
                out.append(w)
    return out


def pour(L, words):
    it = iter(words)
    return [dict(l, w=[next(it) for _ in l['w']]) for l in L]


def plant_latin(P, types, rng):
    by_end = defaultdict(list)
    for w in types:
        by_end[w[-1]].append(w)
    return [(s, u, rng.choice(by_end[u[-1]]) if rng.random() < 0.02 and by_end[u[-1]] else w) for s, u, w in P]


def t418e(dl, texts, replay, out):
    lat, ger = bible(dl, 'Latin'), bible(dl, 'German')
    types = sorted(set(lat))
    main_rng = random.Random(4185 if replay else 'T1462 e')
    for lg in 'AB':
        L = [l for l in texts['ZL'] if l['L'] == lg]
        for name, words in (('Latin', lat), ('German', ger), ('plant', lat)):
            P = collect(pour(L, words), main_rng)['above']
            base = P
            if name == 'plant':
                P = plant_latin(P, types, random.Random(4186 if replay else f'T1462 plant {lg}'))
            row = e_row(P, NE, main_rng)
            if name == 'plant' and not replay:
                widen(row, [e_row(plant_latin(base, types, random.Random(f'T1462 p{r} {lg}')), 200,
                                  random.Random(r)) for r in range(20)])
            out[f'e|{name}|{lg}|above'] = row
    for t in ('ZL', 'IT2a'):
        for lg in 'AB':
            L = [l for l in texts[t] if l['L'] == lg]
            C = collect(L, main_rng)
            for rel in ('above', 'two_up', 'other'):
                row = e_row(C[rel], NE, main_rng)
                out[f'e|{t}|{lg}|{rel}'] = row


def near(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = sorted((a, b), key=len)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def build(L):
    """Lower words (stratum, word, page) and the upper word at each offset."""
    toks, ups = [], []
    for i in range(1, len(L)):
        if not adjacent(L, i):
            continue
        for s, u, j, w in pairs(L[i - 1], L[i], i % 2):
            row = {d: u[j + d] for d in DS if 0 < j + d < len(u) - 1}
            if 0 in row:
                toks.append((s, w, L[i]['page']))
                ups.append(row)
    return toks, ups


def flags(u, w):
    """1: T418e filter, 2: primary filter, 4: same first glyph, 8: same last, 16: same first."""
    c = 0
    if u != w and u[0] != w[0]:
        c |= 1
    if u != w and not near(u, w):
        c |= 2 if u[0] != w[0] else 4
    return c | (8 if u[-1] == w[-1] else 0) | (16 if u[0] == w[0] else 0)


def lor(j):
    a, b, c, d = (x + 0.5 for x in j)
    return math.log(a * d / (b * c))


FAMILY = {'F1': 2, 'F0': 1, 'F2': 4}


def evaluate(toks, ups, rng, nperm, halves, half_of):
    """halves: name -> set of half numbers. Returns name -> (observed, nulls) of (rates, n, lor)."""
    groups = strata([t[0] for t in toks])
    where = {x: (g, j) for g, idx in enumerate(groups) for j, x in enumerate(idx)}
    cache = {}
    table = []
    for x, row in enumerate(ups):
        g, _ = where[x]
        table.append({d: [cache.get((u, toks[y][1])) or cache.setdefault((u, toks[y][1]), flags(u, toks[y][1]) or 32)
                          for y in groups[g]] for d, u in row.items()})
    hx = [half_of(t[2]) for t in toks]

    def tally(perm):
        cnt = {(h, d): [0] * 6 for h in (1, 2) for d in DS}
        joint = {1: [0] * 4, 2: [0] * 4}
        for x, cd in enumerate(table):
            g, j = where[x]
            jj = perm[g][j] if perm else j
            h = hx[x]
            for d, v in cd.items():
                c = v[jj]
                r = cnt[h, d]
                last = c >> 3 & 1
                if c & 2:
                    r[0] += 1
                    r[1] += last
                elif c & 4:
                    r[4] += 1
                    r[5] += last
                if c & 1:
                    r[2] += 1
                    r[3] += last
                if d == 0 and c & 6:
                    joint[h][2 * (c >> 4 & 1) + last] += 1
        res = {}
        for name, hs in halves.items():
            tot = {d: [sum(cnt[h, d][k] for h in hs) for k in range(6)] for d in DS}
            res[name] = ({(f, d): tot[d][2 * k + 1] / tot[d][2 * k] for d in DS for f, k in (('F1', 0), ('F0', 1), ('F2', 2))},
                         {(f, d): tot[d][2 * k] for d in DS for f, k in (('F1', 0), ('F0', 1), ('F2', 2))},
                         lor([sum(joint[h][k] for h in hs) for k in range(4)]))
        return res

    obs = tally(None)
    nulls = []
    for _ in range(nperm):
        perm = []
        for idx in groups:
            p = list(range(len(idx)))
            rng.shuffle(p)
            perm.append(p)
        nulls.append(tally(perm))
    return {n: (obs[n], [x[n] for x in nulls]) for n in halves}


def measure(obs, null, fam):
    n = len(null)
    m = {d: mean([x[0][fam, d] for x in null]) for d in DS}
    ratio = {d: obs[0][fam, d] / m[d] for d in DS}
    others = [d for d in DS if d]
    pk = ratio[0] - mean([ratio[d] for d in others])
    npk = [x[0][fam, 0] / m[0] - mean([x[0][fam, d] / m[d] for d in others]) for x in null]
    infl = [-ratio[0] * (x[0][fam, 0] / m[0] - 1) + mean([ratio[d] * (x[0][fam, d] / m[d] - 1) for d in others])
            for x in null]
    z, z0 = pk / psd(npk), (ratio[0] - 1) / psd([x[0][fam, 0] / m[0] for x in null])
    return dict(n=obs[1][fam, 0], oe=ratio, peak=pk, zpeak=z, z0=z0,
                se_oe={d: ratio[d] * psd([x[0][fam, d] for x in null]) / (m[d] * math.sqrt(n)) for d in DS},
                se_peak=psd(infl) / math.sqrt(n), se_zpeak=math.sqrt((1 + z * z / 2) / n),
                se_z0=math.sqrt((1 + z0 * z0 / 2) / n))


def shuffle_mid(L, rng):
    pools = defaultdict(list)
    for l in L:
        pools[l['page']] += l['w'][1:-1]
    for v in pools.values():
        rng.shuffle(v)
    it = {p: iter(v) for p, v in pools.items()}
    return [dict(l, w=l['w'][:1] + [next(it[l['page']]) for _ in l['w'][1:-1]] + l['w'][-1:])
            if len(l['w']) > 2 else dict(l) for l in L]


def plant_echo(L, rng, q, mode):
    pool = defaultdict(list)
    for l in L:
        for w in l['w'][1:-1]:
            pool[l['page'], len(w), w[-1]].append(w)
    L = [dict(l) for l in L]
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not adjacent(L, i) or len(a['w']) < 3:
            continue
        oa, ob = starts(a['w'])[0], starts(b['w'])[0]
        words = b['w'][:]
        for k in range(1, len(words) - 1):
            if rng.random() >= q:
                continue
            c = covering(oa, ob[k] + len(words[k]) - 1)
            u = a['w'][c] if mode == 'glance' else a['w'][rng.randrange(1, len(a['w']) - 1)]
            if mode == 'glance' and not 0 < c < len(a['w']) - 1:
                continue
            cand = [w for w in pool[b['page'], len(words[k]), u[-1]] if w != u and w[0] != u[0] and not near(u, w)]
            if cand:
                words[k] = rng.choice(cand)
        b['w'] = words
    return L


def q_values(L):
    toks, ups = build(L)
    kept = [w[-1] == row[0][-1] for (_, w, _), row in zip(toks, ups) if flags(row[0], w) & 2]
    p0 = sum(kept) / len(kept)
    m = mean([len(L[i - 1]['w']) - 2 for i in range(1, len(L)) if adjacent(L, i)])
    glance = 0.05 * p0 / (1 - p0)
    return dict(negative=0.0, glance=glance, mix=glance * m)


def control_run(X, rng, nperm):
    obs, null = evaluate(*build(X), rng, nperm, dict(all={1}), lambda p: 1)['all']
    r = measure(obs, null, 'F1')
    return r['oe'][0] - 1, r['peak'], r['zpeak']


def t422a_controls(texts, replay, out):
    for lg in 'AB':
        L = [l for l in texts['ZL'] if l['L'] == lg]
        q = q_values(shuffle_mid(L, random.Random(4221 if replay else f'T1462 sh0 {lg}')))
        spread = [q_values(shuffle_mid(L, random.Random(f'T1462 q{r} {lg}'))) for r in range(50)]
        for kind, name in (('negative', 'negative'), ('glance', 'glance plant'), ('mix', 'line-mix plant')):
            got = []
            for k in range(RUNS):
                rng = random.Random(4221 + 97 * k + len(name) if replay else f'T1462 c {lg} {kind} {k}')
                X = shuffle_mid(L, rng)
                if kind != 'negative':
                    X = plant_echo(X, rng, q[kind], kind)
                got.append(control_run(X, rng, NC))
            oe0, pk = [g[0] for g in got], [g[1] for g in got]
            out[f'c|{kind}|{lg}'] = dict(
                q=q[kind], se_q=psd([s[kind] for s in spread]), oe0=mean(oe0), se_oe0=psd(oe0) / 3,
                peak=mean(pk), se_peak=psd(pk) / 3, positive=sum(g[1] >= 0.025 and g[2] >= 3 for g in got),
                at_least_one=sum(x >= 0 for x in oe0))


def notes(texts, out):
    """The report's added check: ten more A negative shuffles under three strata."""
    L = [l for l in texts['ZL'] if l['L'] == 'A']
    for name, cut in (('full', lambda s: s), ('page', lambda s: s[0]), ('page_parity', lambda s: (s[0], s[2]))):
        v = []
        for k in range(RUNS):
            rng = random.Random(f'T1462 n {name} {k}')
            toks, ups = build(shuffle_mid(L, rng))
            toks = [(cut(s), w, p) for s, w, p in toks]
            obs, null = evaluate(toks, ups, rng, NC, dict(all={1}), lambda p: 1)['all']
            v.append(measure(obs, null, 'F1')['oe'][0])
        out[f'n|{name}'] = dict(oe=mean(v), sd=psd(v) * math.sqrt(RUNS / (RUNS - 1)), se_oe=psd(v) / 3)


def quire_halves(dl, L):
    head = {}
    for raw in (dl / 'ivtff' / 'ZL3b-n.txt').read_text(encoding='utf-8').splitlines():
        h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if h:
            head[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2])).get('Q', '?')
    first = {}
    for l in L:
        q = head.get(l['page'], '?')
        first[q] = min(first.get(q, 999), int(re.match(r'f(\d+)', l['page'])[1]))
    return head, {q: i % 2 + 1 for i, q in enumerate(sorted(first, key=first.get))}


def t422a_voynich(dl, texts, replay, out):
    rng = random.Random(4221 if replay else 'T1462 a')
    qs = {lg: quire_halves(dl, [l for l in texts['ZL'] if l['L'] == lg]) for lg in 'AB'}
    out['halves'] = {lg: qs[lg][1] for lg in 'AB'}
    for t in ('ZL', 'IT2a'):
        for lg in 'AB':
            head, half = qs[lg]
            L = [l for l in texts[t] if l['L'] == lg]
            res = evaluate(*build(L), rng, NA, dict(all={1, 2}, h1={1}, h2={2}),
                           lambda p: half.get(head.get(p, '?'), 1))
            for h, (obs, null) in res.items():
                a, e, s = (measure(obs, null, f) for f in ('F1', 'F0', 'F2'))
                v = [x[2] for x in null]
                diff = obs[2] - mean(v)
                z = diff / psd(v)
                row = dict(n=a['n'], peak=a['peak'], zpeak=a['zpeak'], se_peak=a['se_peak'], se_zpeak=a['se_zpeak'],
                           eoe=e['oe'][0], se_eoe=e['se_oe'][0], ez=e['z0'], se_ez=e['se_z0'], sn=s['n'],
                           soe=s['oe'][0], se_soe=s['se_oe'][0], speak=s['peak'], se_speak=s['se_peak'],
                           szpeak=s['zpeak'], se_szpeak=s['se_zpeak'], dlor=diff, se_dlor=psd(v) / math.sqrt(NA),
                           zlor=z, se_zlor=math.sqrt((1 + z * z / 2) / NA))
                for d in DS:
                    row[f'oe{d}'], row[f'se_oe{d}'] = a['oe'][d], a['se_oe'][d]
                out[f'a|{t}|{lg}|{h}'] = row


def main():
    dl, dest = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    replay = 'replay' in sys.argv[3:]
    texts = {t: load(dl / 'ivtff' / f) for t, f in (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))}
    out = dict(config=dict(perms=NE, perms_a=NA, ctl_runs=RUNS, ctl_perms=NC, replay=replay))
    t418e(dl, texts, replay, out)
    print('t418e done', flush=True)
    t422a_controls(texts, replay, out)
    print('controls done', flush=True)
    t422a_voynich(dl, texts, replay, out)
    notes(texts, out)
    dest.write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')


main()
