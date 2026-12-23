"""T1300 stage 2: recount of T623 under the reviewed code's conventions (standard library only).
usage: t1300_recount2.py DATA_IVTFF_DIR OUTDIR"""
import sys, re, random, math, collections, csv

CONV = 'reviewed'
for a in sys.argv[1:]:
    if a.startswith('--conv='):
        CONV = a[7:]
MUTATE = '--mutate=no-plant' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DATA, OUT = args[0], args[1]

PAGE = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
PLINE = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')
LLINE = re.compile(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(L\w?)>\s*(.*)')
GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def clean(t):
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t).replace('<->', '.')
    return re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')


def toks_of(text):
    return [tuple(GLY.findall(x)) for x in clean(text).split('.') if re.fullmatch(r'[a-z]+', x)]


def read(fn):
    hdr, paras, labs, last = {}, [], [], None
    for raw in open(fn, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if h:
            hdr[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
            continue
        m = PLINE.match(raw)
        if m:
            ws = toks_of(m[4])
            if not ws:
                continue
            start = '<%>' in m[4] or m[3] == '@'
            hd = hdr.get(m[1], {})
            if start or not paras or last != m[1]:
                paras.append(dict(page=m[1], sec=hd.get('I'), lang=hd.get('L'), words=[]))
            paras[-1]['words'].extend(ws)
            last = m[1]
            continue
        m = LLINE.match(raw)
        if m:
            hd = hdr.get(m[1], {})
            for w in toks_of(m[3]):
                labs.append((m[1], hd.get('I'), m[2], w))
    return paras, labs


GSEL = {
    'Pharmacy': lambda s, lc: s == 'P' and lc in ('Lc', 'Lf'),
    'Zodiac': lambda s, lc: s == 'Z',
    'Astronomy and cosmology': lambda s, lc: s in ('A', 'C'),
    'Bath': lambda s, lc: s == 'B',
    'Text': lambda s, lc: s == 'T',
}


def band(n, ln):
    a = 0 if n == 1 else 1 if n <= 3 else 2 if n <= 9 else 3 if n <= 29 else 4
    return a, min(max(ln, 3), 7)


def presence(S, size, rng, ndraw=200):
    f = collections.Counter()
    for _ in range(ndraw):
        order = rng.sample(range(len(S)), len(S))
        seen, n = set(), 0
        for i in order:
            seen.update(S[i]['words'])
            n += len(S[i]['words'])
            if n >= size:
                break
        f.update(seen)
    return {w: c / ndraw for w, c in f.items()}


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
    pl = synth(0.0 if MUTATE else -0.20)
    r1 = analyze(pl, 4999, rng)
    r1['recovered'] = r1['both'] - r0['both']
    res['base'] = r0
    res['plant'] = r1
    res['ok'] = (r0['same'] <= -0.2 and abs(r0['both']) < 1e-9 and abs(r1['both'] + 0.20) < 1e-9
                 and r1['p'] <= 0.01 and r0['matched'] == r0['eligible'] - 1)
    return res


GROUPS = ['Pharmacy', 'Zodiac', 'Astronomy and cosmology', 'Bath', 'Text']


def run_reading(name, fn, draws, seed_rec=3855):
    paras, labs = read(fn)
    rec = [p for p in paras if p['sec'] == 'S' and p['lang'] == 'B']
    hb = [p for p in paras if p['sec'] == 'H' and p['lang'] == 'B']
    herbs = {w for p in hb for w in p['words']}
    size = sum(len(p['words']) for p in hb)
    sc = presence(rec, size, random.Random(seed_rec))
    rows = {}
    for g in GROUPS:
        chosen = [(pg, w) for pg, sec, lc, w in labs if GSEL[g](sec, lc)]
        own = {pg for pg, _ in chosen}
        rest = [p for p in paras if p['page'] not in own and p['sec'] != 'P'
                and not (p['sec'] in ('S', 'H') and p['lang'] == 'B')]
        freq = collections.Counter(w for p in rest for w in p['words'])
        eligible = {w for _, w in chosen if freq[w]}
        types = {}
        for w in freq:
            gl = w
            fb, lb = band(freq[w], len(gl))
            types[w] = (w in eligible, sc.get(w, 0.0) - int(w in herbs), (fb, lb, gl[0], gl[-1]))
        rng = random.Random(130001 + GROUPS.index(g))
        r = analyze(types, draws, rng)
        spread = []
        for sd in range(1, 21):
            s2 = presence(rec, size, random.Random(7000 + sd))
            t2 = {w: (v[0], s2.get(w, 0.0) - int(w in herbs), v[2]) for w, v in types.items()}
            lab2 = matched_set(t2, lambda a: a)
            sub = {w: v for w, v in t2.items() if (not v[0]) or w in lab2}
            spread.append((contrast(sub, lambda a: (a[0], a[1]))[0], contrast(sub, lambda a: a)[0]))
        for j, k in ((0, 'se_same'), (1, 'se_both')):
            xs = [x[j] for x in spread]
            m = sum(xs) / len(xs)
            r[k] = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
        r['n_hb'] = len(hb); r['n_rec'] = len(rec)
        rows[g] = r
    return rows


def decision(rows):
    if any(n < 30 or 2 * n < e for e, n, *_ in rows):
        return 'Undecided. Insufficient overlap.'
    if all(both <= -.05 and p <= .01 for _, _, _, both, p in rows):
        return 'Residual herbal preference.'
    if all(base <= -.05 and abs(both) < .03 and abs(both) <= abs(base) / 2 for _, _, base, both, _ in rows):
        return 'Attenuation to near zero.'
    return 'Undecided.'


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
    PRIM = []
    for name, fn in (('ZL', DATA + '/ZL3b-n.txt'), ('IT2a', DATA + '/IT2a-n.txt')):
        rows = run_reading(name, fn, draws)
        PRIM.append(rows['Pharmacy'])
        for g in GROUPS:
            r = rows[g]
            out.append('| %s | %s | %d/%d | %.2f | %.2f | %.2f | %.2f | %.2f | %+.2f | %.4f |' % (
                name, g, r['matched'], r['eligible'], 100 * r['full'], 100 * r['same'],
                100 * r['first'], 100 * r['last'], 100 * r['both'], 100 * r['change'], r['p']))
            csvrows.append([name, g, r['matched'], r['eligible'], '%.4f' % (100 * r['full']), '%.4f' % (100 * r['same']),
                            '%.4f' % (100 * r['first']), '%.4f' % (100 * r['last']), '%.4f' % (100 * r['both']),
                            '%.4f' % (100 * r['change']), '%.4f' % r['p'], '%.4f' % (100 * r.get('se_same', 0)),
                            '%.4f' % (100 * r.get('se_both', 0)), r['n_hb'], r['n_rec']])
    prim = [(r['eligible'], r['matched'], r['same'], r['both'], r['p']) for r in PRIM]
    out.append('\n' + decision(prim))
    open(OUT + '/recount_%s.md' % CONV, 'w').write('\n'.join(out) + '\n')
    with open(OUT + '/stage2_counts.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('reading group matched eligible full same first last both change p se_same se_both n_hb n_rec'.split())
        w.writerows(csvrows)
    print('\n'.join(out))

if __name__ == '__main__':
    main()
