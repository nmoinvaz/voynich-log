import sys, re, math, random, collections, itertools, hashlib
import xml.etree.ElementTree as ET

DL = sys.argv[1]
OUT = sys.argv[2]
NDRAW = 500
TRI = ('cth', 'ckh', 'cph', 'cfh')
DI = ('ch', 'sh')


def parse_zl(path):
    pages = []
    cur = None
    for raw in open(path, encoding='utf-8', errors='replace'):
        raw = raw.rstrip('\n')
        m = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if m:
            lm = re.search(r'\$L=(\w)', m.group(2))
            cur = {'page': m.group(1), 'lang': lm.group(1) if lm else None, 'lines': []}
            pages.append(cur)
            continue
        m = re.match(r'<(f\w+)\.(\d+)[a-z]*(?:;\w)?,([^>]*)>\s+(.*)', raw)
        if m and cur is not None:
            cur['lines'].append({'loc': m.group(3), 'text': m.group(4)})
    return pages


def paragraphs(page, mode):
    """Return list of paragraphs (lists of raw line texts), P loci only."""
    paras = []
    if mode == 'pct':
        cur = None
        for ln in page['lines']:
            if not ln['loc'].startswith('P') and ln['loc'][1:2] != 'P':
                pass
            typ = ln['loc'][1:2]
            if typ != 'P':
                cur = None
                continue
            if '<%>' in ln['text']:
                cur = []
                paras.append(cur)
            if cur is None:
                continue
            cur.append(ln['text'])
            if '<$>' in ln['text']:
                cur = None
    else:
        cur = None
        for ln in page['lines']:
            loc = ln['loc']
            if loc[1:2] != 'P':
                cur = None
                continue
            if loc[0] in '@*' or cur is None:
                cur = []
                paras.append(cur)
            cur.append(ln['text'])
            if loc[0] == '=':
                cur = None
    return paras


def words_of(text, brace, alt):
    t = re.sub(r'<[-~]>', '', text)
    t = re.sub(r'<[^>]*>', '', t)
    if brace == 'del':
        t = re.sub(r'\{[^}]*\}', '', t)
    else:
        t = t.replace('{', '').replace('}', '')
    t = re.sub(r'\[([^:\]]*):([^\]]*)\]', (lambda m: m.group(1) if alt == 0 else m.group(2)), t)
    t = t.replace("'", '')
    t = t.replace('.', ' ').replace(',', ' ')
    return t.split()


def glyphs(w, units):
    out = []
    i = 0
    while i < len(w):
        if units:
            if w[i:i + 3] in TRI:
                out.append(w[i:i + 3]); i += 3; continue
            if w[i:i + 2] in DI:
                out.append(w[i:i + 2]); i += 2; continue
        out.append(w[i]); i += 1
    return out


def symbol(text, end, cfg):
    ws = words_of(text, cfg['brace'], cfg['alt'])
    if not ws:
        return None
    good = lambda w: re.fullmatch(r'[a-z]+', w) is not None
    if cfg['bad'] == 'none':
        w = ws[0] if end == 'A' else ws[-1]
        if not good(w):
            return None
    elif cfg['bad'] == 'usable':
        c = [w for w in ws if good(w)]
        if not c:
            return None
        w = c[0] if end == 'A' else c[-1]
    else:
        w = ws[0] if end == 'A' else ws[-1]
    g = glyphs(w, cfg['units'])
    return g[0] if end == 'A' else g[-1]


def build(pages, lang, cfg):
    """paragraphs of kept lines (first line dropped) -> {'A': [[sym..]], 'T': [[sym..]]}"""
    res = {'A': [], 'T': []}
    for pg in pages:
        if pg['lang'] != lang:
            continue
        for para in paragraphs(pg, cfg['para']):
            kept = para[1:]
            if not kept:
                continue
            res['A'].append([symbol(t, 'A', cfg) for t in kept])
            res['T'].append([symbol(t, 'T', cfg) for t in kept])
    return res


def pairs(paras):
    out = []
    for p in paras:
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            if a is not None and b is not None and a != b:
                out.append((a, b))
    return out


def mi(prs):
    n = len(prs)
    if n == 0:
        return 0.0
    j = collections.Counter(prs)
    ca = collections.Counter(a for a, b in prs)
    cb = collections.Counter(b for a, b in prs)
    s = 0.0
    for (a, b), c in sorted(j.items()):
        s += c / n * math.log2(c * n / (ca[a] * cb[b]))
    return s


def run_null(paras, seed):
    rng = random.Random(seed)
    obs_pairs = pairs(paras)
    obs = mi(obs_pairs)
    ps = [list(p) for p in paras if len(p) > 1]
    vals = []
    for _ in range(NDRAW):
        sh = []
        for p in ps:
            q = p[:]
            rng.shuffle(q)
            sh.append(q)
        vals.append(mi(pairs(sh)))
    mean = sum(vals) / NDRAW
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / NDRAW)
    z = (obs - mean) / sd if sd > 0 else float('nan')
    return len(obs_pairs), obs, mean, sd, z


PRIMARY = dict(para='pct', brace='del', alt=0, bad='none', units=True)


