"""T1331: independent recount of the opening-pair share by place in the paragraph.

Standard library only. Usage:
  python3 -I -B t1331_recount.py DATA_IVTFF_DIR OUTDIR READING STAGE
READING is ZL3b or IT2a. STAGE is blind or convention (CONV_BY_STAGE below).
Order of work: controls, then the gate (inventories only), then the score.
"""
import sys
import re
import random
import statistics
import itertools
from collections import defaultdict
from operator import add

CLASSES = ['q', 'ch', 'sh', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f', 'other']
CI = {c: i for i, c in enumerate(CLASSES)}
NC = len(CLASSES)
PAIRS = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]
PAIRIDX = [(CI[a], CI[b]) for a, b in PAIRS]
MATCH = [0] * (NC * NC)
for _a, _b in PAIRIDX:
    MATCH[_a * NC + _b] = 1
POS = ['1→2', '2→3', 'Middle', 'Last']
SCOPES = ['AB', 'A', 'B']
NULL_DRAWS = 10000
BOOT_DRAWS = 2000
BOOT_SETS = 20
BOOT_SEED0 = 13310
NULL_SEED = 1331
CUT_BOOT = 200

CONV_BY_STAGE = {
    'blind': dict(
        para='markers',      # <%> and <$> text markers, plus @ and * loci, limit a paragraph
        ltypes=('P',),       # locus types counted
        alt=0,               # [a:b] takes a
        lang_ok=('A', 'B'),
    ),
}
CONV_BY_STAGE['convention'] = dict(CONV_BY_STAGE['blind'], para='code')


def fmt5(x):
    return '%.5f' % x


def split_colon(inner):
    d = 0
    for i, c in enumerate(inner):
        if c in '{[':
            d += 1
        elif c in '}]':
            d -= 1
        elif c == ':' and d == 0:
            return inner[:i], inner[i + 1:]
    return inner, ''


def resolve(t, pick):
    out = []
    i = 0
    while i < len(t):
        c = t[i]
        if c == '[':
            d = 0
            k = i
            while k < len(t):
                if t[k] == '[':
                    d += 1
                elif t[k] == ']':
                    d -= 1
                    if d == 0:
                        break
                k += 1
            inner = t[i + 1:k]
            out.append(resolve(split_colon(inner)[pick], pick))
            i = k + 1
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def first_word(text, conv):
    t = re.sub(r'<![^>]*>', '', text)
    t = t.replace('<%>', '').replace('<$>', '').replace('<->', '').replace('<~>', '')
    t = resolve(t, conv['alt'])
    t = t.replace('{', '').replace('}', '')
    t = re.sub(r'@\d+;', '@', t)
    t = t.replace("'", '').replace(',', '')
    t = t.strip().lstrip('.')
    return t.split('.')[0] if t else ''


