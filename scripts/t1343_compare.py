"""T1343 judged pass under the reviewed code's conventions, with one toggle per unstated step.
usage: t1343_compare.py DL REPO OUT"""
import csv, json, math, random, re, sys
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1343_recount as R  # noqa: E402
from t1010_recount import PCG64  # noqa: E402

PAGE = re.compile(r'^<(f\d+[rv]\d?)>\s*<!(.*)>')
LOCUS = re.compile(r'^<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')
ANYPAGE = re.compile(r'^<(f[0-9A-Za-z]+)>\s*<!(.*)>')
ANYLOCUS = re.compile(r'^<(f[0-9A-Za-z]+)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')
DRAWS, SHUFFLES = 1000, 2000

REVIEWED = dict(rv_pages=True, at_opens=True, close_at_end=False, tilde_joins=True, az_words=True,
                drop_empty=True, bare_brackets=True, exact_e=True, later_fallback=True, linear_pct=True)
STEPS = [
    ('rv_pages', 'Pages read', 'only f<n>r/v names, so fRos is skipped', 'every page name with $L'),
    ('at_opens', 'Paragraph start', '<%>, the @ locus marker or a new page', '<%> or a new page'),
    ('close_at_end', 'Paragraph end', '<$> is ignored', '<$> closes the paragraph'),
    ('tilde_joins', '<~> gap', 'removed, so the two words join', 'splits words'),
    ('az_words', 'Line opening', 'first glyph of the first word made only of a-z', 'first glyph of the first word'),
    ('drop_empty', 'Line with no such word', 'line removed, with its paragraph mark', 'line kept, forms no pair'),
    ('bare_brackets', '[x] without a colon', 'brackets removed', 'left in place'),
    ('exact_e', 'O/E denominator', 'exact within-page shuffle expectation', 'mean of the 2,000 shuffles'),
    ('later_fallback', 'Chain row never seen', "group's openings of non-first lines", "all the group's openings"),
    ('linear_pct', '95th percentile', 'linear interpolation (numpy default)', 'order statistic floor(0.95 N)'),
]


def load(path, c):
    pages = {'A': [], 'B': []}
    lang, sec, byname = {}, {}, {}
    pre, lre = (PAGE, LOCUS) if c['rv_pages'] else (ANYPAGE, ANYLOCUS)
    closed = set()
    for raw in open(path, encoding='utf-8'):
        h = pre.match(raw)
        if h:
            var = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
            lang[h[1]], sec[h[1]] = var.get('L'), var.get('I', '?')
            continue
        m = lre.match(raw.rstrip('\n'))
        if not m or lang.get(m[1]) not in pages:
            continue
        name = m[1]
        t = m[4]
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]' if c['bare_brackets'] else r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = t.replace('<->', '.')
        if not c['tilde_joins']:
            t = t.replace('<~>', '.')
        start = '<%>' in t or (c['at_opens'] and m[3] == '@')
        end = '<$>' in t
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        words = [w for w in re.split(r'[.\s]+', t) if w]
        if c['az_words']:
            words = [w for w in words if re.fullmatch(r'[a-z]+', w)]
        else:
            words = [w.replace("'", '') for w in words]
        g = R.TOK.match(words[0]) if words else None
        if g is None and c['drop_empty']:
            continue
        p = byname.get(name)
        if p is None:
            p = byname[name] = {'name': name, 'sec': sec[name], 'paras': []}
            pages[lang[name]].append(p)
        if start or not p['paras'] or name in closed:
            p['paras'].append([])
            closed.discard(name)
        p['paras'][-1].append(g[0] if g else None)
        if end and c['close_at_end']:
            closed.add(name)
    return pages


def e_exact(pageparas, k):
    e = Fraction(0)
    for paras in pageparas:
        o = [x for q in paras for x in q if x is not None]
        n = len(o)
        if n > 1:
            e += Fraction(len(R.pairs(paras, k)) * sum(v * (v - 1) for v in Counter(o).values()), n * (n - 1))
    return e


def pct(s, q, linear):
    if not linear:
        return R.quantile(s, q)
    h = Fraction(round(q * 1_000_000), 1_000_000) * (len(s) - 1)
    i = int(h)
    j = min(i + 1, len(s) - 1)
    return s[i] + (h - i) * (s[j] - s[i])


def se_pct(vals, q):
    s = sorted(vals)
    h = math.sqrt(q * (1 - q) / len(s))
    return float(R.quantile(s, q + h) - R.quantile(s, q - h)) / 2


