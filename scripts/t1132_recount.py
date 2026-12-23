"""T1132: independent recount of T883's two fRos call changes (T784 pair count, T856/T841 short count).

usage: python3 -I -B t1132_recount.py IVTFF_FILE T784_SCORE_JSON OUTDIR [convention-flags]
Standard library only. Does not import or read the reviewed scripts.
"""
import sys, re, json, csv, random, os
from collections import Counter, defaultdict

HDR = re.compile(r'^<([^.>\s]+)>\s+<!(.*)>\s*$')
LOC = re.compile(r'^<([^.>\s]+)\.(\d+)[a-z]?,(.)(.)(.)>\s*(.*)$')
NUMERIC = re.compile(r'^f\d+[rv]\d*$')


def load(lines):
    """pages: ordered dict name -> {'h': {var: val}, 'loci': [(num, indicator, ltype, sub, text)]}"""
    pages = {}
    cur = None
    for ln, raw in enumerate(lines, 1):
        raw = raw.rstrip('\n')
        if not raw or raw.startswith('#'):
            continue
        m = HDR.match(raw)
        if m:
            cur = m.group(1)
            pages[cur] = {'h': dict(re.findall(r'\$(\w)=(\S+)', m.group(2))), 'loci': []}
            continue
        m = LOC.match(raw)
        if m and m.group(1) in pages:
            pages[m.group(1)]['loci'].append((int(m.group(2)), m.group(3), m.group(4), m.group(5), m.group(6), ln))
    return pages


def page_ok(name, mode):
    if mode == 'header':
        return True
    if mode == 'numeric':
        return bool(NUMERIC.match(name))
    if mode == 'numeric+fRos':
        return bool(NUMERIC.match(name)) or name == 'fRos'
    raise ValueError(mode)


def paragraphs(pages, mode, split='explicit', lineno=None):
    """list of (page, first_locus_num, [texts])"""
    out = []
    for name, p in pages.items():
        if not page_ok(name, mode):
            continue
        cur = None
        prev_end = True
        for (num, ind, lt, sub, text, ln) in p['loci']:
            if lt != 'P':
                continue
            start = '<%>' in text
            if split in ('nostart', 'none'):
                start = False
            if cur is None or start or prev_end:
                cur = [name, num, [], ln, []]
                out.append(cur)
            cur[2].append(text)
            cur[4].append(ln)
            prev_end = ('<$>' in text) and split not in ('noend', 'none')
    return out


def units_empty(text):
    t = re.sub(r'<[^>]*>', '', text)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('{', '').replace('}', '')
    t = re.sub(r'[.,\s]', '', t)
    return t == ''


def t856_counts(paras, pages, ab=True):
    short = empty = kept = edges = 0
    keptlist = []
    for name, first, lines, *_ in paras:
        if ab and pages[name]['h'].get('L') not in ('A', 'B'):
            continue
        inter = lines[1:-1]
        if len(inter) < 4:
            short += 1
            continue
        if any(units_empty(t) for t in inter):
            empty += 1
            continue
        kept += 1
        edges += len(inter) - 1
        keptlist.append((name, first, len(inter)))
    return dict(short=short, empty=empty, kept=kept, edges=edges), keptlist


def t784_sample(paras, pages, qfilter=True, hfilter=True, strict=False):
    bypage = defaultdict(list)
    for name, first, lines, *_ in paras:
        if strict and not ('<%>' in lines[0] and '<$>' in lines[-1]):
            continue
        bypage[name].append(len(lines))
    used = {}
    for name, sizes in bypage.items():
        h = pages[name]['h']
        if hfilter and h.get('H') not in ('1', '2', '3', '4', '5'):
            continue
        if h.get('L') not in ('A', 'B'):
            continue
        if qfilter and h.get('Q') == 'T':
            continue
        if len(sizes) < 2:
            continue
        used[name] = sizes
    return used


def eq_counts(sizes_by_page, names=None):
    e1 = n1 = e2 = n2 = 0
    for name, s in sizes_by_page.items():
        if names is not None and name not in names:
            continue
        for a, b in zip(s, s[1:]):
            n1 += 1
            e1 += a == b
        for a, b in zip(s, s[2:]):
            n2 += 1
            e2 += a == b
    return dict(pairs=n1, lag1=e1, pairs2=n2, lag2=e2)


