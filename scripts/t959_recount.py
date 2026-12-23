"""T959: independent recount of T939's sheet recto/verso P-line counts. Usage: t959_recount.py DATA_IVTFF OUTDIR"""
import re, sys, os, csv, json, hashlib
from fractions import Fraction
from math import comb

data, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
HDR = re.compile(r'^<(f\d+[rv]\d*)>\s+<!\s*(.*)>\s*$')
LOC = re.compile(r'^<(f\d+[rv]\d*)\.(\d+)([,;])([^>]*)>')
HALF = Fraction(1, 2)

def read(path):
    pages, cur = {}, None
    for no, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        m = HDR.match(line)
        if m:
            tags = dict(t.lstrip('$').split('=', 1) for t in m.group(2).split() if '=' in t)
            cur = m.group(1)
            pages[cur] = {'tags': tags, 'P': 0, 'lines': 0, 'hdr': no}
            continue
        m = LOC.match(line)
        if m and cur and m.group(1) == cur:
            typ = m.group(4)
            typ = typ[1:] if typ[:1] in '@+*=&-~.' else typ
            pages[cur]['lines'] += 1
            if typ.startswith('P'):
                pages[cur]['P'] += 1
    return pages

def tail_le(n, k):
    return sum(Fraction(comb(n, i), 2**n) for i in range(0, k + 1))
def tail_ge(n, k):
    return sum(Fraction(comb(n, i), 2**n) for i in range(k, n + 1))
def pval(n, x):
    return min(Fraction(1), 2 * min(tail_le(n, x), tail_ge(n, x)))

def build(path):
    pages = read(path)
    leaves, excl = [], []
    for name, pg in pages.items():
        if not re.fullmatch(r'f\d+r', name):
            continue
        v = name[:-1] + 'v'
        if v not in pages:
            excl.append((name, 'no matching v')); continue
        if name == 'f101r':
            excl.append((name, 'f101')); continue
        r, vv = pg, pages[v]
        why = None
        if r['P'] == 0 or vv['P'] == 0: why = 'no P line on a face'
        else:
            for t in 'QBHLI':
                a, b = r['tags'].get(t, ''), vv['tags'].get(t, '')
                if a == '' or a != b:
                    why = f'tag {t} empty or differs ({a!r}/{b!r})'; break
        if why is None:
            h, l = r['tags']['H'], r['tags']['L']
            if h not in ('1', '2', '3', '4', '5'): why = f'H={h}'
            elif l not in ('A', 'B'): why = f'L={l}'
        if why: excl.append((name, why)); continue
        leaves.append(dict(leaf=name, Q=r['tags']['Q'], B=r['tags']['B'], H=r['tags']['H'], L=r['tags']['L'],
                           I=r['tags']['I'], R=r['P'], V=vv['P'], hdr=r['hdr']))
    sheets = {}
    for lf in leaves:
        sheets.setdefault((lf['Q'], lf['B']), []).append(lf)
    rows = []
    for key, lfs in sheets.items():
        rows.append(dict(Q=key[0], B=key[1], leaves=sorted(l['leaf'] for l in lfs), n_leaves=len(lfs),
                         R=sum(l['R'] for l in lfs), V=sum(l['V'] for l in lfs)))
    rows.sort(key=lambda d: (d['Q'], int(d['B'])))
    return leaves, excl, rows

def score(rows):
    unt = [s for s in rows if s['R'] != s['V']]
    n = len(unt); x = sum(1 for s in unt if s['R'] > s['V'])
    return n, x, len(rows) - n, pval(n, x)

def hashes(rows):
    outd = {}
    for kname, kf in (('tuple(Q,B)', lambda s: (s['Q'], s['B'])), ('tuple(Q,int B)', lambda s: (s['Q'], int(s['B']))),
                      ('str Q-B', lambda s: f"{s['Q']}-{s['B']}"), ('str Q+B', lambda s: s['Q'] + s['B'])):
        for iname, idf in (('f1r', lambda s: tuple(s['leaves'])), ('f1', lambda s: tuple(x[:-1] for x in s['leaves'])),
                           ('list f1r', lambda s: list(s['leaves']))):
            tup = sorted((kf(s), idf(s), tuple(sorted((s['R'], s['V'])))) for s in rows)
            outd[f'key={kname}; ids={iname}'] = hashlib.sha256(repr(tup).encode('utf-8')).hexdigest()
    return outd

def rej_set(n):
    return [k for k in range(n + 1) if pval(n, k) <= Fraction(5, 100)]

def main():
    res = {}
    for rd in ('ZL3b-n', 'IT2a-n'):
        leaves, excl, rows = build(os.path.join(data, rd + '.txt'))
        n, x, ties, p = score(rows)
        res[rd] = dict(leaves=len(leaves), sheets=len(rows), one=sum(1 for s in rows if s['n_leaves'] == 1),
                       two=sum(1 for s in rows if s['n_leaves'] == 2), untied=n, X=x, verso=n - x, ties=ties,
                       p=float(p), p_exact=f'{p.numerator}/{p.denominator}', hashes=hashes(rows))
        with open(os.path.join(out, f'sheets_{rd[:4]}.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['Q', 'B', 'leaves', 'R', 'V', 'sign'])
            for s in rows: w.writerow([s['Q'], s['B'], ' '.join(s['leaves']), s['R'], s['V'], '=' if s['R'] == s['V'] else ('R' if s['R'] > s['V'] else 'V')])
        with open(os.path.join(out, f'leaves_{rd[:4]}.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['leaf', 'Q', 'B', 'H', 'L', 'I', 'R', 'V', 'header_line'])
            for l in leaves: w.writerow([l[k] for k in ('leaf', 'Q', 'B', 'H', 'L', 'I', 'R', 'V', 'hdr')])
        with open(os.path.join(out, f'excluded_{rd[:4]}.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['recto', 'reason'])
            for e in excl: w.writerow(e)
    n = res['ZL3b-n']['untied']
    rej = rej_set(n)
    size = sum(Fraction(comb(n, k), 2**n) for k in rej)
    pf = Fraction(4, 5)
    pr = sum(comb(n, k) * pf**k * (1 - pf)**(n - k) for k in rej if k > n - k)
    pv = sum(comb(n, k) * pf**(n - k) * (1 - pf)**k for k in rej if k < n - k)
    anyd = sum(comb(n, k) * pf**k * (1 - pf)**(n - k) for k in rej)
    res['power'] = dict(n=n, reject_X=f'X<={max(k for k in rej if k < n/2)} or X>={min(k for k in rej if k > n/2)}',
                        size=float(size), recto_power=float(pr), verso_power=float(pv), any_direction_power=float(anyd))
    json.dump(res, open(os.path.join(out, 'recount.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'hashes'} for k, v in res.items()}, indent=1))
    for k in ('ZL3b-n', 'IT2a-n'):
        for hk, hv in res[k]['hashes'].items(): print(k, hk, hv)
main()