def chain_model(pages, later_fallback):
    model = {}
    for p in pages:
        m = model.setdefault(p['group'], {'next': {}, 'first': [], 'later': [], 'all': []})
        for q in p['paras']:
            for i, x in enumerate(q):
                if x is not None:
                    m['all'].append(x)
                    m['first' if i == 0 else 'later'].append(x)
            for a, b in R.pairs([q], 1):
                m['next'].setdefault(a, []).append(b)
    for m in model.values():
        m['empty'] = (m['later'] if later_fallback else m['all']) or m['all']
        m['first'] = m['first'] or m['all']
    return model


def gen_stdlib(pages, model, rng):
    out = []
    for p in pages:
        m = model[p['group']]
        paras = []
        for q in p['paras']:
            g, prev = [], None
            for i, x in enumerate(q):
                prev = rng.choice(m['first'] if i == 0 else m['next'].get(prev) or m['empty'])
                g.append(None if x is None else prev)
            paras.append(g)
        out.append(paras)
    return out


def numpy_replay(pages):
    """Returns a generator of the reviewed code's own chain draws (numpy default_rng stream)."""
    cnt = Counter(x for p in pages for q in p['paras'] for x in q)
    alpha = sorted(cnt, key=lambda g: (-cnt[g], g))

    def cum(items):
        c = Counter(items)
        tot = float(sum(c.values()))
        out = [min(v, 1.0) for v in accumulate(c[g] / tot for g in alpha)]
        out[-1] = 2.0
        return out

    tables = {}
    for g, m in chain_model(pages, True).items():
        tables[g] = (cum(m['first']), {a: cum(m['next'].get(a) or m['empty']) for a in alpha})

    nlines = sum(len(q) for p in pages for q in p['paras'])

    def draw(rng):
        out = []
        u01 = iter(rng.random(nlines))
        for p in pages:
            first, nxt = tables[p['group']]
            paras = []
            for q in p['paras']:
                new, prev = [], None
                for i in range(len(q)):
                    u = next(u01)
                    row = first if i == 0 else nxt[prev]
                    n = 0
                    while u > row[n]:
                        n += 1
                    prev = alpha[n]
                    new.append(prev)
                paras.append(new)
            out.append(paras)
        return out
    return draw


def draw_oe(pages, gen, exact_denom):
    """Lag 1-4 O/E for the whole language and lag 2 per group, exact."""
    out = {}
    for k in R.LAGS:
        out[k] = Fraction(R.same([q for p in gen for q in p], k)) / e_exact(gen, k)
    for g in sorted({p['group'] for p in pages}):
        sub = [paras for p, paras in zip(pages, gen) if p['group'] == g]
        out[g] = Fraction(R.same([q for p in sub for q in p], 2)) / e_exact(sub, 2)
    return out


def summary(vals, linear):
    s = sorted(vals)
    fl = [float(v) for v in s]
    mean, sd = R.stats(fl)
    return dict(mean=mean, sd=sd, lo=pct(s, .025, linear), hi=pct(s, .975, linear), p95=pct(s, .95, linear),
                se_mean=sd / math.sqrt(len(s)), se_lo=se_pct(fl, .025), se_hi=se_pct(fl, .975), se_p95=se_pct(fl, .95))


def evaluate(pages, c, gens):
    """gens: callable returning one chain dataset per call."""
    paras = [q for p in pages for q in p['paras']]
    sh, shsec = R.shuffle_null(pages, SHUFFLES, 630)
    draws = [draw_oe(pages, gens(), True) for _ in range(DRAWS)]
    groups = sorted({p['group'] for p in pages})
    res = {'lags': {}, 'sections': {}, 'lines': sum(map(len, paras))}
    for k in R.LAGS:
        o = R.same(paras, k)
        mean, sd = R.stats(sh[k])
        ex = e_exact([p['paras'] for p in pages], k)
        oe = Fraction(o) / ex if c['exact_e'] else o / Fraction(sum(sh[k]), SHUFFLES)
        s = sorted(sh[k])
        ch = summary([d[k] for d in draws], c['linear_pct'])
        res['lags'][k] = dict(pairs=len(R.pairs(paras, k)), same=o, exact_e=float(ex), oe=oe,
                              se_oe=float(oe) * sd / (mean * math.sqrt(SHUFFLES)),
                              sh_mean=mean / float(ex), sh_lo=R.quantile(s, .025) / float(ex), sh_hi=R.quantile(s, .975) / float(ex),
                              sh_se_mean=sd / math.sqrt(SHUFFLES) / float(ex),
                              sh_se_lo=se_pct(sh[k], .025) / float(ex), sh_se_hi=se_pct(sh[k], .975) / float(ex),
                              chain=ch, above=oe > ch['p95'], at_or_above=sum(d[k] >= oe for d in draws))
    for g in groups:
        sub = [p for p in pages if p['group'] == g]
        q = [q for p in sub for q in p['paras']]
        oe = Fraction(R.same(q, 2)) / e_exact([p['paras'] for p in sub], 2)
        ch = summary([d[g] for d in draws], c['linear_pct'])
        res['sections'][g] = dict(oe=oe, chain=ch, above=oe > ch['p95'])
    res['adjacent'] = sum(len(R.pairs([[x for q in p['paras'] for x in q]], 1)) for p in pages)
    every = [[[x for q in p['paras'] for x in q]] for p in pages]
    flat = [q for p in every for q in p]
    res['lag1_all'] = float(R.same(flat, 1) / e_exact(every, 1))
    return res


