"""T1719: independent recount of T643 (q directly above ch inside a paragraph).

usage: python3 t1719_recount.py DL OUTDIR [--conv blind] [--trials 20] [--big 400]
Standard library only. Writes controls.md first, then tables.md and blind.csv.
"""
import sys, re, random, math
from fractions import Fraction

Q, C, O = 1, 2, 0
NAMES = {'q': Q, 'ch': C}

# ---------------------------------------------------------------- loader
CONV = {
    'blind': dict(brace='delete', alt='first', apos='remove', kind='blind'),
    'rev_keep': dict(brace='keep', kind='rev'),
    'rev_delete': dict(brace='delete', kind='rev'),
    'rev_keep_noskip': dict(brace='keep', kind='rev', noskip=True),
}


def read_pages(fn):
    pages = []
    cur = None
    for l in open(fn, encoding='latin-1'):
        l = l.rstrip('\n')
        if l.startswith('#') or not l.strip():
            continue
        m = re.match(r'<(f\w+)>\s+<!(.*)>', l)
        if m:
            cur = (m.group(1), dict(re.findall(r'\$(\w)=(\w)', m.group(2))), [])
            pages.append(cur)
            continue
        m = re.match(r'<(f\w+)\.(\d+)([a-z]*),(.)(\w)(\w)>\s+(.*)', l)
        if m and cur is not None:
            cur[2].append((m.group(2) + m.group(3), m.group(4), m.group(5), m.group(7)))
    return pages


def opening(txt, conv):
    t = re.sub(r'<[^>]*>', '', txt) if False else txt
    # tags that carry no letters first; paragraph marks and notes
    t = re.sub(r'<[^>]*>', '', t)
    if conv['brace'] == 'delete':
        t = re.sub(r'\{[^}]*\}', '', t)
    else:
        t = re.sub(r'\{([^}]*)\}', r'\1', t)
    if conv['alt'] == 'first':
        t = re.sub(r'\[([^\]:]*)(?::[^\]]*)?\]', r'\1', t)
    else:
        t = re.sub(r'\[(?:[^\]:]*:)?([^\]:]*)\]', r'\1', t)
    t = re.sub(r'@\d+;', '?', t)
    if conv['apos'] == 'remove':
        t = t.replace("'", '')
    for w in re.split(r'[.,\-]', t):
        if w:
            if w.startswith('q'):
                return Q
            if w.startswith('ch'):
                return C
            return O
    return O