def pliny(path):
    root = ET.parse(path).getroot()
    txt = []
    def strip(e):
        for ch in list(e):
            tag = ch.tag.split('}')[-1]
            if tag in ('note', 'bibl', 'head'):
                tail = ch.tail
                e.remove(ch)
            else:
                strip(ch)
    for e in root.iter():
        if e.tag.split('}')[-1] == 'div' and e.get('subtype') == 'book' and e.get('n') in [str(i) for i in range(20, 28)]:
            strip(e)
            txt.append(''.join(e.itertext()))
    s = ''.join(txt).lower().replace('j', 'i').replace('v', 'u')
    return [c for c in s if 'a' <= c <= 'z']


def mapping(letters, symcounts, how):
    lc = collections.Counter(letters)
    lr = [l for l, _ in sorted(lc.items(), key=lambda x: (-x[1], x[0]))]
    sr = [s for s, _ in sorted(symcounts.items(), key=lambda x: (-x[1], x[0]))]
    n = len(sr)
    m = {}
    for r, l in enumerate(lr):
        if how == 'mod':
            k = r % n
        elif how == 'clamp':
            k = min(r, n - 1)
        else:
            k = r * n // len(lr)
        m[l] = sr[k]
    return m, n


def plant(paras, letters, mp, seed, frac_unch):
    rng = random.Random(seed)
    nl = sum(len(p) for p in paras)
    start = rng.randrange(len(letters) - nl)
    out = []
    i = 0
    unch = []
    for p in paras:
        q = []
        for s in p:
            u = rng.random() < frac_unch if frac_unch else False
            q.append(s if u else mp[letters[start + i]])
            i += 1
        out.append(q)
    return out


def se_z(z):
    return math.sqrt((1 + z * z / 2) / NDRAW)


