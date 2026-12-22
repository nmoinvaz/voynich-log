"""T892: independent recount of T867 from its plan.md and README.md.

usage: python3 -I -B t892_recount.py DL_IVTFF OUTDIR [fixture|controls|score|variants|all]
"""
import hashlib, json, math, os, random, re, sys

ZL, IT = 'ZL3b-n.txt', 'IT2a-n.txt'
PRIMARY = dict(comma_space=True, mid_from=1, collapse_both=False, brace_opaque=False,
               at_unreadable=False, jk_refit=False, apos_drop=False)

# ---------------------------------------------------------------- parse
HDR = re.compile(r'^<([^>.,]+)>\s*(.*)$')
LOC = re.compile(r'^<([^>,]+),([^>]+)>\s*(.*)$')
ALT = re.compile(r'\[([^\]:]*):[^\]]*\]')
TAG = re.compile(r'<[^>]*>')
BRACE = re.compile(r'\{[^}]*\}')


def words_of(text, o):
    para_end = '<$>' in text
    text = text.replace('<->', '.').replace('<~>', '.')
    text = TAG.sub('', text)
    text = ALT.sub(r'\1', text)
    if o['brace_opaque']:
        text = BRACE.sub('#', text)
    else:
        text = text.replace('{', '').replace('}', '')
    if o['apos_drop']:
        text = text.replace("'", '')
    text = text.replace(',', '.' if o['comma_space'] else '')
    toks = [t for t in text.split('.') if t]
    return toks, para_end


def read_pages(path, o):
    pages, cur = [], None
    for raw in open(path, encoding='utf-8', errors='replace'):
        line = raw.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        m = LOC.match(line)
        if m:
            code = m.group(2)
            if cur is None or len(code) < 2 or code[1] != 'P':
                continue
            toks, pe = words_of(m.group(3), o)
            cur['lines'].append((m.group(1), toks, pe))
            continue
        m = HDR.match(line)
        if m:
            lm = re.search(r'\$L=(\S)', m.group(2))
            cur = dict(id=m.group(1), lang=lm.group(1) if lm else '?', lines=[])
            pages.append(cur)
    return pages


def runs_of(word, o):
    """list of (glyph, frame, mark) for one word; unreadable words give none"""
    if '?' in word or (o['at_unreadable'] and '@' in word):
        return []
    out = []
    for g in 'ei':
        rs = re.findall(g + '+', word)
        if not rs:
            continue
        if o['collapse_both']:
            fw = re.sub('e+', 'e', re.sub('i+', 'i', word))
        else:
            fw = re.sub(g + '+', g, word)
        for k, r in enumerate(rs):
            out.append((g, (g, fw, k), 1 if len(r) >= 2 else 0))
    return out


def collect(pages, o):
    """every run in a paragraph line, with its place"""
    R = []
    for p in pages:
        for lid, toks, pe in p['lines']:
            n = len(toks)
            for pos, w in enumerate(toks):
                for g, fr, mk in runs_of(w, o):
                    R.append(dict(page=p['id'], lang=p['lang'], g=g, fr=fr, mk=mk, n=n, pos=pos,
                                  pe=pe, line=lid))
    return R


# ---------------------------------------------------------------- statistic
def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def is_mid(r, o):
    return o['mid_from'] <= r['pos'] <= r['n'] - 2


def is_end(r):
    return r['pos'] == r['n'] - 1


def is_plc(r):
    return r['pos'] == r['n'] // 2


def frame_tables(pool):
    s, c = {}, {}
    for r in pool:
        s[r['fr']] = s.get(r['fr'], 0) + r['mk']
        c[r['fr']] = c.get(r['fr'], 0) + 1
    return s, c


def contributions(R, o, target, lang='B', glyph=None, own_out=False, level_skip=None, excl_page=None):
    """per-run values (res - page level) for target runs; returns (list of (page, val), info)"""
    if excl_page is not None:
        R = [r for r in R if r['page'] != excl_page]
    pool = [r for r in R if is_mid(r, o)]
    fs, fc = frame_tables(pool)
    lvl = {}
    for r in pool:
        if r['lang'] != lang or (glyph and r['g'] != glyph):
            continue
        if level_skip and level_skip(r):
            continue
        a = lvl.setdefault(r['page'], [0.0, 0])
        a[0] += r['mk'] - fs[r['fr']] / fc[r['fr']]
        a[1] += 1
    out, total, unseen, nolevel = [], 0, 0, 0
    sh_obs = sh_exp = 0.0
    for r in R:
        if not target(r) or (glyph and r['g'] != glyph):
            continue
        total += 1
        s, c = fs.get(r['fr'], 0), fc.get(r['fr'], 0)
        if own_out:
            s, c = s - r['mk'], c - 1
        if c <= 0:
            unseen += 1
            continue
        if r['page'] not in lvl:
            nolevel += 1
            continue
        a = lvl[r['page']]
        res = r['mk'] - s / c
        out.append((r['page'], res - a[0] / a[1], r['mk'], s / c))
    return out, dict(total=total, unseen=unseen, nolevel=nolevel)