def load_rev(dl, fn, conv):
    """Reviewed convention: only fully alphabetic words count; first valid word gives the opening."""
    lang = {}
    out = []
    lastpage = None
    for raw in open(dl + '/ivtff/' + fn, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.')
        start = '<%>' in t or m[3] == '@'
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', '' if conv['brace'] == 'delete' else r'\1', t).replace(',', '.')
        if conv.get('noskip'):
            ws = [x for x in t.split('.') if x]
            if ws and not any(re.fullmatch(r'[a-z]+', x) for x in ws):
                ws = []
        else:
            ws = [x for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        sec = lang.get(m[1])
        if not ws or sec is None:
            continue
        w = ws[0]
        cls = Q if w[0] == 'q' else C if w.startswith('ch') else O
        if start or not out or out[-1][2] != m[1]:
            out.append((sec, [], m[1]))
        out[-1][1].append(cls)
    return [(a, b) for a, b, c in out]


def load(dl, fn, common, conv):
    """list of (section, [class per line]) paragraphs, file order"""
    out = []
    for name, d, lines in read_pages(dl + '/ivtff/' + fn):
        sec = d.get('L')
        if sec not in ('A', 'B'):
            continue
        for ln, mk, t, txt in lines:
            if t != 'P' or (name, ln) not in common:
                continue
            start = '<%>' in txt or mk == '@'
            if start or not out:
                out.append((sec, []))
            out[-1][1].append(opening(txt, conv))
    return out


def common_loci(dl):
    s = set()
    for name, d, lines in read_pages(dl + '/ivtff/IT2a-n.txt'):
        for ln, mk, t, txt in lines:
            if t == 'P':
                s.add((name, ln))
    z = set()
    for name, d, lines in read_pages(dl + '/ivtff/ZL3b-n.txt'):
        for ln, mk, t, txt in lines:
            if t == 'P':
                z.add((name, ln))
    return s & z


# ---------------------------------------------------------------- exact law
def pair(a, b):
    return (1 if (a == Q and b == C) else 0, 1 if (a == C and b == Q) else 0)


def pairs_of(seq):
    f = r = 0
    for a, b in zip(seq, seq[1:]):
        x, y = pair(a, b)
        f += x
        r += y
    return f, r


class Para:
    def __init__(self, sec, cl):
        self.sec, self.cl = sec, list(cl)
        n = len(cl)
        self.n = n
        if n >= 4:
            self.pre, self.mid, self.last = cl[:2], cl[2:-1], cl[-1]
        else:
            self.pre, self.mid, self.last = cl[:], [], None
        self.rem0 = (self.mid.count(O), self.mid.count(Q), self.mid.count(C))
        self.memo = {}
        self.kmemo = {}
        self.dist = self._dist()
        self.variable = len(self.dist) > 1

    def suffix(self, rem, prev):
        key = (rem, prev)
        r = self.memo.get(key)
        if r is not None:
            return r
        res = {}
        if sum(rem) == 0:
            if self.last is None:
                res = {(0, 0): 1}
            else:
                res = {pair(prev, self.last): 1}
        else:
            for k in (O, Q, C):
                if rem[k]:
                    nr = list(rem)
                    nr[k] -= 1
                    f, r_ = pair(prev, k)
                    for (a, b), w in self.suffix(tuple(nr), k).items():
                        kk = (a + f, b + r_)
                        res[kk] = res.get(kk, 0) + w
        self.memo[key] = res
        return res

    def _dist(self):
        if self.last is None:
            return {pairs_of(self.cl): 1}
        f0, r0 = pairs_of(self.pre)
        res = {}
        for (a, b), w in self.suffix(self.rem0, self.pre[-1]).items():
            res[(a + f0, b + r0)] = w
        return res

    def kdist(self, rem, prev, mode):
        """completion counts by key (F or F+R) from state"""
        key = (rem, prev, mode)
        r = self.kmemo.get(key)
        if r is None:
            r = {}
            for (a, b), w in self.suffix(rem, prev).items():
                k = a if mode == 'F' else a + b
                r[k] = r.get(k, 0) + w
            self.kmemo[key] = r
        return r

    def keydist(self, mode):
        r = {}
        for (a, b), w in self.dist.items():
            k = a if mode == 'F' else a + b
            r[k] = r.get(k, 0) + w
        return r

    def sample_given(self, rng, mode, need):
        """uniform arrangement of the middle with key == need; returns class list"""
        if self.last is None:
            return list(self.cl)
        f0, r0 = pairs_of(self.pre)
        need -= f0 if mode == 'F' else f0 + r0
        rem = self.rem0
        prev = self.pre[-1]
        mid = []
        while sum(rem) > 0:
            opts = []
            for k in (O, Q, C):
                if rem[k]:
                    nr = list(rem)
                    nr[k] -= 1
                    f, r_ = pair(prev, k)
                    d = f if mode == 'F' else f + r_
                    w = self.kdist(tuple(nr), k, mode).get(need - d, 0)
                    if w:
                        opts.append((k, tuple(nr), d, w))
            tot = sum(o[3] for o in opts)
            x = rng.randrange(tot)
            for k, nr, d, w in opts:
                if x < w:
                    mid.append(k)
                    rem, prev, need = nr, k, need - d
                    break
                x -= w
        return self.pre + mid + [self.last]

    def shuffled(self, rng):
        if self.last is None:
            return list(self.cl)
        m = list(self.mid)
        rng.shuffle(m)
        return self.pre + m + [self.last]


def convolve(a, b):
    res = {}
    for (f1, r1), w1 in a.items():
        for (f2, r2), w2 in b.items():
            k = (f1 + f2, r1 + r2)
            res[k] = res.get(k, 0) + w1 * w2
    return res


class Reading:
    def __init__(self, name, paras):
        self.name, self.paras = name, paras
        self.var = [p for p in paras if p.variable]
        fc = rc = 0
        tot = {(0, 0): 1}
        for p in paras:
            if not p.variable:
                (a, b), = p.dist
                fc += a
                rc += b
        for p in self.var:
            tot = convolve(tot, p.dist)
        self.joint = {(a + fc, b + rc): w for (a, b), w in tot.items()}
        self.total = sum(self.joint.values())
        self.EF = Fraction(sum(a * w for (a, b), w in self.joint.items()), self.total)
        self.ER = Fraction(sum(b * w for (a, b), w in self.joint.items()), self.total)
        self.maxF = max(a for a, b in self.joint)
        # tails
        fw, dw = {}, {}
        for (a, b), w in self.joint.items():
            fw[a] = fw.get(a, 0) + w
            dw[a - b] = dw.get(a - b, 0) + w
        self.tailF = self._tail(fw)
        self.tailD = self._tail(dw)
        # key marginals over paragraphs for conditional sampling
        self.sufF = self._suffixes('F')
        self.sufS = self._suffixes('S')

    def _tail(self, w):
        t, acc = {}, 0
        for k in sorted(w, reverse=True):
            acc += w[k]
            t[k] = Fraction(acc, self.total)
        return t

    def pF(self, f):
        if f in self.tailF:
            return self.tailF[f]
        return Fraction(1) if f < min(self.tailF) else Fraction(0)

    def pD(self, d):
        if d in self.tailD:
            return self.tailD[d]
        return Fraction(1) if d < min(self.tailD) else Fraction(0)

    def _suffixes(self, mode):
        """suf[i][s] = ways for variable paragraphs i.. to sum to key s"""
        n = len(self.var)
        suf = [None] * (n + 1)
        suf[n] = {0: 1}
        for i in range(n - 1, -1, -1):
            kd = self.var[i].keydist(mode)
            cur = {}
            for k1, w1 in kd.items():
                for k2, w2 in suf[i + 1].items():
                    cur[k1 + k2] = cur.get(k1 + k2, 0) + w1 * w2
            suf[i] = cur
        return suf

    def fixed_key(self, mode):
        s = 0
        for p in self.paras:
            if not p.variable:
                (a, b), = p.dist
                s += a if mode == 'F' else a + b
        return s

    def plant(self, rng, mode, key):
        """uniform middle arrangements conditional on pooled key; returns paras' class lists"""
        suf = self.sufF if mode == 'F' else self.sufS
        need = key - self.fixed_key(mode)
        out = {}
        for i, p in enumerate(self.var):
            kd = p.keydist(mode)
            opts = [(k, w * suf[i + 1].get(need - k, 0)) for k, w in kd.items()]
            opts = [o for o in opts if o[1]]
            tot = sum(o[1] for o in opts)
            x = rng.randrange(tot)
            for k, w in opts:
                if x < w:
                    out[i] = p.sample_given(rng, mode, k)
                    need -= k
                    break
                x -= w
        res, j = [], 0
        for p in self.paras:
            if p.variable:
                res.append(out[j])
                j += 1
            else:
                res.append(p.cl)
        return res

    def counts(self, texts):
        f = r = 0
        for t in texts:
            a, b = pairs_of(t)
            f += a
            r += b
        return f, r

    def ordered(self, texts):
        f, r = self.counts(texts)
        return self.pF(f) < Fraction(1, 100) and self.pD(f - r) < Fraction(1, 100)

    def power(self, target):
        num = den = 0
        for (a, b), w in self.joint.items():
            if a == target:
                den += w
                if self.pF(a) < Fraction(1, 100) and self.pD(a - b) < Fraction(1, 100):
                    num += w
        return Fraction(num, den) if den else None


def half_up(x):
    return int(math.floor(x + Fraction(1, 2)))


# ---------------------------------------------------------------- controls
def brute_check():
    """DP law against enumeration of distinct arrangements on toy pages"""
    from itertools import permutations
    toys = [
        [O, Q, O, C, Q, O, C, O, Q, C, O],
        [Q, C, Q, C, Q, C, Q, C, C, Q],
        [C, O, Q, Q, C, C, O, O],
        [Q, Q, C, O, C, Q, O],
        [O, O, Q, C, O],
        [Q, C, O, C],
        [Q, C, O],
    ]
    rows = []
    ok = True
    for cl in toys:
        p = Para('A', cl)
        brute = {}
        if len(cl) >= 4:
            for m in set(permutations(cl[2:-1])):
                k = pairs_of(cl[:2] + list(m) + [cl[-1]])
                brute[k] = brute.get(k, 0) + 1
        else:
            brute = {pairs_of(cl): 1}
        tb = sum(brute.values())
        td = sum(p.dist.values())
        same = (set(brute) == set(p.dist)) and all(
            Fraction(brute[k], tb) == Fraction(p.dist[k], td) for k in brute)
        ok = ok and same
        rows.append((len(cl), tb, same))
    # conditional sampler hits its key on every draw
    rng = random.Random(1719)
    hit = 0
    n = 0
    p = Para('A', toys[0])
    for _ in range(200):
        for mode in ('F', 'S'):
            ks = sorted(p.keydist(mode))
            k = ks[rng.randrange(len(ks))]
            t = p.sample_given(rng, mode, k)
            a, b = pairs_of(t)
            n += 1
            hit += (a if mode == 'F' else a + b) == k and t[:2] == p.cl[:2] and t[-1] == p.cl[-1] \
                and sorted(t) == sorted(p.cl)
    return ok, rows, hit, n


def run_controls(rd, trials, seed, label):
    rng = random.Random(seed)
    goal = half_up(2 * rd.EF)
    target = min(goal, rd.maxF)
    cnt = {'unplanted': 0, 'ordered': 0, 'neighbors': 0}
    miss = 0
    for _ in range(trials):
        if rd.ordered([p.shuffled(rng) for p in rd.paras]):
            cnt['unplanted'] += 1
        pl = rd.plant(rng, 'F', target)
        f, r = rd.counts(pl)
        miss += f != target
        if rd.ordered(pl):
            cnt['ordered'] += 1
        nb = rd.plant(rng, 'S', f + r)
        miss += sum(rd.counts(nb)) != f + r
        if rd.ordered(nb):
            cnt['neighbors'] += 1
    return goal, target, cnt, miss


def fmt(x, nd=3):
    return '%.*f' % (nd, float(x))


# ---------------------------------------------------------------- targets (T643 report)
TARGET = {
    'ZL3b': dict(secmob={'A': (156, 806, 41), 'B': (197, 1006, 25)}, paras=712, A_paras=234, B_paras=478, lines=4023, A_lines=1557, B_lines=2466,
                 movable=353, movable_lines=1812, variable=66,
                 F=63, R=23, D=40, A_F=32, A_R=13, B_F=31, B_R=10,
                 EF='37.106', ER='24.673', pF='6.8256743e-12', pD='1.6161084e-07',
                 goal=74, maximum=81, target=74, ordered=20, neighbors=1, unplanted=0, power='100.0000'),
    'IT2a': dict(secmob={'A': (155, 778, 37), 'B': (197, 994, 26)}, paras=746, A_paras=253, B_paras=493, lines=4023, A_lines=1557, B_lines=2466,
                 movable=352, movable_lines=1772, variable=63,
                 F=62, R=23, D=39, A_F=31, A_R=13, B_F=31, B_R=10,
                 EF='35.753', ER='24.386', pF='8.735259e-13', pD='9.0894717e-08',
                 goal=72, maximum=77, target=72, ordered=20, neighbors=0, unplanted=0, power='100.0000'),
}


def count_tol(ht, ho, nt, no, n):
    pb = Fraction(ht + ho + 1, nt + no + 2)
    return 4 * n * math.sqrt(float(pb * (1 - pb)) * (1 / nt + 1 / no)) + 0.5


def main():
    dl, out = sys.argv[1], sys.argv[2]
    conv_name = 'blind'
    trials, big = 20, 400
    a = sys.argv[3:]
    for i, x in enumerate(a):
        if x == '--conv':
            conv_name = a[i + 1]
        if x == '--trials':
            trials = int(a[i + 1])
        if x == '--big':
            big = int(a[i + 1])
    conv = CONV[conv_name]
    common = common_loci(dl)
    reads = {}
    for name, fn in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        raw = load_rev(dl, fn, conv) if conv['kind'] == 'rev' else load(dl, fn, common, conv)
        reads[name] = Reading(name, [Para(s, cl) for s, cl in raw])

    # ---- stage 1: controls, before any observed F, R is computed
    ok, rows, hit, n = brute_check()
    L = ['# T1719 controls (convention: %s)' % conv_name, '',
         '## Machinery against brute-force enumeration', '',
         '| Toy lines | Distinct middle arrangements | DP equals enumeration |', '|---|---|---|']
    for a_, b_, c_ in rows:
        L.append('| %d | %d | %s |' % (a_, b_, 'yes' if c_ else 'NO'))
    L += ['', 'Conditional sampler: %d of %d draws hit the requested key with fixed lines and inventory intact.' % (hit, n), '']
    gates_ok = ok and hit == n
    ctl = {}
    for tr, tag, seed0 in ((trials, 'Judged (%d trials)' % trials, 1719), (big, 'Supplementary (%d trials)' % big, 17190)):
        L += ['## %s' % tag, '',
              '| Reading | Mean-F | Goal | Maximum | Target | Ordered | Neighbors | Unplanted | Missed targets | Exact-power | Status |',
              '|---|---|---|---|---|---|---|---|---|---|---|']
        for name in ('ZL3b', 'IT2a'):
            rd = reads[name]
            goal, target, cnt, miss = run_controls(rd, tr, seed0 + (0 if name == 'ZL3b' else 1), name)
            pw = rd.power(target)
            lim = lambda c, hi: c >= hi
            st = (cnt['ordered'] * 20 >= 18 * tr and cnt['neighbors'] * 20 <= tr and cnt['unplanted'] * 20 <= tr
                  and miss == 0)
            L.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d | %s%% | %s |' % (
                name, fmt(rd.EF), goal, rd.maxF, target, cnt['ordered'], cnt['neighbors'], cnt['unplanted'],
                miss, fmt(100 * pw, 4), 'pass' if st else 'fail'))
            ctl[(tr, name)] = (goal, target, cnt, miss, pw, st)
        L.append('')
    L.append('Gates per trial count: ordered >= 90%, neighbors <= 5%, unplanted <= 5%, every plant on target.')
    L.append('Machinery: %s.' % ('pass' if gates_ok else 'FAIL'))
    open(out + '/controls_%s.md' % conv_name, 'w').write('\n'.join(L) + '\n')
    allpass = gates_ok and all(v[5] for k, v in ctl.items() if k[0] == trials)

    # ---- stage 2: manuscript
    T = ['# T1719 recount (convention: %s)' % conv_name, '']
    bl = [('reading', 'row', 'target', 'mine', 'tolerance', 'result', 'deciding')]
    fails = []

    def add(rd, row, tgt, mine, tol, ok_, deciding=True):
        bl.append((rd, row, tgt, mine, tol, 'pass' if ok_ else 'fail', 'yes' if deciding else 'calibration'))
        if deciding and not ok_:
            fails.append((rd, row, tgt, mine))

    def exact(rd, row, tgt, mine, deciding=True):
        add(rd, row, tgt, mine, 'exact', str(tgt) == str(mine), deciding)

    if not allpass:
        T.append('Own controls failed: manuscript not scored.')
        open(out + '/tables_%s.md' % conv_name, 'w').write('\n'.join(T) + '\n')
        print('controls failed')
        return 2
    T += ['## Mobility', '',
          '| Reading | Section | Paragraphs | Lines |', '|---|---|---|---|']
    for name in ('ZL3b', 'IT2a'):
        rd = reads[name]
        tg = TARGET[name]
        paras = rd.paras
        sec = {s: [p for p in paras if p.sec == s] for s in 'AB'}
        for s in 'AB':
            T.append('| %s | %s | %d | %d |' % (name, s, len(sec[s]), sum(p.n for p in sec[s])))
        mov = [p for p in paras if len(p.mid) >= 2]
        mlines_mid = sum(len(p.mid) for p in mov)
        mlines_all = sum(p.n for p in mov)
        T.append('| %s | pooled | %d | %d |' % (name, len(paras), sum(p.n for p in paras)))
        T.append('| %s | movable paragraphs | %d | middle lines in them %d, all lines in them %d |' % (name, len(mov), mlines_mid, mlines_all))
        T.append('| %s | variable paragraphs | %d | |' % (name, len(rd.var)))
        exact(name, 'A paragraphs', tg['A_paras'], len(sec['A']), False)
        exact(name, 'B paragraphs', tg['B_paras'], len(sec['B']), False)
        exact(name, 'pooled paragraphs', tg['paras'], len(paras), False)
        exact(name, 'lines', tg['lines'], sum(p.n for p in paras), False)
        exact(name, 'A lines', tg['A_lines'], sum(p.n for p in sec['A']), False)
        exact(name, 'B lines', tg['B_lines'], sum(p.n for p in sec['B']), False)
        for s_ in 'AB':
            ms = [p for p in sec[s_] if len(p.mid) >= 2]
            for lab, tv, mv in zip(('movable paragraphs', 'movable lines', 'variable paragraphs'), tg['secmob'][s_],
                                   (len(ms), sum(len(p.mid) for p in ms), sum(p.variable for p in sec[s_]))):
                exact(name, 'section %s %s' % (s_, lab), tv, mv)
        exact(name, 'movable paragraphs', tg['movable'], len(mov))
        exact(name, 'movable lines (middle lines in movable paragraphs)', tg['movable_lines'], mlines_mid)
        exact(name, 'variable paragraphs', tg['variable'], len(rd.var))
    T.append('')
    for name in ('ZL3b', 'IT2a'):
        rd = reads[name]
        tg = TARGET[name]
        T += ['## %s' % name, '', '| Section | F | Reverse | D |', '|---|---|---|---|']
        res = {}
        for s in 'AB':
            f, r = rd.counts([p.cl for p in rd.paras if p.sec == s])
            res[s] = (f, r)
            T.append('| %s | %d | %d | %d |' % (s, f, r, f - r))
        f, r = rd.counts([p.cl for p in rd.paras])
        pf, pd = rd.pF(f), rd.pD(f - r)
        T.append('| Pooled | %d | %d | %d |' % (f, r, f - r))
        T += ['', 'Expected F %s, expected reverse %s, p(F) %.7e, p(D) %.7e' % (
            fmt(rd.EF), fmt(rd.ER), float(pf), float(pd)), '']
        exact(name, 'F pooled', tg['F'], f)
        exact(name, 'R pooled', tg['R'], r)
        exact(name, 'D pooled', tg['D'], f - r)
        exact(name, 'F section A', tg['A_F'], res['A'][0])
        exact(name, 'R section A', tg['A_R'], res['A'][1])
        exact(name, 'F section B', tg['B_F'], res['B'][0])
        exact(name, 'R section B', tg['B_R'], res['B'][1])
        add(name, 'expected F', tg['EF'], fmt(rd.EF), '<= 0.0005', abs(float(rd.EF) - float(tg['EF'])) <= 0.0005)
        add(name, 'expected reverse', tg['ER'], fmt(rd.ER), '<= 0.0005', abs(float(rd.ER) - float(tg['ER'])) <= 0.0005)
        for key, val in (('pF', pf), ('pD', pd)):
            ts = tg[key]
            dig = len(ts.split('e')[0].replace('.', ''))
            mine = '%.*e' % (dig - 1, float(val))
            half = 0.5 * 10 ** (int(ts.split('e')[1]) - (dig - 1))
            add(name, 'exact ' + key, ts, mine, '<= %.2e' % half, abs(float(val) - float(ts)) <= half)
        add(name, 'call', 'Ordered', 'Ordered' if (pf < Fraction(1, 100) and pd < Fraction(1, 100)) else 'not ordered',
            'exact', pf < Fraction(1, 100) and pd < Fraction(1, 100))
        goal, target, cnt, miss, pw, st = ctl[(trials, name)]
        exact(name, 'control goal', tg['goal'], goal)
        exact(name, 'control maximum', tg['maximum'], rd.maxF)
        exact(name, 'control target', tg['target'], target)
        add(name, 'exact power %', tg['power'], fmt(100 * pw, 4), '4 decimals', fmt(100 * pw, 4) == tg['power'])
        for k in ('ordered', 'neighbors', 'unplanted'):
            tol = count_tol(tg[k], cnt[k], 20, trials, 20)
            add(name, 'control ' + k + '/20', tg[k], cnt[k], '<= %.2f' % tol, abs(tg[k] - cnt[k]) <= tol)
        add(name, 'control gate', 'pass', 'pass' if st else 'fail', 'exact', st)
    open(out + '/tables_%s.md' % conv_name, 'w').write('\n'.join(T) + '\n')
    with open(out + ('/blind.csv' if conv_name == 'blind' else '/checks_%s.csv' % conv_name), 'w') as fh:
        for r in bl:
            fh.write(','.join('"%s"' % str(x).replace('"', '""') for x in r) + '\n')
    print('failures:', len(fails))
    for f in fails:
        print(f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
