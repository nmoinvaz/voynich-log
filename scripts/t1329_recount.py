#!/usr/bin/env python3
"""T1329: independent recount of T661's three-line opening runs.

usage: t1329_recount.py IVTFF_DIR OUT_DIR VARIANT
Python standard library only.  Does not import or read any T661/T658 script.
"""
import sys, re, random, itertools, math, json, hashlib
from fractions import Fraction
from collections import Counter

PAIRS7 = {('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')}
DRAWS = 10000
SEED = 1329

# variant -> options.  'blind' is the reading fixed in plan.md before any count.
VARIANTS = {
    'blind': dict(lang='AB', unknown='other', minlines=1, alt='first'),
    'reviewed': dict(style='reviewed', minlines=1),
}
EXTRA_VARIANTS = {}  # filled after reading the reviewed code (see t1329_variants.json)

READINGS = [('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')]

LOCUS = re.compile(r'^<([^.>]+)\.([^,>]+),([^>]*)>\s*(.*)$')
PAGE = re.compile(r'^<(f[0-9a-z]+)>\s+<!(.*)>')


def paragraphs(path, opt):
    """Return list of (page, [line texts]) for P-type paragraphs between <%> and <$>."""
    out = []
    lang = None
    page = None
    cur = None
    for raw in open(path, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if raw.startswith('#') or not raw.strip():
            continue
        m = PAGE.match(raw)
        if m:
            page = m.group(1)
            lm = re.search(r'\$L=(\S)', m.group(2))
            lang = lm.group(1) if lm else None
            cur = None
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        loc, text = m.group(3), m.group(4)
        if len(loc) < 2 or loc[1] != 'P':
            continue
        if '<%>' in text:
            cur = []
        if cur is not None:
            cur.append(text)
            if '<$>' in text:
                if opt['lang'] == 'all' or lang in ('A', 'B'):
                    out.append((page, cur))
                cur = None
    return out


def first_word(text, opt):
    t = text
    t = re.sub(r'<![^>]*>', '', t)
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'@\d+;', 'Z', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('{', '').replace('}', '').replace("'", '')
    parts = [p for p in re.split(r'[.,\-]', t) if p != '']
    if opt['unknown'] == 'skipword':
        for p in parts:
            if p.strip('?'):
                return p
        return ''
    return parts[0] if parts else ''


def glyph_class(word):
    for g, c in (('cth', 't'), ('ckh', 'k'), ('cph', 'p'), ('cfh', 'f')):
        if word.startswith(g):
            return c
    if word.startswith('ch'):
        return 'ch'
    if word.startswith('sh'):
        return 'sh'
    if word[:1] in ('q', 'o', 'd', 'y', 's', 'k', 't', 'p', 'f'):
        return word[0]
    return 'other'


TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
REV_LOCUS = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')
REV_HEAD = re.compile(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])')
GAL = {'cth': 't', 'ckh': 'k', 'cph': 'p', 'cfh': 'f'}
CODE = {g: g for g in ('q', 'ch', 'sh', 'o', 'd', 'y', 's', 't', 'k', 'p', 'f')}


