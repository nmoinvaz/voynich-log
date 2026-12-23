"""Second pass: the reviewed code's parse conventions, re-implemented here from reading its
frame definitions after pass-1 counts were hashed. Nothing is imported from the reviewed task."""
import sys, csv, os, re, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1279_lib import foldout, folnum

DL, T808, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
rows = {r['order']: r for r in csv.DictReader(open(T808 + '/orders.csv'))}
LV = {'T14': list(map(int, rows['S062']['leaves'].split())), 'T15': list(map(int, rows['S036']['leaves'].split()))}

def clean(x):
    return re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', x)).replace(',', '.')

def load2(path):
    P, order = {}, []
    for ln, s in enumerate(open(path, encoding='utf8'), 1):
        h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', s)
        if h:
            P[h[1]] = {'h': dict(re.findall(r'\$(\w)=(\w+)', h[2])), 'paras': [], 'plines': 0,
                       'heads': 0, 'readable': False, 'ln': ln}
            order.append(h[1]); continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)(\w+)>\s*(.*)', s)
        if not m: continue
        p, sign, kind, text = m.groups()
        d = P[p]
        if sign in '@+*=&' and re.fullmatch(r'P\w', kind) and '<%>' in text: d['heads'] += 1
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text)
        if any(re.fullmatch('[a-z]+', w) for w in clean(t).split('.')): d['readable'] = True
        if not re.fullmatch(r'P\w?', kind): continue
        if sign in '@+*=&': d['plines'] += 1
        n = sum(bool(re.fullmatch('[a-z]+', w)) for w in clean(t.replace('<->', '.')).split('.'))
        if n:
            if not d['paras'] or sign == '@' or '<%>' in t: d['paras'].append([])
            d['paras'][-1].append(n)
    return P, order

def arranged(order, leaves):
    pos = order.index('f75r')
    return order[:pos] + ['f%d%s' % (i, s) for i in leaves for s in 'rv'] + order[pos + 20:]

out = []
def rec(row, q, o, exp, got, case=''):
    out.append([row, q, o, '' if exp is None else exp, got, 'n/a' if exp is None else ('match' if exp == got else 'FAIL'), case])