def reading(c, path, seed=6301):
    out = {}
    for lang, pages in load(path, c).items():
        R.set_groups(pages, 150)
        rng = random.Random(seed)
        model = chain_model(pages, c['later_fallback'])
        out[lang] = evaluate(pages, c, lambda: gen_stdlib(pages, model, rng))
    return out


def language_chain(path, replay):
    out = {}
    for lang, pages in load(path, REVIEWED).items():
        for p in pages:
            p['group'] = 'all'
        if replay:
            rng, f = PCG64(6302), numpy_replay(pages)
            gens = lambda: f(rng)
        else:
            rng, model = random.Random(6302), chain_model(pages, True)
            gens = lambda: gen_stdlib(pages, model, rng)
        oe = []
        for _ in range(DRAWS):
            g = gens()
            oe.append(Fraction(R.same([q for p in g for q in p], 2)) / e_exact(g, 2))
        out[lang] = summary(oe, True)
    return out


def spread(path, seeds):
    """Lag-2 chain p95 and tail count over further seeds, floats."""
    out = {}
    for lang, pages in load(path, REVIEWED).items():
        R.set_groups(pages, 150)
        model = chain_model(pages, True)
        paras = [q for p in pages for q in p['paras']]
        obs = R.same(paras, 2) / R.expected([p['paras'] for p in pages], 2)
        p95s, means, tail = [], [], 0
        for seed in seeds:
            rng = random.Random(seed)
            v = []
            for _ in range(DRAWS):
                gen = gen_stdlib(pages, model, rng)
                v.append(R.same([q for p in gen for q in p], 2) / R.expected(gen, 2))
            tail += sum(x >= obs for x in v)
            means.append(sum(v) / len(v))
            p95s.append(float(pct(sorted(v), .95, True)))
        out[lang] = dict(obs=obs, seeds=len(seeds), mean_min=min(means), mean_max=max(means), p95_min=min(p95s),
                         p95_max=max(p95s), seeds_above=sum(obs > p for p in p95s), tail_share=tail / (DRAWS * len(seeds)))
    return out


def targets(repo):
    lines = (repo / 'results/t630/t630.md').read_text(encoding='utf-8').splitlines()
    lag, sec, lan = {}, {}, {}
    for n, s in enumerate(lines, 1):
        c = [x.strip() for x in s.strip('|').split('|')]
        if len(c) == 9 and c[0] in 'AB' and c[1].isdigit():
            lo, hi = c[4].split('(')[1].rstrip(')').split('-')
            clo, chi = c[6].split('-')
            lag[c[0], int(c[1])] = dict(line=n, pairs=c[2], oe=c[3], sh_mean=c[4].split()[0], sh_lo=lo, sh_hi=hi,
                                        mean=c[5], lo=clo, hi=chi, p95=c[7], above=c[8].split()[0])
        elif len(c) == 5 and c[0] in 'AB':
            m = re.match(r'([\d.]+) \(([\d.]+)\)', c[3])
            sec[c[0], c[1 + 0]] = dict(line=n, oe=c[2], mean=m[1], p95=m[2], above=c[4])
        elif len(c) == 4 and c[0] in 'AB':
            m = re.match(r'([\d.]+) \(([\d.]+)\)', c[2])
            lan[c[0]] = dict(line=n, oe=c[1], mean=m[1], p95=m[2], above=c[3])
    ctl = (repo / 'results/t630/controls.md').read_text(encoding='utf-8').splitlines()
    cal, adj = {}, {}
    for n, s in enumerate(ctl, 1):
        c = [x.strip() for x in s.strip('|').split('|')]
        if len(c) == 5 and c[0] in 'AB' and c[1] in '1234' and c[1]:
            cal[c[0], int(c[1])] = dict(line=n, exact=c[3])
        if len(c) == 5 and c[0] == 'adjacent same-page pairs':
            adj[c[1]] = dict(line=n, n=c[2])
        if len(c) == 5 and c[0].startswith('lag-1 same-opening'):
            adj.setdefault(c[1] + 'oe', dict(line=n, n=c[3]))
    return lag, sec, lan, cal, adj