def reviewed_rows(path, opt=None):
    """rows (lang, page, first word, starts paragraph): words must be [a-z]+, lines without one are dropped."""
    opt = opt or {}
    gap = opt.get('gap', '.')
    comma = opt.get('comma', '.')
    brace = opt.get('brace', 'keep')
    wordrule = opt.get('wordrule', 'az')
    close_end = opt.get('close_end', False)
    lang = {}
    rows = []
    for raw in open(path, encoding='utf-8'):
        h = REV_HEAD.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = REV_LOCUS.match(raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', gap)
        start = '<%>' in t or m[3] == '@'
        end = '<$>' in t
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if brace == 'keep' else '', t).replace(',', comma)
        if wordrule == 'strip':
            t = t.replace("'", '')
        w = [x for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if w:
            rows.append((lang.get(m[1]), m[1], w[0], start, end))
    return rows


def opening_sequences_reviewed(path, opt):
    rows = reviewed_rows(path, opt)
    seqs = []
    for lg in 'AB':
        cur = None
        for l, page, w, start, end in rows:
            if l != lg:
                continue
            if start or cur is None or cur[0] != page:
                cur = (page, [])
                seqs.append(cur)
            g = TOK.findall(w)[0]
            g = GAL.get(g, g) if opt.get('gallows_short', True) else g
            cur[1].append(CODE.get(g, 'other'))
            if end and opt.get('close_end', False):
                cur = None
    return seqs


def opening_sequences(path, opt):
    if opt.get('style') == 'reviewed':
        return opening_sequences_reviewed(path, opt)
    seqs = []
    for page, lines in paragraphs(path, opt):
        cl = [glyph_class(first_word(t, opt)) for t in lines]
        seqs.append((page, cl))
    return seqs


# ---------- statistics ----------
def count_runs(seq):
    t = q = 0
    n = len(seq)
    ok = [(seq[i], seq[i + 1]) in PAIRS7 for i in range(n - 1)]
    for i in range(len(ok) - 1):
        if ok[i] and ok[i + 1]:
            t += 1
            if i + 2 < len(ok) and ok[i + 2]:
                q += 1
    return t, q


class Para:
    def __init__(self, seq):
        self.seq = seq
        self.n = len(seq)
        self.obs_t, self.obs_q = count_runs(seq)
        self.table = Counter(zip(seq, seq[1:]))
        self.dist = None  # {triples: ways}
        self.ways = 1
        self.memo = {}
        if self.n >= 3:
            self._setup()
            self.dist = self._f(self.seq[1], self.flag0, self.rem0)
            self.ways = sum(self.dist.values())
        else:
            self.dist = {self.obs_t: 1}

    def _setup(self):
        rem = Counter(self.table)
        rem[(self.seq[0], self.seq[1])] -= 1
        self.elist = sorted(e for e in rem if rem[e] > 0)
        self.rem0 = tuple(rem[e] for e in self.elist)
        self.out = {}
        for i, (a, b) in enumerate(self.elist):
            self.out.setdefault(a, []).append((i, b, (a, b) in PAIRS7))
        self.flag0 = (self.seq[0], self.seq[1]) in PAIRS7

    def _f(self, cur, flag, rem):
        key = (cur, flag, rem)
        r = self.memo.get(key)
        if r is not None:
            return r
        if not any(rem):
            r = {0: 1}
        else:
            r = {}
            for i, nxt, listed in self.out.get(cur, ()):
                if rem[i] == 0:
                    continue
                rem2 = rem[:i] + (rem[i] - 1,) + rem[i + 1:]
                sub = self._f(nxt, listed, rem2)
                inc = 1 if (flag and listed) else 0
                for k, v in sub.items():
                    r[k + inc] = r.get(k + inc, 0) + v
        self.memo[key] = r
        return r

    # conditional exact sampler: uniform over legal strings with exactly `need` triples
    def sample_conditional(self, rng, need):
        cur, flag, rem = self.seq[1], self.flag0, self.rem0
        s = [self.seq[0], self.seq[1]]
        while any(rem):
            opts = []
            for i, nxt, listed in self.out.get(cur, ()):
                if rem[i] == 0:
                    continue
                inc = 1 if (flag and listed) else 0
                rem2 = rem[:i] + (rem[i] - 1,) + rem[i + 1:]
                w = self._f(nxt, listed, rem2).get(need - inc, 0)
                if w:
                    opts.append((w, i, nxt, listed, inc, rem2))
            tot = sum(o[0] for o in opts)
            x = rng.randrange(tot)
            for o in opts:
                if x < o[0]:
                    break
                x -= o[0]
            w, i, nxt, listed, inc, rem2 = o
            need -= inc
            s.append(nxt)
            cur, flag, rem = nxt, listed, rem2
        return s

    # T661-style successor-list walk with rejection (uniform over legal strings)
    def sample_walk(self, rng):
        succ0 = {}
        for (a, b), c in self.table.items():
            if (a, b) == (self.seq[0], self.seq[1]):
                c -= 1
            if c:
                succ0.setdefault(a, []).extend([b] * c)
        need = self.n - 2
        while True:
            succ = {a: l[:] for a, l in succ0.items()}
            for l in succ.values():
                rng.shuffle(l)
            s = [self.seq[0], self.seq[1]]
            cur = self.seq[1]
            ok = True
            for _ in range(need):
                l = succ.get(cur)
                if not l:
                    ok = False
                    break
                cur = l.pop()
                s.append(cur)
            if ok:
                return s


def valid_string(p, s):
    return (len(s) == p.n and s[0] == p.seq[0] and s[1] == p.seq[1] and s[-1] == p.seq[-1]
            and Counter(zip(s, s[1:])) == p.table)


def convolve(a, b):
    r = {}
    for k, v in a.items():
        for k2, v2 in b.items():
            r[k + k2] = r.get(k + k2, 0) + v * v2
    return r


class Reading:
    def __init__(self, name, paras):
        self.name = name
        self.paras = paras
        self.var = [p for p in paras if p.ways > 1]
        self.vart = [p for p in paras if len(p.dist) > 1]
        self.const = sum(p.obs_t for p in paras if len(p.dist) == 1)
        tot = {0: 1}
        for p in self.vart:
            tot = convolve(tot, p.dist)
        self.total = tot
        self.W = sum(tot.values())
        self.obs_t = sum(p.obs_t for p in paras)
        self.obs_q = sum(p.obs_q for p in paras)
        mean = Fraction(sum(k * v for k, v in tot.items()), self.W) + self.const
        var = Fraction(sum(k * k * v for k, v in tot.items()), self.W) - (mean - self.const) ** 2
        self.mean = mean
        self.variance = var
        self.sd = math.sqrt(var)

    def exact_p(self, t):
        return float(Fraction(sum(v for k, v in self.total.items() if k + self.const >= t), self.W))

    def draw(self, rng):
        t = q = 0
        for p in self.paras:
            if p.ways > 1:
                s = p.sample_walk(rng)
                a, b = count_runs(s)
            else:
                a, b = p.obs_t, p.obs_q
            t += a
            q += b
        return t, q


def fmt(x, d=6):
    return f'{x:.{d}f}'


def brute(seq):
    """all distinct class strings with same first two, last, and pair table (middle permutations)."""
    n = len(seq)
    table = Counter(zip(seq, seq[1:]))
    mid = seq[2:-1]
    res = Counter()
    for perm in set(itertools.permutations(mid)):
        s = list(seq[:2]) + list(perm) + [seq[-1]]
        if Counter(zip(s, s[1:])) == table:
            res[count_runs(s)[0]] += 1
    return res


def controls(readings, rng, log):
    ok = True
    # 1 DP vs brute force on invented paragraphs
    r0 = random.Random(13291)
    alpha = ['y', 'o', 'd', 'q', 's', 'ch', 'sh', 'other']
    bad = 0
    cases = 0
    for _ in range(400):
        n = r0.randint(3, 9)
        k = r0.randint(2, 5)
        al = r0.sample(alpha, k)
        seq = [r0.choice(al) for _ in range(n)]
        p = Para(seq)
        b = brute(seq)
        cases += 1
        if dict(b) != p.dist:
            bad += 1
    log.append(('C1 dp vs brute force', f'{cases} invented paragraphs, {bad} mismatches', bad == 0))
    ok &= bad == 0
    # 2 walk sampler frequencies
    r1 = random.Random(13292)
    worst = 0.0
    tested = 0
    for _ in range(400):
        n = r1.randint(5, 9)
        al = r1.sample(alpha, 3)
        seq = [r1.choice(al) for _ in range(n)]
        p = Para(seq)
        if not 2 <= p.ways <= 30:
            continue
        # enumerate legal strings
        legal = set()
        for perm in set(itertools.permutations(seq[2:-1])):
            s = tuple(list(seq[:2]) + list(perm) + [seq[-1]])
            if Counter(zip(s, s[1:])) == p.table:
                legal.add(s)
        assert len(legal) == p.ways
        c = Counter(tuple(p.sample_walk(r1)) for _ in range(10000))
        assert set(c) <= legal
        pr = 1.0 / p.ways
        sd = math.sqrt(10000 * pr * (1 - pr))
        for s in legal:
            worst = max(worst, abs(c[s] - 10000 * pr) / sd)
        tested += 1
        if tested == 25:
            break
    log.append(('C2 walk sampler frequencies', f'{tested} paragraphs, worst deviation {worst:.2f} SD (limit 5)', worst < 5))
    ok &= worst < 5
    return ok


def run_reading(name, path, opt, outdir, rng_seed, log, lines):
    seqs = opening_sequences(path, opt)
    paras = [Para(s) for pg, s in seqs if len(s) >= opt['minlines']]
    R = Reading(name, paras)
    return R, seqs


def main():
    ivtff, out, vname = sys.argv[1:4]
    opts = dict(VARIANTS)
    try:
        opts.update(json.load(open(__file__.replace('t1329_recount.py', 't1329_variants.json'))))
    except FileNotFoundError:
        pass
    opt = opts[vname]
    log = []
    rng = random.Random(SEED)
    cok = controls(None, rng, log)
    res = {}
    lines = []
    lines.append(f'# T1329 recount, variant {vname}')
    lines.append(f'options: {json.dumps(opt, sort_keys=True)}')
    lines.append('')
    lines.append('## Controls')
    for n, d, ok in log:
        lines.append(f'- {n}: {d}: {"pass" if ok else "FAIL"}')
    rows = []
    for name, fn in READINGS:
        seqs = opening_sequences(f'{ivtff}/{fn}', opt)
        paras = [Para(s) for pg, s in seqs if len(s) >= opt['minlines']]
        R = Reading(name, paras)
        rr = random.Random(SEED + (0 if name == 'ZL3b' else 1))
        # draws
        T = []
        Q = []
        bad = 0
        for _ in range(DRAWS):
            t, q = R.draw(rr)
            T.append(t)
            Q.append(q)
        mT = sum(T) / DRAWS
        mQ = sum(Q) / DRAWS
        sdT = math.sqrt(sum((x - mT) ** 2 for x in T) / (DRAWS - 1))
        sdQ = math.sqrt(sum((x - mQ) ** 2 for x in Q) / (DRAWS - 1))
        pT = (sum(1 for x in T if x >= R.obs_t) + 1) / (DRAWS + 1)
        pQ = (sum(1 for x in Q if x >= R.obs_q) + 1) / (DRAWS + 1)
        ctrl = []
        # control 5: walk mean vs exact
        z = (mT - float(R.mean)) / (R.sd / math.sqrt(DRAWS))
        c5 = abs(z) < 4
        lines.append(f'- C5 {name} walk-sampler mean {mT:.4f} vs exact {float(R.mean):.4f}: z {z:.2f}: {"pass" if c5 else "FAIL"}')
        # control 3: pairs-only
        r3 = random.Random(SEED + 100)
        det = 0
        pairs_ok = True
        for _ in range(20):
            tot = 0
            for p in R.paras:
                if p.ways > 1:
                    s = p.sample_walk(r3)
                    pairs_ok &= valid_string(p, s)
                    tot += count_runs(s)[0]
                else:
                    tot += p.obs_t
            if R.exact_p(tot) < .01:
                det += 1
        c3 = det <= 1 and pairs_ok
        lines.append(f'- C3 {name} pairs-only draws detected at p<.01: {det}/20, pair tables kept {pairs_ok}: {"pass" if c3 else "FAIL"}')
        # control 4: plant
        tmax = max(R.total) + R.const
        tgt0 = math.floor(float(R.mean) + 26 + 0.5)
        tgt = min(tgt0, tmax)
        r4 = random.Random(SEED + 200)
        det4 = 0
        exact_ok = True
        suf = [None] * (len(R.vart) + 1)
        suf[-1] = {0: 1}
        for i in range(len(R.vart) - 1, -1, -1):
            suf[i] = convolve(R.vart[i].dist, suf[i + 1])
        for _ in range(20):
            need = tgt - R.const
            tot = R.const
            for i, p in enumerate(R.vart):
                opts_ = [(k, v * suf[i + 1].get(need - k, 0)) for k, v in p.dist.items()]
                opts_ = [(k, w) for k, w in opts_ if w]
                x = r4.randrange(sum(w for k, w in opts_))
                for k, w in opts_:
                    if x < w:
                        break
                    x -= w
                s = p.sample_conditional(r4, k)
                exact_ok &= valid_string(p, s) and count_runs(s)[0] == k
                need -= k
                tot += k
            # constant-triple paragraphs with ways>1 contribute their fixed count already in const
            exact_ok &= tot == tgt
            if R.exact_p(tot) < .01:
                det4 += 1
        c4 = det4 >= 18 and exact_ok
        lines.append(f'- C4 {name} planted target {tgt} (ceiling {tmax}, wanted {tgt0}), excess {(tgt - float(R.mean)) / R.sd:.3f} SD, detected {det4}/20 by exact p, strings valid {exact_ok}: {"pass" if c4 else "FAIL"}')
        cok &= c5 and c3 and c4
        res[name] = dict(R=R, mT=mT, mQ=mQ, sdT=sdT, sdQ=sdQ, pT=pT, pQ=pQ, npara=len(paras),
                         c3=det, c4=det4, c4target=tgt, c4excess=(tgt - float(R.mean)) / R.sd, c5z=z,
                         ctl=(c3, c4, c5))
    lines.append(f'- controls overall: {"pass" if cok else "FAIL"}')
    lines.append('')
    lines.append('## Counts')
    lines.append('| Reading | Paragraphs | Order can change | Triple can change | Observed triples | Exact mean | Exact SD | Exact p | Shuffle mean | Shuffle p | Obs quads | Quad shuffle mean | Quad shuffle SD | Quad shuffle p |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for name, d in res.items():
        R = d['R']
        lines.append(f"| {name} | {d['npara']} | {len(R.var)} | {len(R.vart)} | {R.obs_t} | {fmt(float(R.mean), 4)} | {fmt(R.sd, 4)} | {fmt(R.exact_p(R.obs_t))} | {fmt(d['mT'], 4)} | {fmt(d['pT'])} | {R.obs_q} | {fmt(d['mQ'], 4)} | {fmt(d['sdQ'], 4)} | {fmt(d['pQ'])} |")
    lines.append('')
    lines.append('## Paragraph length (lines): count')
    for name, d in res.items():
        c = Counter(p.n for p in d['R'].paras)
        lines.append(f'- {name}: ' + ', '.join(f'{k}:{c[k]}' for k in sorted(c)))
    lines.append('')
    lines.append('## Opening class counts')
    for name, d in res.items():
        c = Counter(x for p in d['R'].paras for x in p.seq)
        lines.append(f'- {name}: ' + ', '.join(f'{k}:{c[k]}' for k in sorted(c)) + f' (lines {sum(c.values())})')
    import os
    os.makedirs(f'{out}/{vname}', exist_ok=True)
    vals = {}
    for name, d in res.items():
        R = d['R']
        vals[name] = dict(paragraphs=d['npara'], order_can_change=len(R.var), triple_can_change=len(R.vart),
                          obs_triples=R.obs_t, exact_mean=float(R.mean), exact_sd=R.sd,
                          exact_p=R.exact_p(R.obs_t), shuffle_mean=d['mT'], shuffle_p=d['pT'],
                          obs_quads=R.obs_q, quad_mean=d['mQ'], quad_sd=d['sdQ'], quad_p=d['pQ'],
                          pairs_only_detected=d['c3'], plant_detected=d['c4'], plant_target=d['c4target'],
                          plant_excess_sd=d['c4excess'], controls_pass=all(d['ctl']), draws=DRAWS)
    json.dump(vals, open(f'{out}/{vname}/values.json', 'w'), indent=1, sort_keys=True)
    open(f'{out}/{vname}/counts.md', 'w').write('\n'.join(lines) + '\n')
    # per-paragraph dump for audit
    with open(f'{out}/{vname}/paragraphs.csv', 'w') as fh:
        fh.write('reading,page,ordinal,lines,obs_triples,obs_quads,legal_strings,triple_values,seq\n')
        for name, fn in READINGS:
            seqs = opening_sequences(f'{ivtff}/{fn}', opt)
            for i, (pg, s) in enumerate(x for x in seqs if len(x[1]) >= opt['minlines']):
                p = Para(s)
                fh.write(f"{name},{pg},{i},{p.n},{p.obs_t},{p.obs_q},{p.ways},{len(p.dist)},{' '.join(s)}\n")
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