def summarize(vals):
    if not vals:
        return dict(runs=0, pages=0, D=None, SE=None, p=None)
    pg = {}
    for p, v, _, _ in vals:
        a = pg.setdefault(p, [0.0, 0])
        a[0] += v
        a[1] += 1
    S = sum(a[0] for a in pg.values())
    N = len(vals)
    D = S / N
    m = len(pg)
    loo = [(S - a[0]) / (N - a[1]) for a in pg.values() if N > a[1]]
    se = None
    if len(loo) >= 2:
        mu = sum(loo) / len(loo)
        se = math.sqrt((len(loo) - 1) / len(loo) * sum((x - mu) ** 2 for x in loo))
    return dict(runs=N, pages=m, D=D, SE=se, p=phi(D / se) if se else None,
                share=sum(v[2] for v in vals) / N, expected=sum(v[3] for v in vals) / N,
                lower=D - 1.645 * se if se else None)


def jk_refit(R, o, kw, target):
    """variant V6: delete a page from the pool too"""
    vals, info = contributions(R, o, target, **kw)
    pages = sorted({p for p, *_ in vals})
    D = sum(v[1] for v in vals) / len(vals)
    loo = []
    for p in pages:
        v2, _ = contributions(R, o, target, excl_page=p, **kw)
        loo.append(sum(v[1] for v in v2) / len(v2))
    mu = sum(loo) / len(loo)
    se = math.sqrt((len(loo) - 1) / len(loo) * sum((x - mu) ** 2 for x in loo))
    d = summarize(vals)
    d['SE'], d['p'], d['lower'] = se, phi(D / se), D - 1.645 * se
    return d, info


def main_test(R, o, lang='B', glyph=None, which='end'):
    """which: end = last word of continuing lines (n>=3, no <$>); plc = word n//2; pfinal = <$> lines"""
    if which == 'end':
        tgt = lambda r: r['lang'] == lang and r['n'] >= 3 and not r['pe'] and is_end(r)
        kw = dict(lang=lang, glyph=glyph)
    elif which == 'pfinal':
        tgt = lambda r: r['lang'] == lang and r['n'] >= 3 and r['pe'] and is_end(r)
        kw = dict(lang=lang, glyph=glyph)
    else:
        tgt = lambda r: r['lang'] == lang and r['n'] >= 3 and not r['pe'] and is_plc(r)
        kw = dict(lang=lang, glyph=glyph, own_out=True,
                  level_skip=lambda r: r['n'] >= 3 and not r['pe'] and is_plc(r))
    if o['jk_refit']:
        d, info = jk_refit(R, o, kw, tgt)
    else:
        vals, info = contributions(R, o, tgt, **kw)
        d = summarize(vals)
    d.update(info)
    return d


def full(R, o, with_beside=True):
    out = dict(end=main_test(R, o), placebo=main_test(R, o, which='plc'))
    e, pl = out['end'], out['placebo']
    out['supported'] = bool(e['p'] is not None and e['p'] <= .005 and pl['D'] > e['D'] / 2)
    out['refuted'] = bool(e['lower'] is not None and e['lower'] > -.08)
    if with_beside:
        out['beside'] = {
            'e runs': main_test(R, o, glyph='e'), 'i runs': main_test(R, o, glyph='i'),
            'Currier A': main_test(R, o, lang='A'),
            'paragraph-final B': main_test(R, o, which='pfinal')}
    return out


# ---------------------------------------------------------------- controls
FIXTURE = """#=IVTFF fixture
<f1r>      <! $L=B>
<f1r.1,@P0>       <%>qa.keed.sed.ted.ked
<f1r.2,+P0>       qa.ked.sed.ted.keed
<f1r.3,=P0>       qa.ked.sed.ted<$>
<f2r>      <! $L=B>
<f2r.1,@P0>       <%>qa.keed.sed.ted.ked
<f2r.2,+P0>       qa.keed.sed.ted.ked
<f2r.3,@L0>       qa.ked.zeez.ted.ked
<f3r>      <! $L=A>
<f3r.1,@P0>       <%>qa.keed<->sed,ted.k[e:i]d
"""
# worked by hand (see plan): end D = -59/144, SE = 53/144, 4 runs, 2 pages, 0 unseen;
# placebo D = 0, SE = 1/6, 4 runs, 2 pages
FIXTURE_EXPECT = dict(end=dict(runs=4, pages=2, D=-59 / 144, SE=53 / 144, total=4, unseen=0),
                      placebo=dict(runs=4, pages=2, D=0.0, SE=1 / 6))


