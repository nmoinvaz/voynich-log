import re, sys, csv, itertools
from math import comb
from fractions import Fraction

D = sys.argv[1] if len(sys.argv) > 1 else '/home/sprite/w508/dl/ivtff'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/sprite/w508/results/t905'
FILES = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
UNITS = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
LINE = re.compile(r'^<(f[A-Za-z0-9]+)\.[^,>]*,([@+*=/&!\-~])([A-Za-z])[^>]*>\s*(.*)$')

def glyphs(w):
    n = i = 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                i += len(u); break
        else:
            i += 1
        n += 1
    return n

def tokens(text, opt):
    t = text
    t = re.sub(r'<[-~]>', '.', t)            # drawing gaps
    t = re.sub(r'<[^>]*>', '', t)            # other comments
    if opt['alt'] == 'first':
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    elif opt['alt'] == 'second':
        t = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', t)
    if opt['brace'] == 'inner':
        t = re.sub(r'\{([^}]*)\}', r'\1', t)
    t = t.replace('@', '@')
    out = []
    for w in re.split(r'[.,]', t):
        if re.fullmatch(r'[a-z?]+', w):
            out.append(w)
    return out

def load(reading, opt):
    rows = []  # (page, type, token)
    for ln in open(f'{D}/{FILES[reading]}', encoding='latin-1'):
        m = LINE.match(ln.rstrip('\n'))
        if not m: continue
        page, _, typ, text = m.groups()
        for w in tokens(text, opt):
            rows.append((page, typ, w))
    return rows

def analyse(rows, pages=None):
    S = {}
    cnt = {'L': [0, 0], 'P': [0, 0]}
    for page, typ, w in rows:
        if typ not in 'LP': continue
        if pages is not None and not pages(page): continue
        f = '?' in w
        cnt[typ][0] += f; cnt[typ][1] += 1
        k = (page, glyphs(w))
        s = S.setdefault(k, [0, 0, 0, 0])  # a,x,b,y
        if typ == 'L': s[0] += 1; s[1] += f
        else: s[2] += 1; s[3] += f
    inf = [(a, x, b, y) for (a, x, b, y) in S.values()
           if a and b and 0 < x + y < a + b]
    exp = sum(a * (x + y) / (a + b) for a, x, b, y in inf)
    obs = sum(x for a, x, b, y in inf)
    num = sum(x * (b - y) / (a + b) for a, x, b, y in inf)
    den = sum(y * (a - x) / (a + b) for a, x, b, y in inf)
    # exact convolution
    dist = {0: 1}
    for a, x, b, y in inf:
        d = x + y
        w = {j: comb(a, j) * comb(b, d - j) for j in range(max(0, d - b), min(a, d) + 1)}
        nd = {}
        for u, cu in dist.items():
            for j, cj in w.items():
                nd[u + j] = nd.get(u + j, 0) + cu * cj
        dist = nd
    tot = sum(dist.values())
    p = Fraction(sum(c for u, c in dist.items() if u >= obs), tot)
    return dict(cells=len(S), targets=cnt['L'][1], controls=cnt['P'][1], target_flags=cnt['L'][0],
                control_flags=cnt['P'][0], informative=len(inf),
                matched_targets=sum(s[0] for s in inf), matched_controls=sum(s[2] for s in inf),
                matched_target_flags=obs, matched_control_flags=sum(s[3] for s in inf),
                expected=exp, MH=num / den, upper_p=float(p))

def sig3(x):
    return float('%.3g' % x)

def main():
    opt = dict(alt='first', brace='inner')
    ref = {(r['reading'], r['arm']): r for r in csv.DictReader(open('/home/sprite/w508/results/t898/score.csv'))}
    arms = {'all': None, 'no_ros': lambda p: p != 'fRos',
            'numeric': lambda p: re.fullmatch(r'f\d+[rv]\d*', p) is not None}
    checks, bad = [], []
    for r in FILES:
        rows = load(r, opt)
        for arm, flt in arms.items():
            res = analyse(rows, flt)
            ref_r = ref[(r, arm)]
            for k, v in res.items():
                if k not in ref_r: continue
                rv = float(ref_r[k])
                if k == 'upper_p': ok = sig3(v) == sig3(rv)
                elif k in ('expected', 'MH'): ok = abs(v - rv) < 5e-7
                else: ok = int(v) == int(rv)
                checks.append([r, arm, k, ref_r[k], repr(v) if isinstance(v, float) else v, 'pass' if ok else 'FAIL'])
    with open(OUT + '/checks.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['reading', 'arm', 'field', 't898', 't905', 'result']); w.writerows(checks)
    print(sum(c[-1] == 'pass' for c in checks), 'pass', sum(c[-1] == 'FAIL' for c in checks), 'FAIL')
    for c in checks:
        if c[-1] == 'FAIL': print(c)

if __name__ == "__main__":
    main()
