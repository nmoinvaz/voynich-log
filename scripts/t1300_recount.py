"""T1300: independent recount of T623 (standard library only).
usage: t1300_recount.py DATA_IVTFF_DIR OUTDIR [--conv=blind|reviewed]"""
import sys, re, random, math, collections, csv

CONV = 'blind'
for a in sys.argv[1:]:
    if a.startswith('--conv='):
        CONV = a[7:]
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DATA, OUT = args[0], args[1]

LOC = re.compile(r'^<(f\w+)\.(\d+)[^,>]*,([@+*=&-])(\w+)>\s*(.*)$')
PAGE = re.compile(r'^<(f\w+)>\s+<!(.*)>')
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')


def parse(fn):
    pages, lines, order = {}, [], []
    for l in open(fn, encoding='latin-1'):
        m = PAGE.match(l)
        if m:
            pages[m.group(1)] = dict(x.split('=') for x in m.group(2).split() if '=' in x)
            order.append(m.group(1))
            continue
        m = LOC.match(l.rstrip('\n'))
        if m:
            lines.append((m.group(1), int(m.group(2)), m.group(3), m.group(4), m.group(5)))
    return pages, lines


def words(text):
    t = re.sub(r'<[-~]>', '.', text)
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('{', '').replace('}', '').replace("'", '')
    t = t.replace(',', '.')
    out = []
    for w in re.split(r'[.\s]+', t):
        if w and re.fullmatch(r'[a-z]+', w):
            out.append(w)
    return out


def glyphs(w):
    return GLY.findall(w)


def group_of(pages, p, typ):
    I = pages[p].get('$I')
    if not typ.startswith('L'):
        return None
    if I == 'P' and typ in ('Lc', 'Lf'):
        return 'Pharmacy'
    if I == 'Z':
        return 'Zodiac'
    if I in ('A', 'C'):
        return 'Astronomy and cosmology'
    if I == 'B':
        return 'Bath'
    if I == 'T':
        return 'Text'
    return None


def sec_of(pages, p):
    I, L = pages[p].get('$I'), pages[p].get('$L')
    if I == 'H' and L == 'B':
        return 'HB'
    if I == 'S':
        return 'REC'
    if I == 'P':
        return 'Pharmacy'
    return I


def paragraphs(pages, lines, sec):
    paras, cur = [], None
    for p, n, mk, typ, txt in lines:
        if sec_of(pages, p) != sec or not typ.startswith('P'):
            continue
        if mk in '@*' or cur is None:
            cur = []
            paras.append(cur)
        cur.extend(words(txt))
    return [x for x in paras if x]


def band_f(f):
    return f.bit_length()


def band_l(n):
    return 0 if n <= 3 else 1 if n <= 5 else 2 if n <= 7 else 3


def scores(hb, rec, seed, npairs=200):
    rng = random.Random(seed)
    hl = [len(x) for x in hb]
    pairs = []
    for _ in range(npairs):
        h = rng.choice(hb)
        L = len(h)
        near = [r for r in rec if abs(len(r) - L) <= max(2, 0.1 * L)]
        if not near:
            near = sorted(rec, key=lambda r: abs(len(r) - L))[:5]
        pairs.append((set(h), set(rng.choice(near))))
    cnt = collections.Counter()
    for h, r in pairs:
        for t in h:
            cnt[t] -= 1
        for t in r:
            cnt[t] += 1
    return {t: v / npairs for t, v in cnt.items()}


def stat(cells):
    """cells: list of (label_scores, nonmember_scores). mean over labels of s - mean(nonmembers)."""
    tot, n = 0.0, 0
    for ls, ns in cells:
        if not ls or not ns:
            continue
        m = sum(ns) / len(ns)
        tot += sum(s - m for s in ls)
        n += len(ls)
    return tot / n if n else float('nan'), n


def build(types, keyfn):
    """types: dict t -> (is_label, score, attrs). returns cells dict key -> (labels, nonmembers)"""
    cells = collections.defaultdict(lambda: ([], []))
    for t, (lab, s, at) in types.items():
        cells[keyfn(at)][0 if lab else 1].append(s)
    return cells