for tag, fn in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    P, order = load2(DL + '/ivtff/' + fn)
    orders = {'ID': order, 'T14': arranged(order, LV['T14']), 'T15': arranged(order, LV['T15'])}
    if tag == 'ZL':
        # F296
        rd = [p for p in order if P[p]['readable']]
        rec('S296', 'readable pages (reviewed rule: any [a-z]+ word in any locus)', 'orig', 226, len(rd))
        for nm, o in orders.items():
            links = list(zip([p for p in o if P[p]['readable']], [p for p in o if P[p]['readable']][1:]))
            L0 = list(zip(rd, rd[1:]))
            rec('S296', 'next readable pairs replaced', nm, 0 if nm == 'ID' else 10, len([x for x in L0 if x not in set(links)]))
            Q0 = [x for x in L0 if P[x[0]]['h'].get('Q') != P[x[1]]['h'].get('Q')]
            rec('S296', 'quire transitions: total', nm, 17, len(Q0))
            rec('S296', 'quire transitions replaced', nm, 0 if nm == 'ID' else 2, len([x for x in Q0 if x not in set(links)]))
        # F690
        def gaps(o):
            hand = [p for p in o if P[p]['paras'] and P[p]['h'].get('H') == '2' and P[p]['h'].get('L') == 'B']
            rank = {p: i for i, p in enumerate(o)}
            key = lambda p: (int(re.match(r'f(\d+)', p)[1]), p[len(re.match(r'f\d+', p)[0]):])
            mrank = {p: i for i, p in enumerate(['f%d%s' % (i, s) for i in LV.get(cur, range(75, 85)) for s in 'rv'])}
            hand = sorted(hand, key=lambda p: (75, mrank[p]) if p in mrank else key(p))
            return hand
        for nm in orders:
            cur = nm
            hand = gaps(orders[nm])
            fol = list(dict.fromkeys(int(re.match(r'f(\d+)', p)[1]) for p in hand))
            g = {(fol[j - 1], fol[j]) for j in range(4, len(fol) - 3)}
            m = {j: frozenset(fol[:j]) for j in range(4, len(fol) - 3)}
            if nm == 'ID': g0, m0, nf0 = g, m, len(hand); rec('S690', 'hand 2 B pages', 'orig', 46, len(hand)); rec('S690', 'hand 2 leaves', 'orig', 22, len(fol))
            e = {'ID': 0, 'T14': 9, 'T15': 8}[nm]
            rec('S690', 'gap-identity cuts changed of %d' % len(g0), nm, e, len(g0 - g))
            rec('S690', 'split-membership cuts changed (separate frame)', nm, None, len([j for j in m0 if m0[j] != m[j]]))
        # F400, F276, F292 (non-deciding extras; reviewed conventions)
        lengths = {q: sum(map(sum, d['paras'])) for q, d in P.items() if d['paras']}
        for nm in ('T14', 'T15'):
            def halves(nmx):
                global cur
                cur = nmx
                lv = LV.get(nmx, list(range(75, 85)))
                mr = {q: i for i, q in enumerate(['f%d%s' % (i, s_) for i in lv for s_ in 'rv'])}
                key = lambda q: (int(re.match(r'f(\d+)', q)[1]), q[len(re.match(r'f\d+', q)[0]):])
                hand = sorted((q for q in P if q in lengths and P[q]['h'].get('H') == '2' and P[q]['h'].get('L') == 'B'),
                              key=lambda q: (75, mr[q]) if q in mr else key(q))
                h4 = {q: i < len(hand) // 2 for i, q in enumerate(hand)}
                o = arranged(order, lv)
                bp = [q for q in o if q in lengths and P[q]['h'].get('L') == 'B']
                g76 = {q: i // 4 for i, q in enumerate(x for x in bp if lengths[x] >= 30)}
                # F292 cells
                face = lambda q: re.match(r'f\d+[rv]', q)[0]
                hh, cnt = {}, collections.Counter()
                for q in order:
                    hh.setdefault(face(q), P[q]['h']); cnt[face(q)] += lengths.get(q, 0)
                m = ['f%d%s' % (i, s_) for i in lv for s_ in 'rv']
                pos = {q: ord(v['P']) for q, v in hh.items() if cnt[q]}
                pos.update(dict(zip(m, sorted(pos[q] for q in m))))
                cells = collections.defaultdict(list)
                for q, v in hh.items():
                    if cnt[q] >= 30 and v.get('L') in ('A', 'B'): cells[v['Q'], v['L']].append(q)
                rk, fst = {}, {}
                for (qq, lang), c in cells.items():
                    if len(c) >= 4:
                        for i, q in enumerate(sorted(c, key=pos.get)):
                            rk[q] = lang, i; fst[q] = lang, i < 2
                return h4, g76, rk, fst
            a = halves('ID'); b = halves(nm)
            for lab, i, e in (('F400 hand 2 halves', 0, {'T14': 6, 'T15': 4}), ('F276 B page groups of four', 1, {'T14': 18, 'T15': 13}),
                              ('F292 rank (A+B)', 2, {'T14': 20, 'T15': 14}), ('F292 first two (A+B)', 3, None)):
                ch = sum(1 for k in a[i] if a[i][k] != b[i].get(k))
                rec('X' + lab[:4], '%s: changed of %d' % (lab, len(a[i])), nm, e[nm] if e else None, ch)
        # F879 sheets
        def sheets(o):
            rank = {p: i for i, p in enumerate(o)}
            phys = collections.defaultdict(dict)
            for p in o:
                h = P[p]['h']
                if h.get('Q') == 'T' or h.get('H') not in tuple('12345') or h.get('L') not in ('A', 'B'): continue
                if 'B' in h and P[p]['plines'] and h.get('F', '?') in 'abcdefuvwxyz':
                    phys[h['Q'], h['B']][h['F'] in 'uvwxyz', p[-1]] = p
            el = set()
            for k, parts in phys.items():
                if not all(a in parts for a in itertools.product((False, True), 'rv')): continue
                ps = [parts[a] for a in itertools.product((False, True), 'rv')]
                if len({P[x]['h']['L'] for x in ps}) != 1 or rank[ps[2]] - rank[ps[1]] == 1: continue
                el.add(k)
            return el
        s0 = sheets(order)
        rec('S879', 'eligible sheets', 'orig', 26, len(s0))
        for nm in ('T14', 'T15'):
            lost = sorted(s0 - sheets(orders[nm]))
            rec('S879', 'sheets leaving (sequential)', nm, 4, len(lost), ' '.join(a + b for a, b in lost))
        # nested: previously eligible sheets that become central, over the two named leaf lists as nested orders
        # F877 + F893
        for lag in (1, 2):
            n = sum(max(0, P[p]['heads'] - lag) for p in order
                    if P[p]['h'].get('H') in tuple('12345') and P[p]['h'].get('L') in ('A', 'B') and P[p]['h'].get('Q') != 'T')
            rec('S877', 'same-page paragraph pairs lag %d (%s)' % (lag, tag), 'orig', {1: 251}.get(lag), n)
    else:
        n = sum(max(0, P[p]['heads'] - 1) for p in order
                if P[p]['h'].get('H') in tuple('12345') and P[p]['h'].get('L') in ('A', 'B') and P[p]['h'].get('Q') != 'T')
        rec('S877', 'same-page paragraph pairs lag 1 (IT)', 'orig', 282, n)
    # F743 / F893 slot inventory
    if True:
        for nm, o in orders.items():
            pg = [p for p in o if p in P and P[p]['paras'] and p[-1] in 'rv']
            turns = [(a, b) for a, b in zip(o, o[1:]) if P[a]['paras'] and P[b]['paras'] and a[-1] in 'rv' and b[-1] in 'rv']
            fac = [(a, b) for a, b in turns if a[-1] + b[-1] == 'vr' and a[:-1] != b[:-1]]
            tur = [(a, b) for a, b in turns if a[-1] == 'r' and b == a[:-1] + 'v']
            if nm == 'ID': fac0, tur0 = fac, tur
            rec('S743', 'facing (%s): frame / replaced' % tag, nm, 81 if nm == 'ID' else 8, len(fac) if nm == 'ID' else len([x for x in fac0 if x not in set(fac)]))
            rec('S743', 'same leaf (%s): frame / replaced' % tag, nm, 86 if nm == 'ID' else 0, len(tur) if nm == 'ID' else len([x for x in tur0 if x not in set(tur)]))
        pages = [p for p in order if P[p]['h'].get('L') == 'B' and P[p]['h'].get('Q') != 'T' and sum(map(sum, P[p]['paras'])) >= 40]
        n = sum(max(0, l - 2) for p in pages for para in P[p]['paras'] for l in para)
        rec('S893', 'B pages / slots (%s)' % tag, 'orig', (59, 9425) if tag == 'ZL' else (59, 9373), (len(pages), n))
        rec('S893', 'pages whose slot quire changes (%s)' % tag, 'T14+T15', 0, sum(1 for nm in ('T14', 'T15') for a, b in zip(order, orders[nm]) if P[a]['h'].get('Q') != P[b]['h'].get('Q')))

with open(OUT + '/pass2.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['row', 'quantity', 'order', 'expected', 'got', 'result', 'case'])
    w.writerows(out)
for r in out: print(r)