def main():
    pages = parse_zl(DL + '/ivtff/ZL3b-n.txt')
    pl = pliny(DL + '/pliny/phi0978.phi001.perseus-lat2.xml')
    log = []
    def P(*a):
        s = ' '.join(str(x) for x in a)
        print(s); log.append(s)
    P('pliny letters', len(pl))
    base = {L: build(pages, L, PRIMARY) for L in 'AB'}
    for L in 'AB':
        for e in 'AT':
            P('lines', L, e, sum(len(p) for p in base[L][e]), 'paras', len(base[L][e]))
    rows = []   # blind rows: name, own, target, tol, deciding
    # ---------------- positive control first ----------------
    P('== positive control (planted) ==')
    ctrl_ok = True
    planted = {}
    for L in 'AB':
        for frac, fn in ((0, 'clean'), (0.2, 'unch20')):
            for e, en in (('A', 'acrostic'), ('T', 'telestich')):
                sc = collections.Counter(s for p in base[L][e] for s in p if s is not None)
                mp, ns = mapping(pl, sc, 'mod')
                zs = []; prs = []; mis = []; nuls = []
                for k in range(10):
                    seed = 1745 + k
                    # the same seed for both ends so a clean plant coincides when partitions agree
                    pp = plant(base[L][e], pl, mp, seed, frac)
                    n, o, mean, sd, z = run_null(pp, seed * 7 + 1)
                    zs.append(z); prs.append(n); mis.append(o); nuls.append(mean)
                mz = sum(zs) / 10
                sdz = math.sqrt(sum((x - mz) ** 2 for x in zs) / 9)
                planted[(L, fn, en)] = (mz, sdz, sum(prs) / 10, sum(mis) / 10, sum(nuls) / 10, ns, min(zs))
                P('planted', L, fn, en, 'nsym', ns, 'z mean %.2f sd %.2f min %.2f' % (mz, sdz, min(zs)),
                  'pairs %.0f MI %.4f null %.4f' % (sum(prs) / 10, sum(mis) / 10, sum(nuls) / 10))
                if min(zs) < 3:
                    ctrl_ok = False
    P('planted gate (all 80 runs z>=3):', 'pass' if ctrl_ok else 'FAIL')
    # negatives, stand-in scribe
    P('== negatives (stand-in scribe: B lines, first/last glyph redrawn independently), seeds 101-120 ==')
    neg = {}
    for e, en in (('A', 'acrostic'), ('T', 'telestich')):
        pool = [s for p in base['B'][e] for s in p if s is not None]
        zs = []
        for seed in range(101, 121):
            rng = random.Random(seed)
            pp = [[rng.choice(pool) for _ in p] for p in base['B'][e]]
            n, o, mean, sd, z = run_null(pp, seed + 9000)
            zs.append(z)
        neg[en] = zs
        P('neg', en, 'z min %.2f max %.2f  >=3: %d/20' % (min(zs), max(zs), sum(1 for z in zs if z >= 3)))
    negok = all(sum(1 for z in neg[k] if z >= 3) <= 2 for k in neg)
    P('negative gate (<=2/20 per end):', 'pass' if negok else 'FAIL')
    if not (ctrl_ok and negok):
        P('CONTROL FAILED: Voynich not scored')
        open(OUT + '/run.txt', 'w').write('\n'.join(log) + '\n')
        return
    # ---------------- manuscript ----------------
    P('== manuscript, primary convention ==')
    prim = {}
    for L in 'AB':
        for e, en in (('A', 'acrostic'), ('T', 'telestich')):
            r = run_null(base[L][e], 1745)
            prim[(L, en)] = r
            P('voynich', L, en, 'pairs %d MI %.4f null %.4f sd %.5f z %.2f' % r)
    # ---------------- grid ----------------
    P('== grid ==')
    grid = []
    for para, brace, alt, bad, units in itertools.product(('pct', 'chain'), ('del', 'keep'), (0, 1), ('none', 'usable', 'raw'), (True,)):
        cfg = dict(para=para, brace=brace, alt=alt, bad=bad, units=units)
        grid.append(cfg)
    grid.append(dict(PRIMARY, units=False))
    gridrows = []
    for cfg in grid:
        key = '%s/%s/alt%d/%s/%s' % (cfg['para'], cfg['brace'], cfg['alt'], cfg['bad'], 'units' if cfg['units'] else 'single')
        b = {L: build(pages, L, cfg) for L in 'AB'}
        out = [key]
        for L in 'AB':
            for e in 'AT':
                r = run_null(b[L][e], 1745)
                out += ['%d' % r[0], '%.4f' % r[1], '%.4f' % r[2], '%.2f' % r[4]]
        gridrows.append(out)
        P('grid', ' '.join(out))
    hdr = ['cell'] + ['%s_%s_%s' % (L, e, f) for L in 'AB' for e in ('acro', 'tele') for f in ('pairs', 'mi', 'null', 'z')]
    with open(OUT + '/grid.csv', 'w') as f:
        f.write(','.join(hdr) + '\n')
        for r in gridrows:
            f.write(','.join(r) + '\n')
    # ---------------- blind.csv ----------------
    T = {  # target values from results/t316.md
        ('A', 'acrostic'): (1028, .4298, .3523, 6.71), ('B', 'acrostic'): (1345, .3843, .3090, 7.70),
        ('A', 'telestich'): (839, .4055, .4111, -0.45), ('B', 'telestich'): (1101, .4150, .4087, 0.65)}
    rows = []
    for (L, en), t in T.items():
        n, o, mean, sd, z = prim[(L, en)]
        rows.append(('pairs %s %s' % (L, en), n, t[0], 0, abs(n - t[0]) <= 0))
        rows.append(('MI %s %s' % (L, en), round(o, 4), t[1], 0, round(o, 4) == t[1]))
        sn = sd / math.sqrt(NDRAW)
        tol = 4 * math.sqrt(2) * sn + 0.00005
        rows.append(('null %s %s' % (L, en), round(mean, 4), t[2], round(tol, 5), abs(mean - t[2]) <= tol))
        tol = 4 * math.sqrt(se_z(z) ** 2 + se_z(t[3]) ** 2) + 0.005
        rows.append(('z %s %s' % (L, en), round(z, 2), t[3], round(tol, 3), abs(z - t[3]) <= tol))
    PT = {('A', 'clean'): 21.71, ('A', 'unch20'): 10.84, ('B', 'clean'): 26.52, ('B', 'unch20'): 13.01}
    PT2 = {('A', 'clean', 'telestich'): 21.71, ('A', 'unch20', 'telestich'): 12.52,
           ('B', 'clean', 'telestich'): 25.22, ('B', 'unch20', 'telestich'): 10.96}
    for (L, fn, en), v in planted.items():
        t = PT[(L, fn)] if en == 'acrostic' else PT2[(L, fn, en)]
        mz, sdz = v[0], v[1]
        tol = 4 * math.sqrt(2) * sdz + 0.005
        rows.append(('planted z %s %s %s' % (L, fn, en), round(mz, 2), t, round(tol, 3), abs(mz - t) <= tol))
    rows.append(('planted gate all>=3', 'pass' if ctrl_ok else 'fail', 'pass', '-', ctrl_ok))
    for en, th in (('acrostic', 1), ('telestich', 0)):
        h = sum(1 for z in neg[en] if z >= 3)
        pb = (h + th + 1) / 42
        se = math.sqrt(pb * (1 - pb) / 20)
        tol = 4 * math.sqrt(2) * se
        rows.append(('neg count>=3 %s' % en, '%d/20' % h, '%d/20' % th, round(tol * 20, 2),
                     abs(h / 20 - th / 20) <= tol))
        rows.append(('neg gate <=2/20 %s' % en, '%d/20' % h, '<=2/20', '-', h <= 2))
    with open(OUT + '/blind.csv', 'w') as f:
        f.write('row,own,target,tolerance,pass\n')
        for r in rows:
            f.write('%s,%s,%s,%s,%s\n' % (r[0], r[1], r[2], r[3], 'pass' if r[4] else 'fail'))
    for r in rows:
        P('blind', *r)
    P('neg max z (stand-in, not deciding): acrostic %.2f telestich %.2f' % (max(neg['acrostic']), max(neg['telestich'])))
    open(OUT + '/run.txt', 'w').write('\n'.join(log) + '\n')


main()