def checks(judged, lc, repo):
    lag, sec, lan, cal, adj = targets(repo)
    rows = []

    def add(row, decides, lang, what, target, own, se, file, line, kind='draw'):
        if kind == 'exact':
            tol, ok = 0, str(own) == target
            shown = own
        elif kind == 'round':
            places = len(target.split('.')[1])
            tol = .5 * 10 ** -places
            ok = abs(float(own) - float(target)) <= tol + 1e-12
            shown = f'{float(own):.{places + 2}f}'
        else:
            tol = 4 * math.sqrt(2) * se + .0005
            ok = abs(float(own) - float(target)) <= tol
            shown = f'{float(own):.5f}'
        digits = ''
        if kind != 'exact':
            digits = 'yes' if f"{float(own):.{len(target.split('.')[1])}f}" == target else 'no'
        rows.append(dict(row=row, deciding=decides, lang=lang, value=what, t630=target, own=shown,
                         se_own='' if se is None else f'{se:.5f}', tolerance=f'{tol:.5f}', same_digits=digits,
                         verdict='match' if ok else 'FAIL', case='' if ok else f'{file}:{line}'))

    md, cm = 'results/t630/t630.md', 'results/t630/controls.md'
    for lang in 'AB':
        for k in R.LAGS:
            t, v = lag[lang, k], judged[lang]['lags'][k]
            d = k == 2
            tag = (lambda i: f'D{i}') if d else (lambda i: 'support')
            n = dict(deciding='yes' if d else 'no')['deciding']
            add(tag(1), n, lang, f'lag {k} pairs', t['pairs'], v['pairs'], None, md, t['line'], 'exact')
            add(tag(2), n, lang, f'lag {k} O/E', t['oe'], v['oe'], v['se_oe'], md, t['line'])
            add(tag(3), n, lang, f'lag {k} chain mean', t['mean'], v['chain']['mean'], v['chain']['se_mean'], md, t['line'])
            add(tag(4), n, lang, f'lag {k} chain p95', t['p95'], v['chain']['p95'], v['chain']['se_p95'], md, t['line'])
            add(tag(5), n, lang, f'lag {k} above p95', t['above'], 'yes' if v['above'] else 'no', None, md, t['line'], 'exact')
            add('support', 'no', lang, f'lag {k} O/E rounded', t['oe'], v['oe'], None, md, t['line'], 'round')
            add('support', 'no', lang, f'lag {k} shuffle mean', t['sh_mean'], v['sh_mean'], v['sh_se_mean'], md, t['line'])
            for key, src in (('sh_lo', 'sh_se_lo'), ('sh_hi', 'sh_se_hi')):
                add('support', 'no', lang, f'lag {k} shuffle {key[3:]}', t[key], v[key], v[src], md, t['line'])
            for key in ('lo', 'hi'):
                add('support', 'no', lang, f'lag {k} chain {key}', t[key], v['chain'][key], v['chain']['se_' + key], md, t['line'])
            c = cal[lang, k]
            add('support', 'no', lang, f'lag {k} exact E', c['exact'], v['exact_e'], None, cm, c['line'], 'round')
        add('support', 'no', lang, 'adjacent same-page pairs', adj[lang]['n'], judged[lang]['adjacent'], None, cm, adj[lang]['line'], 'exact')
        add('support', 'no', lang, 'lag-1 all-pairs O/E', adj[lang + 'oe']['n'], judged[lang]['lag1_all'], None, cm, adj[lang + 'oe']['line'], 'round')
        names = {g for g in judged[lang]['sections']}
        for (l, g), t in sec.items():
            if l != lang:
                continue
            if g not in names:
                add('support', 'no', lang, f'section {g} present', 'yes', 'no', None, md, t['line'], 'exact')
                continue
            v = judged[lang]['sections'][g]
            add('support', 'no', lang, f'section {g} O/E', t['oe'], v['oe'], None, md, t['line'], 'round')
            add('support', 'no', lang, f'section {g} chain mean', t['mean'], v['chain']['mean'], v['chain']['se_mean'], md, t['line'])
            add('support', 'no', lang, f'section {g} chain p95', t['p95'], v['chain']['p95'], v['chain']['se_p95'], md, t['line'])
            add('support', 'no', lang, f'section {g} above', t['above'], str(bool(v['above'])), None, md, t['line'], 'exact')
        t, v = lan[lang], lc[lang]
        add('support', 'no', lang, 'language-only chain mean', t['mean'], v['mean'], v['se_mean'], md, t['line'])
        add('support', 'no', lang, 'language-only chain p95', t['p95'], v['p95'], v['se_p95'], md, t['line'])
        add('support', 'no', lang, 'language-only above', t['above'], str(judged[lang]['lags'][2]['oe'] > v['p95']), None, md, t['line'], 'exact')
    f713 = dict(A=('1.18', '1.42'), B=('1.11', '1.14'))
    for lang, (oe, p95) in f713.items():
        t = lag[lang, 2]
        add('F713', 'yes', lang, 'F713 O/E rounds T630', oe, t['oe'], None, md, t['line'], 'round')
        add('F713', 'yes', lang, 'F713 p95 rounds T630', p95, t['p95'], None, md, t['line'], 'round')
    return rows