def pools(used, pages, base):
    d = defaultdict(list)
    for name, s in used.items():
        h = pages[name]['h']
        key = (h['H'], h['L'], h.get('I', ''))
        if base == 2:
            key += (sum(s) // 3,)
        d[key].append(name)
    return d


def exact_null(used, pages, base):
    tot = 0.0
    alone = 0
    for key, names in pools(used, pages, base).items():
        if len(names) == 1:
            alone += 1
        sizes = [x for n in names for x in used[n]]
        N = len(sizes)
        c = Counter(sizes)
        p = sum(v * (v - 1) for v in c.values()) / (N * (N - 1))
        tot += p * sum(len(used[n]) - 1 for n in names)
    return tot, alone, len(pools(used, pages, base))


def mc_draws(used, pages, base, ndraw, rng):
    pl = list(pools(used, pages, base).values())
    res = []
    for _ in range(ndraw):
        tot = 0
        for names in pl:
            sizes = [x for n in names for x in used[n]]
            rng.shuffle(sizes)
            i = 0
            for n in names:
                k = len(used[n])
                seg = sizes[i:i + k]
                i += k
                tot += sum(a == b for a, b in zip(seg, seg[1:]))
        res.append(tot)
    return res


def replay_bar(used, pages, base, seed=784, nrun=20):
    """20 unplanted bases of T784's stated procedure; pools drawn in sorted key order, pages in file order."""
    rng = random.Random(seed)
    pl = pools(used, pages, base)
    order = sorted(pl)
    vals = []
    for _ in range(nrun):
        new = {}
        for k in order:
            names = pl[k]
            sizes = [x for n in names for x in used[n]]
            rng.shuffle(sizes)
            i = 0
            for n in names:
                new[n] = sizes[i:i + len(used[n])]
                i += len(used[n])
        vals.append(sum(a == b for sz in new.values() for a, b in zip(sz, sz[1:])))
    return pct95(vals), sum(vals) / nrun


def pct95(v):
    s = sorted(v)
    x = 0.95 * (len(s) - 1)
    lo = int(x)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (x - lo)


def call(cells, bars, gates):
    """T784's call function. cells: name -> lag1; bars[name][base]; gates[name][base] bool."""
    def present(c, b):
        return cells[c] > bars[c][b]
    if not all(gates['pooled'][b] for b in (1, 2)):
        return 'untestable'
    if not present('pooled', 1):
        return 'absent'
    if not present('pooled', 2):
        return 'page scale'
    ok = [h for h in ('1/A', '2/B') if all(gates[h][b] for b in (1, 2)) and present(h, 1) and present(h, 2)]
    if len(ok) == 2:
        return 'planned blocks'
    if len(ok) == 1:
        return "one hand's"
    return 'untestable'


TOY = """<f1r>      <! $Q=A $P=A $I=T $L=A $H=1>
<f1r.1,@P0>       <%>aa.bb
<f1r.2,+P0>       cc<$>
<f1r.3,*P0>       <%>aa
<f1r.4,=P0>       bb<$>
<f1r.5,*P0>       <%>aa
<f1r.6,+P0>       bb
<f1r.7,+P0>       cc
<f1r.8,+P0>       dd
<f1r.9,+P0>       ee
<f1r.10,=P0>      ff<$>
<fRos>     <! $Q=N $P=D $I=C $L=B $H=4>
<fRos.1,@Pb>      <%>aa
<fRos.2,+Pb>      bb<$>
<fRos.3,@Pb>      <%>aa
<fRos.4,+Pb>      bb<$>
<f2r>      <! $Q=T $P=A $I=T $L=A $H=1>
<f2r.1,@P0>       <%>aa
<f2r.2,+P0>       bb<$>
<f2r.3,@P0>       <%>aa
<f2r.4,+P0>       bb<$>
"""


def selftest():
    pages = load(TOY.splitlines())
    errs = []
    base = paragraphs(pages, 'numeric')
    sizes = [len(p[2]) for p in base]
    if sizes != [2, 2, 6, 2, 2]:
        errs.append(('sizes', sizes))
    used = t784_sample(base, pages)
    c = eq_counts(used)
    if c != dict(pairs=2, lag1=1, pairs2=1, lag2=0) and c != dict(pairs=2, lag1=1, pairs2=1, lag2=0):
        errs.append(('eq', c))
    if t784_sample(base, pages, qfilter=False).keys() != {'f1r', 'f2r'}:
        errs.append(('qfilter-off', 0))
    full = paragraphs(pages, 'numeric+fRos')
    c2 = eq_counts(t784_sample(full, pages))
    if c2 != dict(pairs=3, lag1=2, pairs2=1, lag2=0):
        errs.append(('eq+fRos', c2))
    s, _ = t856_counts(base, pages)
    if s != dict(short=4, empty=0, kept=1, edges=3):
        errs.append(('t856', s))
    s2, _ = t856_counts(full, pages)
    if s2['short'] != 6:
        errs.append(('t856+fRos', s2))
    # mutants must differ
    mut = paragraphs(pages, 'numeric', split='none')
    if [len(p[2]) for p in mut] == sizes:
        errs.append(('mutant none not detected', 0))
    if eq_counts(t784_sample(base, pages, qfilter=False)) == c:
        errs.append(('mutant noQ not detected', 0))
    if t856_counts(base, pages, ab=False)[0] != s and False:
        pass
    # call function control
    bars = {'pooled': {1: 37.5, 2: 43.45}, '1/A': {1: 23.2, 2: 30.0}, '2/B': {1: 17.0, 2: 14.15}}
    gates = {k: {1: True, 2: True} for k in bars}
    if call({'pooled': 43, '1/A': 29, '2/B': 14}, bars, gates) != 'page scale':
        errs.append(('call page scale', 0))
    if call({'pooled': 44, '1/A': 29, '2/B': 14}, bars, gates) != 'untestable':
        errs.append(('call untestable', 0))
    if call({'pooled': 50, '1/A': 31, '2/B': 18}, bars, gates) != 'planned blocks':
        errs.append(('call planned', 0))
    if call({'pooled': 50, '1/A': 31, '2/B': 14}, bars, gates) != "one hand's":
        errs.append(('call one hand', 0))
    if call({'pooled': 30, '1/A': 31, '2/B': 14}, bars, gates) != 'absent':
        errs.append(('call absent', 0))
    # exact null: pool of sizes [2,2,3,3] over one page-pair
    toy_used = {'a': [2, 2], 'b': [3, 3]}
    toy_pages = {'a': {'h': {'H': '1', 'L': 'A', 'I': 'T'}}, 'b': {'h': {'H': '1', 'L': 'A', 'I': 'T'}}}
    m, _, _ = exact_null(toy_used, toy_pages, 1)
    # 2 pairs, p = (2+2)/12 = 1/3
    if abs(m - 2 / 3) > 1e-12:
        errs.append(('exact null', m))
    return errs


def main(ivtff, score, out):
    os.makedirs(out, exist_ok=True)
    errs = selftest()
    with open(os.path.join(out, 'controls.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['control', 'result'])
        w.writerow(['selftest (toy counts, mutants, call function, exact null)', 'fail ' + str(errs) if errs else 'pass'])
    if errs:
        print('selftest FAILED', errs)
        sys.exit(1)
    with open(ivtff, encoding='utf-8') as f:
        pages = load(f)
    st = json.load(open(score))
    bars = {c: {1: st['cells'][c]['base1']['bar'], 2: st['cells'][c]['base2']['bar']} for c in st['cells']}
    gates = {c: {1: st['cells'][c]['base1']['gate'], 2: st['cells'][c]['base2']['gate']} for c in st['cells']}
    rows = []

    def chk(cid, text, expected, got, case=''):
        rows.append((cid, text, str(expected), str(got), 'pass' if str(expected) == str(got) else 'FAIL', case))

    results = {}
    for tag, pm in (('without', 'numeric'), ('with', 'numeric+fRos'), ('header', 'header')):
        paras = paragraphs(pages, pm)
        r = {}
        for strict in (False, True):
            used = t784_sample(paras, pages, strict=strict)
            cells = {'pooled': eq_counts(used)}
            for cell, (h, l) in (('1/A', ('1', 'A')), ('2/B', ('2', 'B'))):
                cells[cell] = eq_counts(used, {n for n in used if pages[n]['h']['H'] == h and pages[n]['h']['L'] == l})
            r[strict] = (used, cells)
        s856, kept = t856_counts(paras, pages)
        results[tag] = (paras, r, s856)

    # T784 under the strict convention (paragraph runs from <%> to <$>)
    sw, ww = results['without'][1][True], results['with'][1][True]
    chk('T1', 'T784 without fRos: equal adjacent pairs / pairs', '43/251', '%d/%d' % (sw[1]['pooled']['lag1'], sw[1]['pooled']['pairs']), 'results/t1132/counts_strict.csv')
    chk('T2', 'T784 with fRos: equal adjacent pairs / pairs', '44/254', '%d/%d' % (ww[1]['pooled']['lag1'], ww[1]['pooled']['pairs']), 'results/t1132/counts_strict.csv')
    chk('T3', 'T784 pairs two apart without fRos (stored 120)', 120, sw[1]['pooled']['pairs2'])
    chk('T4', 'T784 pages without / with fRos (stored 131)', '131/132', '%d/%d' % (len(sw[0]), len(ww[0])))
    chk('T5', 'hand cells 1/A and 2/B pairs/lag1 (stored 115/29, 115/14)', '115/29;115/14',
        ';'.join('%d/%d' % (sw[1][c]['pairs'], sw[1][c]['lag1']) for c in ('1/A', '2/B')))
    chk('T6', 'fRos adds 3 pairs and 1 equal pair; hand cells unchanged', '3/1;same', '%d/%d;%s' % (
        ww[1]['pooled']['pairs'] - sw[1]['pooled']['pairs'], ww[1]['pooled']['lag1'] - sw[1]['pooled']['lag1'],
        'same' if all(ww[1][c] == sw[1][c] for c in ('1/A', '2/B')) else 'diff'))
    fr = [(n, f, len(l), fl) for n, f, l, fl, *_ in results['with'][0] if n == 'fRos']
    chk('T7', 'fRos paragraph line counts', '2,2,3,4', ','.join(str(x[2]) for x in fr), 'ZL3b-n.txt:%s' % ','.join(str(x[3]) for x in fr))
    chk('T8', 'stored base 2 pooled cutoff', 43.45, round(bars['pooled'][2], 2), 'results/t784/score_ZL3b.json')
    c0 = call({k: v['lag1'] for k, v in sw[1].items()}, bars, gates)
    c1 = call({k: v['lag1'] for k, v in ww[1].items()}, bars, gates)
    chk('T9', 'T784 call function, without fRos', 'page scale', c0)
    chk('T10', 'T784 call function, with fRos', 'untestable', c1)
    chk('T11', '44 present and 43 not present under base 2 cutoff 43.45', 'True/False', '%s/%s' % (ww[1]['pooled']['lag1'] > bars['pooled'][2], sw[1]['pooled']['lag1'] > bars['pooled'][2]))
    chk('T12', 'with fRos, hands 1/A and 2/B stay below their base 2 bars', 'False/False', '%s/%s' % tuple(ww[1][c]['lag1'] > bars[c][2] for c in ('1/A', '2/B')))

    # pools versus stored counts
    stc = json.load(open(os.path.join(os.path.dirname(score), 'counts_ZL3b.json')))
    uw = sw[0]
    nulls = {}
    for b in (1, 2):
        m, alone, npool = exact_null(uw, pages, b)
        nulls[b] = (m, alone, npool)
    chk('T13', 'base 1 pools (pages alone), stored 11 (2)', '11 (2)', '%d (%d)' % (nulls[1][2], nulls[1][1]))
    chk('T14', 'base 2 pools (pages alone), stored 34 (10)', '34 (10)', '%d (%d)' % (nulls[2][2], nulls[2][1]))
    chk('T15', 'exact null mean base 1 within 2.0 of stored 30.9 (20 draws)', 'True', abs(nulls[1][0] - 30.9) <= 2.0)
    chk('T16', 'exact null mean base 2 within 2.0 of stored 37.95 (20 draws)', 'True', abs(nulls[2][0] - 37.95) <= 2.0)

    # T856 C1
    s0, s1 = results['without'][2], results['with'][2]
    chk('C1a', 'T841 short paragraphs without fRos (stored 452)', 452, s0['short'])
    chk('C1b', 'T841 short paragraphs with fRos', 456, s1['short'])
    chk('C1c', 'empty interiors 0 / retained 258 / edges 1628, both samples', '0/258/1628;0/258/1628',
        '%d/%d/%d;%d/%d/%d' % (s0['empty'], s0['kept'], s0['edges'], s1['empty'], s1['kept'], s1['edges']))
    chk('C1d', 'fRos adds 4 short paragraphs, none retained', '4', s1['short'] - s0['short'])
    # compare retained list with T841 paragraphs.csv (read as data)
    stored = []
    t841 = os.path.join(os.path.dirname(os.path.dirname(score)), 't841', 'paragraphs.csv')
    with open(t841) as f:
        for r in csv.DictReader(f):
            if r['reading'] == 'ZL3b':
                stored.append((r['page'], int(r['first']), int(r['last'])))
    _, keptw = t856_counts(results['with'][0], pages)
    mine = [(n, f, f + 0) for n, f, _ in keptw]
    firsts = [(n, f) for n, f, _ in keptw]
    chk('C1e', 'retained paragraph keys (page, first locus) equal T841 paragraphs.csv', 'True', firsts == [(a, b) for a, b, c in stored], 'results/t841/paragraphs.csv')

    # variants (unstated steps)
    var = []
    for tag in ('without', 'with', 'header'):
        for strict in (False, True):
            used, cells = results[tag][1][strict]
            var.append((tag, 'strict' if strict else 'T794 split', len(used), cells['pooled']['pairs'], cells['pooled']['lag1'],
                        cells['pooled']['pairs2'], cells['pooled']['lag2'], cells['1/A']['pairs'], cells['2/B']['pairs']))
    with open(os.path.join(out, 'counts_strict.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample', 'paragraph rule', 'pages', 'pairs', 'equal', 'pairs two apart', 'equal two apart', '1/A pairs', '2/B pairs'])
        for v in var:
            w.writerow(v)
    with open(os.path.join(out, 'fros_paragraphs.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['page', 'first locus', 'file line', 'lines'])
        for n, fl, ln, fline in fr:
            w.writerow([n, fl, 'ZL3b-n.txt:%d' % fline, ln])
    # f84v paragraph without marks
    odd = [(n, f, len(l), fl) for n, f, l, fl, *_ in results['without'][0]
           if not ('<%>' in l[0] and '<$>' in l[-1])]
    with open(os.path.join(out, 'unmarked_paragraphs.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['page', 'first locus', 'lines', 'file line'])
        for n, fl, ln, fline in odd:
            w.writerow([n, fl, ln, 'ZL3b-n.txt:%d' % fline])

    # exact null means, with fRos
    uwf = ww[0]
    mf = {b: exact_null(uwf, pages, b) for b in (1, 2)}
    with open(os.path.join(out, 'null_exact.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample', 'base', 'exact null mean', 'pools', 'pages alone', 'stored 20-draw mean'])
        for b in (1, 2):
            w.writerow(['without fRos', b, '%.3f' % nulls[b][0], nulls[b][2], nulls[b][1], st['cells']['pooled']['base%d' % b]['null_mean']])
            w.writerow(['with fRos', b, '%.3f' % mf[b][0], mf[b][2], mf[b][1], ''])

    rb = {(t, b): replay_bar(u, pages, b) for t, u in (('without', uw), ('with', uwf)) for b in (1, 2)}
    chk('T17', 'replay of T784 draws (seed 784, 20 bases): base 2 bar and null mean without fRos (stored 43.45, 37.95)', '43.45/37.95',
        '%g/%g' % (round(rb[('without', 2)][0], 2), round(rb[('without', 2)][1], 2)), 'results/t784/score_ZL3b.json')
    chk('T18', 'replay base 1 bar and null mean without fRos (stored 37.5, 30.9)', '37.5/30.9',
        '%g/%g' % (round(rb[('without', 1)][0], 2), round(rb[('without', 1)][1], 2)), 'results/t784/score_ZL3b.json')
    with open(os.path.join(out, 'replay_bars_exploratory.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample', 'base', 'bar from 20 bases (seed 784)', 'null mean of 20 bases'])
        for (t, b), (bar, mean) in rb.items():
            w.writerow([t + ' fRos', b, '%.2f' % bar, '%.2f' % mean])
    # exploratory Monte Carlo cutoff
    rng = random.Random(1132)
    mc = {}
    for tag, used in (('without', uw), ('with', uwf)):
        for b in (1, 2):
            d = mc_draws(used, pages, b, 20000, rng)
            mc[(tag, b)] = (pct95(d), sum(x >= (43 if tag == 'without' else 44) for x in d) / len(d), sum(d) / len(d))
    with open(os.path.join(out, 'mc_cutoff_exploratory.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample', 'base', 'observed', 'mean of 20000 draws', '95th percentile', 'share of draws at or above observed'])
        for (tag, b), (p95, sh, mean) in mc.items():
            w.writerow([tag + ' fRos', b, 43 if tag == 'without' else 44, '%.2f' % mean, '%.2f' % p95, '%.4f' % sh])

    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'check', 'expected', 'got', 'status', 'case'])
        for r in rows:
            w.writerow(r)
    for r in rows:
        print(*r, sep=' | ')


if __name__ == '__main__':
    main(*sys.argv[1:4])
