import json, re, random, math, os
from fractions import Fraction
from collections import defaultdict

PAIRS = ('ch', 'o', 't')


def twins(pairs_json):
    d = json.load(open(pairs_json))['GC2a']['pairs']
    return {p: [(a, b) for a, b, *_ in d[p]] for p in PAIRS}


def load_pages(fn, gap='dot', order='drop', seps='.', enc='latin-1', table=None):
    """Yield (page, props, [word lists of kept lines])."""
    pages = {}
    order_ = []
    cur = None
    sepre = re.compile('[' + re.escape(seps) + ']')
    with open(fn, encoding=enc) as f:
        for raw in f:
            if raw.startswith('#'):
                continue
            raw = raw.rstrip('\n')
            m = re.match(r'<(f[^>.,\s]*)>\s*<!(.*)>', raw)
            if m:
                cur = m.group(1)
                props = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
                pages[cur] = {'props': props, 'lines': []}
                order_.append(cur)
                continue
            m = re.match(r'<(f[^>.,\s]*)\.(\d+),([^>]*)>\s*(.*)', raw)
            if not m:
                continue
            pg, ln, loc, txt = m.groups()
            if loc[0] not in '@+' or loc[1:2] != 'P':
                continue
            if gap == 'dot':
                txt = txt.replace('<->', '.').replace('<~>', '.')
            else:
                txt = txt.replace('<->', '').replace('<~>', '')
            txt = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', txt)
            txt = re.sub(r'<[^>]*>', '', txt)
            txt = re.sub(r'\{([^}]*)\}', r'\1', txt)
            w = [x for x in sepre.split(txt) if x]
            if table is not None:
                w = [(x, ''.join(table.get(u, '?') for u in re.findall(r'@\d{3};|.', x))) for x in w]
                w2 = [e.replace("'", '') for x, e in w
                      if '?' not in e and '?' not in re.sub(r'@\d{3};', '@', x)
                      and '!' not in re.sub(r'@\d{3};', '@', x)]
                w = [x for x, e in w]
            else:
                w2 = [x for x in w if '?' not in x and '!' not in x]
            n = len(w2) if order == 'drop' else len(w)
            if n >= 4:
                pages[pg]['lines'].append(w2)
    return order_, pages


def tokens(order_, pages, tw):
    """tw: {pair: [(A,B)...]}. Returns list of (page, pair, twin, isA, fifth)."""
    idx = {}
    for p in PAIRS:
        for t, (a, b) in enumerate(tw[p]):
            idx.setdefault(a, []).append((p, t, 1))
            idx.setdefault(b, []).append((p, t, 0))
    out = []
    for pg in order_:
        for w in pages[pg]['lines']:
            n = len(w)
            for i in range(1, n - 1):
                for (p, t, isA) in idx.get(w[i], ()):
                    out.append((pg, p, t, isA, 5 * i // (n - 1)))
    return out


def lang(props):
    return props.get('L', '?')


def build_strata(toks):
    """stratum key (lang placeholder added by caller) -> counts"""
    pass


class Data:
    """Tokens, strata, cells for one file."""

    def __init__(self, fn, tw, gap='dot', order='drop', seps='.', table=None, enc='latin-1'):
        self.order, self.pages = load_pages(fn, gap, order, seps, enc, table)
        self.tw = tw
        tk = tokens(self.order, self.pages, tw)
        self.tk = tk
        self.lang = {p: lang(self.pages[p]['props']) for p in self.order}
        self.sec = {p: self.pages[p]['props'].get('I', '?') for p in self.order}
        self.hand = {p: self.pages[p]['props'].get('H', '?') for p in self.order}
        self.nlines = sum(len(self.pages[p]['lines']) for p in self.order)
        self._strata()

    def _strata(self, extra=None):
        # extra: function page -> extra key tuple (section, hand) for finer strata
        self.sid = {}
        self.stoks = []
        self.tstr = []
        for i, (pg, p, t, isA, f) in enumerate(self.tk):
            key = (self.lang[pg], p, t, f)
            if extra:
                key = key + extra(pg)
            s = self.sid.get(key)
            if s is None:
                s = self.sid[key] = len(self.stoks)
                self.stoks.append([])
            self.stoks[s].append(i)
            self.tstr.append(s)
        self.N = [len(x) for x in self.stoks]
        self.K = [sum(self.tk[i][3] for i in x) for x in self.stoks]
        # cell structure: (page,pair,twin) -> {stratum: [token idx]}
        cells = {}
        for i, (pg, p, t, isA, f) in enumerate(self.tk):
            cells.setdefault((pg, p, t), {}).setdefault(self.tstr[i], []).append(i)
        self.cellkeys = sorted(cells)
        self.cells = cells
        # V, E per cell
        self.cV, self.cE, self.cn = {}, {}, {}
        for ck in self.cellkeys:
            V = Fraction(0)
            E = Fraction(0)
            n_all = 0
            for s, idxs in cells[ck].items():
                n = len(idxs)
                N, K = self.N[s], self.K[s]
                n_all += n
                E += Fraction(n * K, N)
                if N > 1:
                    V += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1))
            self.cV[ck], self.cE[ck], self.cn[ck] = V, E, n_all

    def O_of(self, labels):
        return {ck: sum(labels[i] for idxs in self.cells[ck].values() for i in idxs)
                for ck in self.cellkeys}

    def labels(self):
        return [t[3] for t in self.tk]

    def zcells(self, O=None, floor=1):
        """qualifying cells and z values."""
        if O is None:
            O = self.O_of(self.labels())
        out = []
        for ck in self.cellkeys:
            V = self.cV[ck]
            if V >= floor:
                out.append((ck, (O[ck] - float(self.cE[ck])) / math.sqrt(float(V))))
        return out