def contrast(types, keyfn, only=None):
    cells = build(types, keyfn)
    return stat(list(cells.values()))


def matched_set(types, keyfn):
    cells = build(types, keyfn)
    ok = {k for k, (l, n) in cells.items() if l and n}
    return {t for t, (lab, s, at) in types.items() if lab and keyfn(at) in ok}


def shuffle_p(types, keyfn, draws, rng, labset):
    cells = build({t: v for t, v in types.items() if (not v[0]) or t in labset}, keyfn)
    cl = []
    for k, (l, n) in cells.items():
        if l and n:
            cl.append((len(l), l + n))
    N = sum(k for k, _ in cl)
    obs = stat([(l, n) for l, n in cells.values()])[0]
    le = 0
    for _ in range(draws):
        tot = 0.0
        for k, allv in cl:
            idx = rng.sample(range(len(allv)), k)
            s_in = sum(allv[i] for i in idx)
            T = sum(allv)
            tot += s_in - k * (T - s_in) / (len(allv) - k)
        if tot / N <= obs + 1e-12:
            le += 1
    return (le + 1) / (draws + 1)


def analyze(types, draws, rng):
    """types: dict t -> (is_label, score, (fb, lb, first, last)). Returns row dict."""
    kb = lambda a: (a[0], a[1])
    kboth = lambda a: a
    kfirst = lambda a: (a[0], a[1], a[2])
    klast = lambda a: (a[0], a[1], a[3])
    full, nfull = contrast(types, kb)
    lab = matched_set(types, kboth)
    sub = {t: v for t, v in types.items() if (not v[0]) or t in lab}
    same, _ = contrast(sub, kb)
    first, _ = contrast(sub, kfirst)
    last, _ = contrast(sub, klast)
    both, nb = contrast(sub, kboth)
    elig = sum(1 for v in types.values() if v[0])
    p = shuffle_p(types, kboth, draws, rng, lab) if draws else float('nan')
    return dict(matched=len(lab), eligible=elig, full=full, same=same, first=first, last=last,
                both=both, change=both - same, p=p)


def controls():
    res = {}
    rng = random.Random(130002)
    def synth(plant):
        types = {}
        i = 0
        for first, last, nl, nn, sc in (('a', 'x', 64, 16, -0.6), ('b', 'y', 16, 64, 0.0)):
            for j in range(nl + nn):
                lab = j < nl
                s = sc + (plant if lab else 0.0)
                types['t%d' % i] = (lab, s, (3, 1, first, last))
                i += 1
        types['dummy'] = (True, 0.3, (3, 1, 'q', 'q'))
        return types
    base = synth(0.0)
    r0 = analyze(base, 499, rng)
    pl = synth(-0.20)
    r1 = analyze(pl, 4999, rng)
    r1['recovered'] = r1['both'] - r0['both']
    res['base'] = r0
    res['plant'] = r1
    res['ok'] = (r0['same'] <= -0.2 and abs(r0['both']) < 1e-9 and abs(r1['both'] + 0.20) < 1e-9
                 and r1['p'] <= 0.01 and r0['matched'] == r0['eligible'] - 1)
    return res


GROUPS = ['Pharmacy', 'Zodiac', 'Astronomy and cosmology', 'Bath', 'Text']