def brief(res, lang):
    v = res[lang]['lags'][2]
    return [v['pairs'], f"{float(v['oe']):.5f}", f"{v['chain']['mean']:.5f}", f"{float(v['chain']['p95']):.5f}",
            'yes' if v['above'] else 'no']


def write_csv(path, rows, head):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)


def plain(x):
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, Fraction):
        return float(x)
    return x


def main(dl, repo, out):
    R.below_normal()
    path = dl + '/ZL3b-n.txt'
    judged = reading(REVIEWED, path)

    replay = {}
    for lang, pages in load(path, REVIEWED).items():
        R.set_groups(pages, 150)
        rng, f = PCG64(6301), numpy_replay(pages)
        replay[lang] = evaluate(pages, REVIEWED, lambda: f(rng))
    lc, lcr = language_chain(path, False), language_chain(path, True)
    rows = checks(judged, lc, Path(repo))
    write_csv(out + '/checks.csv', [list(r.values()) for r in rows], list(rows[0]))
    rrows = checks(replay, lcr, Path(repo))
    write_csv(out + '/replay_checks.csv', [list(r.values()) for r in rrows], list(rrows[0]))

    head = ['step', 'reviewed (judged)', 'blind choice', 'lang', 'lag-2 pairs', 'O/E', 'chain mean', 'chain p95', 'above']
    un = [['none (judged reading)', '', '', l] + brief(judged, l) for l in 'AB']
    for key, name, mine, other in STEPS:
        alt = reading(dict(REVIEWED, **{key: not REVIEWED[key]}), path)
        un += [[name, mine, other, l] + brief(alt, l) for l in 'AB']
    alt = reading({key: not v for key, v in REVIEWED.items()}, path)
    un += [['all steps flipped', '', '', l] + brief(alt, l) for l in 'AB']
    write_csv(out + '/unstated.csv', un, head)
    sp = spread(path, range(1, 21))

    with open(out + '/judged.json', 'w', newline='\n') as f:
        json.dump(plain(dict(judged=judged, replay=replay, language_chain=lc, spread=sp)), f, indent=1, sort_keys=True)
        f.write('\n')
    for name, rs in (('judged', rows), ('replay', rrows)):
        d = [r for r in rs if r['deciding'] == 'yes']
        print(name, len(rs), 'rows,', sum(r['verdict'] == 'FAIL' for r in rs), 'fail;', len(d), 'deciding,',
              sum(r['verdict'] == 'FAIL' for r in d), 'fail;', sum(r['same_digits'] == 'yes' for r in rs), 'of',
              sum(r['same_digits'] != '' for r in rs), 'values equal to the printed digit')
        for r in rs:
            if r['verdict'] == 'FAIL' or (name == 'judged' and r['deciding'] == 'yes'):
                print('  ', ' | '.join(str(v) for v in r.values()))
    for r in un:
        print(r[0], r[3:])
    print(json.dumps(sp))


if __name__ == '__main__':
    main(*sys.argv[1:4])