def opener(word):
    if word[:3] in ('cth', 'ckh', 'cph', 'cfh'):
        return word[1]
    if word[:2] in ('ch', 'sh'):
        return word[:2]
    if word[:1] in ('q', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f'):
        return word[:1]
    return 'other'


LOC = re.compile(r'^<([^.>]+)\.([^,>]+),([@+*=&])(\w+)>\s*(.*)$')
HDR = re.compile(r'^<([^.>]+)>\s+<!(.*)>\s*$')


GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def read_pages_code(path, conv):
    """Convention read from the reviewed loader: only [a-z]+ words count, a line with none is
    dropped, <-> and commas split words, only <%> or an @ locus (or a page change) opens a paragraph."""
    lang, hdr, rows = {}, {}, []
    with open(path, encoding='utf-8') as fh:
        for ln, raw in enumerate(fh, 1):
            h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
            if h:
                lang[h[1]] = h[2]
            h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
            if h:
                hdr[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
            m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
            if not m:
                continue
            t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
            start = '<%>' in t or m[3] == '@'
            t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
            words = [x for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
            if words:
                rows.append((lang.get(m[1]), m[1], opener(GLYPH.findall(words[0])[0]), start, ln))
    pages = {}
    order = []
    for lg in 'AB':
        cur = None
        for l, page, cls, start, ln in rows:
            if l != lg:
                continue
            if start or cur is None or cur[0] != page:
                cur = (page, [])
                pg = pages.setdefault(page, dict(page=page, lang=lg, sect=hdr.get(page, {}).get('I') or '?',
                                                 paras=[], lines=[]))
                if page not in order:
                    order.append(page)
                pg['paras'].append(cur[1])
            cur[1].append((ln, cls))
    return [pages[p] for p in order]


def read_pages(path, conv):
    if conv['para'] == 'code':
        return read_pages_code(path, conv)
    pages = []
    cur = None
    with open(path, encoding='utf-8', errors='replace') as fh:
        for ln, raw in enumerate(fh, 1):
            raw = raw.rstrip('\n')
            if raw.startswith('#'):
                continue
            m = HDR.match(raw)
            if m:
                hd = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
                cur = dict(page=m.group(1), lang=hd.get('L', '?'), sect=hd.get('I', '?'), lines=[])
                pages.append(cur)
                continue
            m = LOC.match(raw)
            if m and cur is not None:
                _, _, mark, ltype, text = m.groups()
                if any(ltype.startswith(p) for p in conv['ltypes']):
                    cur['lines'].append((ln, mark, ltype, text))
    for pg in pages:
        paras = []
        cur_p = []
        for ln, mark, ltype, text in pg['lines']:
            starts = '<%>' in text or mark in '@*'
            if starts and cur_p:
                paras.append(cur_p)
                cur_p = []
            cur_p.append((ln, opener(first_word(text, conv))))
            if '<$>' in text:
                paras.append(cur_p)
                cur_p = []
        if cur_p:
            paras.append(cur_p)
        pg['paras'] = paras
    return pages


def role_edges(n):
    """(k, position) for each edge k above k+1 of an n-line paragraph."""
    out = []
    for k in range(1, n):
        if k == 1:
            p = '1→2'
        elif k == 2 and n >= 3:
            p = '2→3'
        elif k == n - 1 and n >= 4:
            p = 'Last'
        else:
            p = 'Middle'
        out.append((k, p))
    return out


def page_edges(pg):
    res = {p: [] for p in POS}
    for para in pg['paras']:
        for k, p in role_edges(len(para)):
            u, l = para[k - 1], para[k]
            res[p].append((CI[u[1]], CI[l[1]], u[0], l[0]))
    return res


class Data:
    def __init__(self, pages, conv):
        self.pages = [pg for pg in pages if pg['paras'] and pg['lang'] in conv['lang_ok']]
        self.dropped_pages = [pg for pg in pages if pg['paras'] and pg['lang'] not in conv['lang_ok']]
        self.edges = [page_edges(pg) for pg in self.pages]
        self.pools = {}
        for pg in self.pages:
            for p in POS:
                self.pools.setdefault((p, pg['lang'], pg['sect']), len(self.pools))
        self.poolkeys = sorted(self.pools, key=lambda k: self.pools[k])
        self.UXS = sorted(set(a for a, _ in PAIRIDX))
        self.LYS = sorted(set(b for _, b in PAIRIDX))
        self.nu = len(self.UXS)
        self.width = 2 + self.nu + len(self.LYS)
        self.pairpos = [(self.UXS.index(a), self.LYS.index(b)) for a, b in PAIRIDX]
        self.page_entries = []
        for pg, ed in zip(self.pages, self.edges):
            ent = []
            for p in POS:
                es = ed[p]
                if not es:
                    continue
                vec = [0] * self.width
                vec[0] = len(es)
                for u, l, _, _ in es:
                    vec[1] += MATCH[u * NC + l]
                    if u in self.UXS:
                        vec[2 + self.UXS.index(u)] += 1
                    if l in self.LYS:
                        vec[2 + self.nu + self.LYS.index(l)] += 1
                ent.append((self.pools[(p, pg['lang'], pg['sect'])], vec))
            self.page_entries.append(ent)

    def pool_E(self, tot):
        n = tot[0]
        if n == 0:
            return 0.0
        s = 0
        for a, b in self.pairpos:
            s += tot[2 + a] * tot[2 + self.nu + b]
        return s / n

    def scope_pools(self, scope):
        out = {p: [] for p in POS}
        for (p, lang, sect), i in self.pools.items():
            if scope == 'AB' or scope == lang:
                out[p].append(i)
        return out

    def totals(self, mult):
        tot = [[0] * self.width for _ in self.poolkeys]
        for pi, m in mult.items():
            for pool, vec in self.page_entries[pi]:
                tot[pool] = [a + m * b for a, b in zip(tot[pool], vec)]
        return tot

    def stat(self, tot, scope):
        sp = self.scope_pools(scope)
        res = {}
        for p in POS:
            res[p] = (sum(tot[i][0] for i in sp[p]), sum(tot[i][1] for i in sp[p]),
                      sum(self.pool_E(tot[i]) for i in sp[p]))
        return res

    def scope_page_idx(self, scope):
        return [i for i, pg in enumerate(self.pages) if scope == 'AB' or pg['lang'] == scope]


def exact_full(data, scope):
    res = {}
    for p in POS:
        pools = {}
        for pg, ed in zip(data.pages, data.edges):
            if scope != 'AB' and pg['lang'] != scope:
                continue
            d = pools.setdefault((pg['lang'], pg['sect']),
                                 dict(U=[0] * NC, L=[0] * NC, N=0, Op=[0] * len(PAIRS)))
            for u, l, _, _ in ed[p]:
                d['U'][u] += 1
                d['L'][l] += 1
                d['N'] += 1
                for j, (a, b) in enumerate(PAIRIDX):
                    if u == a and l == b:
                        d['Op'][j] += 1
        N = sum(d['N'] for d in pools.values())
        Op = [sum(d['Op'][j] for d in pools.values()) for j in range(len(PAIRS))]
        Ep = [sum(d['U'][a] * d['L'][b] / d['N'] for d in pools.values() if d['N']) for a, b in PAIRIDX]
        res[p] = dict(N=N, O=sum(Op), E=sum(Ep), Op=Op, Ep=Ep)
    return res


def pct(sv, q):
    x = q * (len(sv) - 1)
    lo = int(x)
    hi = min(lo + 1, len(sv) - 1)
    return sv[lo] + (x - lo) * (sv[hi] - sv[lo])


def bootstrap(data, scope, seed):
    idx = data.scope_page_idx(scope)
    rng = random.Random(seed)
    vals = {p: [] for p in POS}
    undefined = {p: 0 for p in POS}
    P = len(idx)
    for _ in range(BOOT_DRAWS):
        mult = defaultdict(int)
        for _ in range(P):
            mult[idx[rng.randrange(P)]] += 1
        st = data.stat(data.totals(mult), scope)
        for p in POS:
            N, O, E = st[p]
            if E > 0:
                vals[p].append(O / E)
            else:
                undefined[p] += 1
    return {p: (pct(sorted(vals[p]), 0.025), pct(sorted(vals[p]), 0.975), undefined[p]) for p in POS}


def null_inventory(data, scope, p):
    pools = {}
    for pg, ed in zip(data.pages, data.edges):
        if scope != 'AB' and pg['lang'] != scope:
            continue
        d = pools.setdefault((pg['lang'], pg['sect']), ([], []))
        for u, l, _, _ in ed[p]:
            d[0].append(u * NC)
            d[1].append(l)
    return [pools[k] for k in sorted(pools)]


def pool_count(pools):
    return sum(sum(map(MATCH.__getitem__, map(add, ub, lw))) for ub, lw in pools)


def exchange_count(pools, rng):
    for _, lw in pools:
        rng.shuffle(lw)
    return pool_count(pools)


def exact_E_from_pools(pools):
    s = 0.0
    for ub, lw in pools:
        cu = defaultdict(int)
        cl = defaultdict(int)
        for u in ub:
            cu[u // NC] += 1
        for l in lw:
            cl[l] += 1
        s += sum(cu[a] * cl[b] for a, b in PAIRIDX) / len(ub)
    return s


def bisect_left(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def cut_of(ns):
    n = len(ns)
    for c in range(0, ns[-1] + 2):
        if (1 + n - bisect_left(ns, c)) / (n + 1) < 0.05:
            return c
    return ns[-1] + 1


def plant(pools, target, rng, limit=3000000):
    cnt = pool_count(pools)
    cum = []
    s = 0
    for ub, _ in pools:
        s += len(ub)
        cum.append(s)
    att = 0
    while cnt < target and att < limit:
        att += 1
        pi = bisect_left(cum, rng.randrange(s) + 1)
        ub, lw = pools[pi]
        n = len(ub)
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            continue
        gain = (MATCH[ub[i] + lw[j]] + MATCH[ub[j] + lw[i]]
                - MATCH[ub[i] + lw[i]] - MATCH[ub[j] + lw[j]])
        if 0 < gain <= target - cnt:
            lw[i], lw[j] = lw[j], lw[i]
            cnt += gain
    return cnt


def null_draws(pools, seed):
    rng = random.Random(seed)
    return rng, [exchange_count(pools, rng) for _ in range(NULL_DRAWS)]


def gate(data, scope, p, seed=NULL_SEED):
    pools = null_inventory(data, scope, p)
    E = exact_E_from_pools(pools)
    rng, null = null_draws(pools, seed)
    ns = sorted(null)
    cut = cut_of(ns)
    brng = random.Random(seed + 1)
    se_cut = statistics.stdev([cut_of(sorted(brng.choices(null, k=NULL_DRAWS))) for _ in range(CUT_BOOT)])
    target = round(1.37 * E)
    reached = hits = false = 0
    for _ in range(20):
        if exchange_count(pools, rng) >= cut:
            false += 1
        c = plant(pools, target, rng)
        if c == target:
            reached += 1
            if c >= cut:
                hits += 1
    return dict(edges=sum(len(ub) for ub, _ in pools), E=E, mean=sum(null) / NULL_DRAWS,
                sd=statistics.pstdev(null), target=target, cut=cut, se_cut=se_cut,
                margin=target - cut, reached=reached, false=false, hits=hits, testable=hits >= 16)


def null_p(data, scope, p, count, seed=NULL_SEED):
    pools = null_inventory(data, scope, p)
    _, null = null_draws(pools, seed)
    ns = sorted(null)
    return (1 + len(ns) - bisect_left(ns, count)) / (len(ns) + 1)


def controls(data):
    conv = CONV_BY_STAGE['blind']
    lines = ['# Controls', '']
    ok = True
    fx = [('qokeedy.chol', 'q'), ('chedy.qol', 'ch'), ('shol.qo', 'sh'), ('cthol.x', 't'),
          ('ckhy.x', 'k'), ('cphy.x', 'p'), ('cfhy.x', 'f'), ('okal.x', 'o'), ('daiin.x', 'd'),
          ('ykal.x', 'y'), ('sol.x', 's'), ('tol.x', 't'), ('kal.x', 'k'), ('pol.x', 'p'),
          ('fol.x', 'f'), ('lol.x', 'other'), ('cs.x', 'other'), ('?ol.x', 'other'),
          ('<%>[cth:oto]res.y', 't'), ('<!note>sho.y', 'sh'), ("<%>q'o.y", 'q'),
          ('{ch}ol.y', 'ch'), ('[k:t]ol.y', 'k'), ('<%>[{cth}:@194;]y.z', 't'),
          ('@209;ol.y', 'other'), ('<%>ol<->ol.y', 'o'), (',d,ol.y', 'd')]
    bad = [(t, e, opener(first_word(t, conv))) for t, e in fx if opener(first_word(t, conv)) != e]
    lines += ['C1 opener fixture: %d cases, %d wrong %s' % (len(fx), len(bad), bad), '']
    ok &= not bad
    good = {}
    for n in range(1, 9):
        c = defaultdict(int)
        for _, p in role_edges(n):
            c[p] += 1
        want = {'1→2': int(n >= 2), '2→3': int(n >= 3), 'Last': int(n >= 4), 'Middle': max(0, n - 4)}
        good[n] = want == {p: c[p] for p in POS}
    lines += ['C2 role fixture, lengths 1 to 8: %s' % ('pass' if all(good.values()) else 'FAIL %s' % good), '']
    ok &= all(good.values())
    U = [CI[x] for x in ('y', 'o', 'q', 's', 'd', 'y', 'q')]
    L = [CI[x] for x in ('o', 'd', 'q', 'ch', 'q', 'sh', 'o')]
    tot = cnt = 0
    for perm in itertools.permutations(range(len(L))):
        tot += sum(MATCH[U[i] * NC + L[perm[i]]] for i in range(len(L)))
        cnt += 1
    cu = defaultdict(int)
    cl = defaultdict(int)
    for u in U:
        cu[u] += 1
    for l in L:
        cl[l] += 1
    exact = sum(cu[a] * cl[b] for a, b in PAIRIDX) / len(U)
    c3 = abs(exact - tot / cnt) < 1e-9
    lines += ['C3 exact E %.9f, mean over %d permutations %.9f: %s' % (exact, cnt, tot / cnt, 'pass' if c3 else 'FAIL'), '']
    ok &= c3
    rng = random.Random(4)
    idx = data.scope_page_idx('AB')
    mult = defaultdict(int)
    for _ in range(len(idx)):
        mult[idx[rng.randrange(len(idx))]] += 1
    t1 = data.totals(mult)
    t2 = [[0] * data.width for _ in data.poolkeys]
    for pi, m in mult.items():
        for _ in range(m):
            for pool, vec in data.page_entries[pi]:
                t2[pool] = [a + b for a, b in zip(t2[pool], vec)]
    c4 = t1 == t2
    lines += ['C4 page multiplicity against literal duplication, one draw of %d pages: %s' % (len(idx), 'pass' if c4 else 'FAIL'), '']
    ok &= c4
    pools = null_inventory(data, 'AB', '1→2')
    E = exact_E_from_pools(pools)
    rng, null = null_draws(pools, NULL_SEED)
    cut = cut_of(sorted(null))
    target = round(2.0 * E)
    det = reached = 0
    for _ in range(20):
        exchange_count(pools, rng)
        c = plant(pools, target, rng)
        if c == target:
            reached += 1
            det += c >= cut
    c5 = reached == 20 and det >= 19
    lines += ['C5 plant 2.0 x E at 1→2: E %.5f, cut %d, target %d, reached %d/20, detected %d/20: %s'
              % (E, cut, target, reached, det, 'pass' if c5 else 'FAIL'), '']
    ok &= c5
    import tempfile
    toy = ['<f1r>  <! $I=H $L=A>',
           '<f1r.1,@P0>  <%>?ol.daiin.x', '<f1r.2,+P0>  ?.?', "<f1r.3,+P0>  c'y.chol<$>",
           '<f1r.4,*P0>  qo.x', '<f1r.5,+P0>  sh<->ol.y', '<f1r.6,+P0>  [k:t]ol.z', '<f1r.7,@L0>  zz',
           '<f2r>  <! $I=H $L=A>', '<f2r.1,+P0>  cthol', '<f2r.2,+P0>  ,d,ol<$>']
    with tempfile.TemporaryDirectory() as tmp:
        fn = tmp + '/toy.txt'
        with open(fn, 'w') as fh:
            fh.write('\n'.join(toy) + '\n')
        pg = read_pages_code(fn, CONV_BY_STAGE['convention'])
    got = [[c for _, c in pa] for p in pg for pa in p['paras']]
    want = [['d', 'ch', 'q', 'sh', 'k'], ['t', 'd']]
    c6 = got == want
    lines += ['C6 reviewed-convention parser on a toy file: got %s, want %s: %s' % (got, want, 'pass' if c6 else 'FAIL'), '']
    ok &= c6
    lines.append('Controls: %s' % ('all pass' if ok else 'FAILED, no manuscript score reported'))
    return ok, lines


def main():
    datadir, outdir, reading, stage = sys.argv[1:5]
    conv = CONV_BY_STAGE[stage]
    data = Data(read_pages('%s/%s-n.txt' % (datadir, reading), conv), conv)
    ok, cl = controls(data)
    with open('%s/%s_controls.md' % (outdir, reading), 'w') as fh:
        fh.write('\n'.join(cl) + '\n')
    if not ok:
        print('controls failed')
        return 1
    g = {(sc, p): gate(data, sc, p) for sc in SCOPES for p in POS}
    gl = ['# Gate on exchanged lower openers (%s, %s)' % (reading, stage), '',
          '| Reading | Scope | Position | Edges | Exact-E | Mean | SD | Target | Cut | Cut-SE | Margin | Reached | False | Hits | Testable |',
          '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for sc in SCOPES:
        for p in POS:
            x = g[(sc, p)]
            gl.append('| %s | %s | %s | %d | %s | %s | %s | %d | %d | %.3f | %+d | %d | %d | %d | %s |' % (
                reading, sc, p, x['edges'], fmt5(x['E']), fmt5(x['mean']), fmt5(x['sd']), x['target'],
                x['cut'], x['se_cut'], x['margin'], x['reached'], x['false'], x['hits'],
                'yes' if x['testable'] else 'no'))
    with open('%s/%s_gate.md' % (outdir, reading), 'w') as fh:
        fh.write('\n'.join(gl) + '\n')
    ex = {sc: exact_full(data, sc) for sc in SCOPES}
    boots = {sc: [bootstrap(data, sc, BOOT_SEED0 + k) for k in range(BOOT_SETS)] for sc in SCOPES}
    tl = ['# Opening pairs by paragraph position (%s, %s)' % (reading, stage), '',
          '| Reading | Scope | Position | Testable | Edges | O | E | O/E | Low | High | Low-SE | High-SE | Undefined-draws | Upper-p | Upper-p-SE | Observed-share | Expected-share |',
          '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for sc in SCOPES:
        for p in POS:
            e = ex[sc][p]
            lo = [b[p][0] for b in boots[sc]]
            hi = [b[p][1] for b in boots[sc]]
            pu = null_p(data, sc, p, e['O'])
            tl.append('| %s | %s | %s | %s | %d | %d | %s | %s | %s | %s | %s | %s | %d | %s | %s | %.3f%% | %.3f%% |' % (
                reading, sc, p, ('yes' if g[(sc, p)]['testable'] else 'no') if sc == 'AB' else 'beside',
                e['N'], e['O'], fmt5(e['E']), fmt5(e['O'] / e['E']), fmt5(lo[0]), fmt5(hi[0]),
                fmt5(statistics.stdev(lo)), fmt5(statistics.stdev(hi)), boots[sc][0][p][2], fmt5(pu),
                fmt5((pu * (1 - pu) / NULL_DRAWS) ** 0.5), 100 * e['O'] / e['N'], 100 * e['E'] / e['N']))
    tl += ['', '## Individual pairs', '',
           '| Reading | Scope | Position | Pair | O | E | O/E | Observed-share | Expected-share |',
           '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for sc in SCOPES:
        for p in POS:
            e = ex[sc][p]
            for j, (a, b) in enumerate(PAIRS):
                oe = e['Op'][j] / e['Ep'][j] if e['Ep'][j] else float('nan')
                tl.append('| %s | %s | %s | %s→%s | %d | %s | %s | %.3f%% | %.3f%% |' % (
                    reading, sc, p, a, b, e['Op'][j], fmt5(e['Ep'][j]), fmt5(oe),
                    100 * e['Op'][j] / e['N'], 100 * e['Ep'][j] / e['N']))
    lens = defaultdict(int)
    for pg in data.pages:
        for pa in pg['paras']:
            lens[len(pa)] += 1
    tl += ['', '## Pages and paragraphs', '',
           'Pages used: %d. Pages with paragraphs dropped for language: %d %s.' % (
               len(data.pages), len(data.dropped_pages), [pg['page'] for pg in data.dropped_pages][:20]),
           'Paragraphs: %d. Lines by paragraph length: %s.' % (sum(lens.values()), sorted(lens.items())[:12])]
    with open('%s/%s_tables.md' % (outdir, reading), 'w') as fh:
        fh.write('\n'.join(tl) + '\n')
    print('done', reading, stage)
    return 0


if __name__ == '__main__':
    sys.exit(main())