class Struct:
    """Edges and permutation groups for a set of qualifying cells."""

    def __init__(self, D, mode='lang', floor=1):
        self.D = D
        qual = [ck for ck in D.cellkeys if D.cV[ck] >= floor]
        self.qual = qual
        self.ci = {ck: i for i, ck in enumerate(qual)}
        bypp = {}
        for ck in qual:
            bypp.setdefault((ck[0], ck[1]), []).append(ck)
        self.edges = []
        self.edge_meta = []
        for (pg, p), lst in sorted(bypp.items()):
            lst.sort(key=lambda c: c[2])
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    self.edges.append((self.ci[lst[a]], self.ci[lst[b]]))
                    self.edge_meta.append((pg, p, D.lang[pg]))
        part = set(x for e in self.edges for x in e)
        groups = {}
        for ck in qual:
            pg, p, t = ck
            if mode == 'lang':
                gk = (p, t, D.lang[pg])
            else:
                gk = (p, t, D.lang[pg], D.sec[pg], D.hand[pg])
            groups.setdefault(gk, []).append(self.ci[ck])
        self.groups = []
        for gk in sorted(groups):
            cells = groups[gk]
            parts = [c for c in cells if c in part]
            if parts:
                self.groups.append((cells, parts))
        self.ncell = len(qual)

    def zvec(self, z):
        return [z[ck] for ck in self.qual]

    def stat(self, zv):
        e = self.edges
        return sum(zv[a] * zv[b] for a, b in e) / len(e)

    def prods(self, zv):
        return [zv[a] * zv[b] for a, b in self.edges]

    def exact_null_mean(self, zv):
        tot = 0.0
        gid = {}
        mean = {}
        for g, (cells, parts) in enumerate(self.groups):
            pass
        # all cells of group (including non-participating) define the mean
        gcells = {}
        for gk_i, (cells, parts) in enumerate(self.groups):
            m = sum(zv[c] for c in cells) / len(cells)
            for c in parts:
                mean[c] = m
        return sum(mean[a] * mean[b] for a, b in self.edges) / len(self.edges)

    def null_draws(self, zv, draws, rng, subsets=None):
        """Return list of statistics (or per-subset stat lists)."""
        arr = list(zv)
        gv = [([zv[c] for c in cells], parts, len(parts)) for cells, parts in self.groups]
        edges = self.edges
        ne = len(edges)
        sample = rng.sample
        out = []
        for _ in range(draws):
            for vals, parts, m in gv:
                s = sample(vals, m)
                for c, v in zip(parts, s):
                    arr[c] = v
            pr = [arr[a] * arr[b] for a, b in edges]
            if subsets is None:
                out.append(sum(pr) / ne)
            else:
                out.append([sum(pr[i] for i in idx) / len(idx) if idx else 0.0 for idx in subsets])
        return out


def plant(D, rng, kind, sd=0.6):
    lean = {}
    if kind == 'indep':
        for ck in D.cellkeys:
            lean[ck] = rng.gauss(0.0, sd)
        tl = [lean[(pg, p, t)] for (pg, p, t, a, f) in D.tk]
    else:
        pp = sorted(set((ck[0], ck[1]) for ck in D.cellkeys))
        for k in pp:
            lean[k] = sd if rng.random() < 0.5 else -sd
        tl = [lean[(pg, p)] for (pg, p, t, a, f) in D.tk]
    labels = [0] * len(D.tk)
    rnd = rng.random
    exp = math.exp
    for s, toks in enumerate(D.stoks):
        N, K = D.N[s], D.K[s]
        if K == 0:
            continue
        if K == N:
            for i in toks:
                labels[i] = 1
            continue
        q = K / N
        pr = []
        for i in toks:
            w = q * exp(tl[i])
            pr.append(w / (w + 1.0 - q))
        while True:
            draw = [1 if rnd() < p else 0 for p in pr]
            if sum(draw) == K:
                break
        for i, x in zip(toks, draw):
            labels[i] = x
    return labels


def pval(obs, null):
    hits = sum(1 for x in null if x >= obs - 1e-9)
    return (1 + hits) / (len(null) + 1), hits
