"""T1466: independent recount of T422d's Voynich rows. Standard library only.
usage: python3 -I -B t1466_recount.py <dl dir> <out dir> [loader: keep|drop]
"""
import re, sys, random, statistics as st
dl, out = sys.argv[1], sys.argv[2]
loader = sys.argv[3] if len(sys.argv) > 3 else 'keep'
UNITS = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')
HDR = re.compile(r'^<(f\d+[rv]\d*|fRos)>\s+<!(.*)>')
LOC = re.compile(r'^<(f\d+[rv]\d*|fRos)\.(\d+),([@+*=&])([A-Z])(\w)>\s*(.*)$')

def units(w):
    u, i = [], 0
    while i < len(w):
        for g in UNITS:
            if w.startswith(g, i):
                u.append(g); i += len(g); break
        else:
            if w[i] == '@':
                j = w.index(';', i) + 1; u.append(w[i:j]); i = j
            else:
                u.append(w[i]); i += 1
    return u

def clean(t):
    t = re.sub(r'<!.*?>', '', t)
    t = re.sub(r'<[-~]>', '.', t)
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*(?:\{[^}]*\})?[^:\]]*):[^\]]*\]', r'\1', t)
    t = re.sub(r'\[[^\]]*\]', '', t)
    t = t.replace("'", '')
    if loader == 'drop':
        t = re.sub(r'\{[^}]*\}', '', t)
    else:
        t = re.sub(r'[{}]', '', t)
    return [w for w in re.split(r'[.,]', t) if w]

def load(fn):
    pages, cur = {}, None
    for ln in open(fn, encoding='utf-8', errors='replace'):
        ln = ln.rstrip('\n')
        m = HDR.match(ln)
        if m:
            attrs = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
            cur = {'id': m.group(1), 'a': attrs, 'lines': []}
            pages[m.group(1)] = cur; continue
        m = LOC.match(ln)
        if m and cur is not None and m.group(1) == cur['id']:
            raw = m.group(6)
            cur['lines'].append((m.group(3), m.group(4), clean(raw), (raw.startswith('<%>'), '<$>' in raw)))
    return pages

def paragraphs(page):
    ps, c = [], None
    for mk, ty, ws, flag in page['lines']:
        if ty != 'P':
            c = None; continue
        raw_start, raw_end = flag
        if mk in '@*' or raw_start or c is None:
            c = []; ps.append(c)
        c.append(ws)
        if raw_end:
            c = None
    return ps

def head(ws):
    first = ws[0] if ws else ''
    rest = [u for w in ws[1:] for u in units(w)]
    allu = [u for w in ws for u in units(w)]
    pf = lambda us: sum(1 for u in us if 'p' in u or 'f' in u)
    return dict(init=int(any(c in 'pf' for c in first)), count=pf(rest), restn=len(rest), restpf=pf(rest), length=len(allu))

def stats(pages, minlines=2):
    O, R = [], []
    for p in pages.values():
        a = p['a']
        if a.get('L') != 'B': continue
        ps = [q for q in paragraphs(p) if len(q) >= minlines and q[0]]
        if len(ps) < 2: continue
        rec = (head(ps[0][0]), [head(q[0]) for q in ps[1:]])
        if a.get('I') in ('H', 'B'): O.append(rec)
        elif a.get('I') == 'S': R.append(rec)
    return O, R

def cell(recs, kind, key, pooled):
    if kind == 'page':
        xs = [r[0] for r in recs]
        return sum(x[key] for x in xs) / len(xs)
    if pooled:
        xs = [h for r in recs for h in r[1]]
        return sum(x[key] for x in xs) / len(xs)
    return sum(sum(h[key] for h in r[1]) / len(r[1]) for r in recs) / len(recs)

def measures(O, R, key, pooled):
    op, ol = cell(O, 'page', key, pooled), cell(O, 'later', key, pooled)
    rp, rl = cell(R, 'page', key, pooled), cell(R, 'later', key, pooled)
    gap = op - ol
    lam = (rl - ol) / gap if gap else float('nan')
    return op, ol, rp, rl, gap, lam

def share(recs, kind):
    xs = [r[0] for r in recs] if kind == 'page' else [h for r in recs for h in r[1]]
    pooled = sum(x['restpf'] for x in xs) / sum(x['restn'] for x in xs)
    mean = sum(x['restpf'] / x['restn'] for x in xs if x['restn']) / sum(1 for x in xs if x['restn'])
    ln = sum(x['length'] for x in xs) / len(xs)
    return ln, pooled, mean

def boot(O, R, key, pooled, n, seed):
    rnd = random.Random(seed); gaps, lams = [], []
    for _ in range(n):
        o = [O[rnd.randrange(len(O))] for _ in O]; r = [R[rnd.randrange(len(R))] for _ in R]
        g = measures(o, r, key, pooled)
        gaps.append(g[4]); lams.append(g[5])
    return gaps, lams

def q(xs, p):
    xs = sorted(x for x in xs if x == x); k = p * (len(xs) - 1)
    i = int(k); f = k - i
    return xs[i] if i + 1 >= len(xs) else xs[i] * (1 - f) + xs[i + 1] * f

if __name__ == '__main__':
    lines = []
    for name, fn in (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        pages = load(dl + '/ivtff/' + fn)
        O, R = stats(pages)
        lines.append(f'## {name} loader={loader}  pages O/R {len(O)}/{len(R)}')
        for pooled in (True, False):
            lines.append(f' later = {"pooled heads" if pooled else "mean of page means"}')
            for key in ('init', 'count'):
                op, ol, rp, rl, gap, lam = measures(O, R, key, pooled)
                lines.append(f'  {key}: O page {op:.3f} / O later {ol:.3f} / R page {rp:.3f} / R later {rl:.3f}  gap {gap:+.3f} lambda {lam:.2f}')
                for seed in (1, 2, 3):
                    g, l = boot(O, R, key, pooled, 2000, seed)
                    lines.append(f'    seed {seed}: gap CI {q(g,.025):+.3f} to {q(g,.975):+.3f}  lambda CI {q(l,.025):.2f} to {q(l,.975):.2f}')
        for kind, lab in (('page', 'O page'), ('later', 'O later')):
            pass
        for grp, nm in ((O, 'O'), (R, 'R')):
            for kind in ('page', 'later'):
                ln, pooled_s, mean_s = share(grp, kind)
                lines.append(f' {nm} {kind}: length {ln:.1f}  rest p/f share pooled {pooled_s:.3f} per-line-mean {mean_s:.3f}')
    open(out + '/recount_' + loader + '.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