def run_reading(name, fn, draws, seed_rec=3855):
    pages, lines = parse(fn)
    hb = paragraphs(pages, lines, 'HB')
    rec = paragraphs(pages, lines, 'REC')
    sc = scores(hb, rec, seed_rec)
    sc_fn = lambda seed: scores(hb, rec, seed)
    rows = {}
    # label sets by group
    lab = {g: collections.Counter() for g in GROUPS}
    for p, n, mk, typ, txt in lines:
        g = group_of(pages, p, typ)
        if g:
            for w in words(txt):
                lab[g][w] += 1
    for g in GROUPS:
        gp = {p for p in pages if any(group_of(pages, p, 'L' + 'x') == g for _ in [0])}
        # pages belonging to the group: pages whose label loci map to g
        gpages = {p for p, n, mk, typ, txt in lines if group_of(pages, p, typ) == g}
        ref = collections.Counter()
        for p, n, mk, typ, txt in lines:
            s = sec_of(pages, p)
            if s in ('HB', 'REC', 'Pharmacy') or p in gpages:
                continue
            for w in words(txt):
                ref[w] += 1
        members = set(lab[g])
        types = {}
        def attr(w):
            gl = glyphs(w)
            return (band_f(ref[w]), band_l(len(gl)), gl[0], gl[-1])
        for w in ref:
            if w in members:
                continue
            types[w] = (False, sc.get(w, 0.0), attr(w))
        for w in sorted(members):
            if ref[w] > 0:
                types[w] = (True, sc.get(w, 0.0), attr(w))
        rng = random.Random(130001 + GROUPS.index(g))
        r = analyze(types, draws, rng)
        # spread of contrast over other recipe-sample seeds
        spread = []
        if draws:
            for sd in range(1, 21):
                s2 = sc_fn(7000 + sd)
                t2 = {w: (v[0], s2.get(w, 0.0), v[2]) for w, v in types.items()}
                lab2 = matched_set(t2, lambda a: a)
                sub = {w: v for w, v in t2.items() if (not v[0]) or w in lab2}
                spread.append((contrast(sub, lambda a: (a[0], a[1]))[0], contrast(sub, lambda a: a)[0]))
        if spread:
            for j, k in ((0, 'se_same'), (1, 'se_both')):
                xs = [x[j] for x in spread]
                m = sum(xs) / len(xs)
                r[k] = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
        r['n_hb'] = len(hb); r['n_rec'] = len(rec)
        rows[g] = r
    return rows


def main():
    draws = 4999
    ctl = controls()
    out = []
    out.append('# T1300 recount (%s conventions)\n' % CONV)
    out.append('## Synthetic controls\n')
    for k in ('base', 'plant'):
        r = ctl[k]
        out.append('- %s: matched %d of %d, band-only %.3f, adjusted %.3f, p %.4f' % (
            k, r['matched'], r['eligible'], r['same'], r['both'], r['p']))
    out.append('- recovery %.12f; controls ok: %s\n' % (ctl['plant']['recovered'], ctl['ok']))
    if not ctl['ok']:
        open(OUT + '/recount_%s.md' % CONV, 'w').write('\n'.join(out) + '\nCONTROL FAILED\n')
        sys.exit(1)
    out.append('## Contrast, percentage points\n')
    out.append('| Reading | Group | Matched / eligible | Full bands | Same labels, bands | First | Last | Both | Change | Lower p |')
    out.append('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    csvrows = []
    for name, fn in (('ZL', DATA + '/ZL3b-n.txt'), ('IT2a', DATA + '/IT2a-n.txt')):
        rows = run_reading(name, fn, draws)
        for g in GROUPS:
            r = rows[g]
            out.append('| %s | %s | %d/%d | %.2f | %.2f | %.2f | %.2f | %.2f | %+.2f | %.4f |' % (
                name, g, r['matched'], r['eligible'], 100 * r['full'], 100 * r['same'],
                100 * r['first'], 100 * r['last'], 100 * r['both'], 100 * r['change'], r['p']))
            csvrows.append([name, g, r['matched'], r['eligible'], '%.4f' % (100 * r['full']), '%.4f' % (100 * r['same']),
                            '%.4f' % (100 * r['first']), '%.4f' % (100 * r['last']), '%.4f' % (100 * r['both']),
                            '%.4f' % (100 * r['change']), '%.4f' % r['p'], '%.4f' % (100 * r.get('se_same', 0)),
                            '%.4f' % (100 * r.get('se_both', 0)), r['n_hb'], r['n_rec']])
    open(OUT + '/recount_%s.md' % CONV, 'w').write('\n'.join(out) + '\n')
    with open(OUT + '/%s_counts.csv' % ('stage1' if CONV == 'blind' else 'stage2'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('reading group matched eligible full same first last both change p se_same se_both n_hb n_rec'.split())
        w.writerows(csvrows)
    print('\n'.join(out))

main()