def c1_fixture(outdir, o):
    path = os.path.join(outdir, 'fixture_input.txt')
    open(path, 'w').write(FIXTURE)
    R = collect(read_pages(path, o), o)
    res = full(R, o, with_beside=False)
    rows = []
    for part, exp in FIXTURE_EXPECT.items():
        for k, v in exp.items():
            got = res[part][k]
            rows.append((f'C1 fixture {part} {k}', v, got, abs(got - v) < 1e-12))
    return rows, res


def exchange(R, rng):
    """marks exchanged within frame, over every run in a paragraph line"""
    by = {}
    for i, r in enumerate(R):
        by.setdefault(r['fr'], []).append(i)
    R2 = [dict(r) for r in R]
    for idx in by.values():
        ms = [R[i]['mk'] for i in idx]
        rng.shuffle(ms)
        for i, m in zip(idx, ms):
            R2[i]['mk'] = m
    return R2


def plant(R, rng, frac=0.10):
    ends = [r for r in R if r['lang'] == 'B' and r['n'] >= 3 and not r['pe'] and is_end(r)]
    longs = [r for r in ends if r['mk'] == 1]
    for r in rng.sample(longs, min(len(longs), round(frac * len(ends)))):
        r['mk'] = 0
    return R


def c234(path, o, ncopy=100, nplant=20):
    R = collect(read_pages(path, o), o)
    rng = random.Random('892:null:' + os.path.basename(path))
    un = []
    for _ in range(ncopy):
        c = full(exchange(R, rng), o, with_beside=False)
        un.append(c)
    pl = []
    for _ in range(nplant):
        c = full(plant(exchange(R, rng), rng), o, with_beside=False)
        pl.append(c)
    f = lambda L, k: sum(1 for c in L if c[k])
    mean = lambda L: sum(c['end']['D'] for c in L) / len(L)
    return dict(copies=ncopy, unplanted_supported=f(un, 'supported'), unplanted_refuted=f(un, 'refuted'),
                unplanted_meanD=mean(un), plant_copies=nplant, plant_supported=f(pl, 'supported'),
                plant_meanD=mean(pl))


# ---------------------------------------------------------------- run
def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def run_score(ivtff, o):
    res = {}
    for tag, fn in (('ZL', ZL), ('IT', IT)):
        path = os.path.join(ivtff, fn)
        R = collect(read_pages(path, o), o)
        r = full(R, o)
        r['sha256'] = sha(path)
        r['nruns_all'] = len(R)
        res[tag] = r
    return res


def main():
    ivtff, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'all'
    os.makedirs(out, exist_ok=True)
    o = dict(PRIMARY)
    if mode in ('fixture', 'controls', 'all'):
        rows, res = c1_fixture(out, o)
        json.dump(dict(rows=rows, res=res), open(f'{out}/c1_fixture.json', 'w'), indent=1)
        for r in rows:
            print(r)
        if not all(r[3] for r in rows):
            print('C1 FAILED'); sys.exit(2)
    if mode in ('controls', 'all'):
        c = {tag: c234(os.path.join(ivtff, fn), o) for tag, fn in (('ZL', ZL), ('IT', IT))}
        c['repeat'] = None
        json.dump(c, open(f'{out}/c234_controls.json', 'w'), indent=1)
        print(json.dumps(c, indent=1))
    if mode in ('score', 'all'):
        a = run_score(ivtff, o)
        b = run_score(ivtff, o)
        a['determinism'] = 'identical' if json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) else 'DIFFERS'
        json.dump(a, open(f'{out}/recount.json', 'w'), indent=1)
        for t in ('ZL', 'IT'):
            e, p = a[t]['end'], a[t]['placebo']
            print(t, e['runs'], e['pages'], e['total'], e['unseen'], e['D'], e['SE'], e['p'], '| plc', p['runs'], p['D'], p['SE'], p['p'])
        print(a['determinism'])
    if mode in ('variants', 'all'):
        V = {}
        for name, ch in (('V1 comma joins', dict(comma_space=False)), ('V2 mid from 0', dict(mid_from=0)),
                         ('V3 collapse both', dict(collapse_both=True)),
                         ('V4 braces opaque', dict(brace_opaque=True)),
                         ('V5 @ unreadable', dict(at_unreadable=True)),
                         ('V6 jackknife refit', dict(jk_refit=True)),
                         ('V7 apostrophe dropped', dict(apos_drop=True))):
            oo = dict(PRIMARY); oo.update(ch)
            V[name] = {}
            for tag, fn in (('ZL', ZL), ('IT', IT)):
                R = collect(read_pages(os.path.join(ivtff, fn), oo), oo)
                V[name][tag] = full(R, oo, with_beside=False)
        json.dump(V, open(f'{out}/variants.json', 'w'), indent=1)
        for n, v in V.items():
            for t in ('ZL', 'IT'):
                e, p = v[t]['end'], v[t]['placebo']
                print(n, t, e['runs'], e['total'], e['unseen'], round(e['D'], 4), round(e['SE'], 4), round(e['p'], 4), '| plc', p['runs'], round(p['D'], 4), round(p['p'], 3))


if __name__ == '__main__':
    main()
