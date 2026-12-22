"""T893: independent recount of T886 from its stated rule. stdlib only.
usage: python3 -I -B t893_recount.py DATA_IVTFF_DIR OUTDIR"""
import sys, os, csv, hashlib, json
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t893_load as L

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
checks = []
def chk(cid, desc, expected, got, ok=None):
    if ok is None:
        ok = (expected == got)
    checks.append((cid, desc, str(expected), str(got), 'pass' if ok else 'FAIL'))
    print(cid, desc, expected, got, 'pass' if ok else 'FAIL')

def eligible(v):
    V = v['vars']
    return V.get('H') in tuple('12345') and V.get('L') in ('A', 'B') and V.get('Q') != 'T'

def paragraphs(lines, extra_starts=()):
    """lines [(key,text)] -> list of paragraphs (lists of keys). Start `<%>` (or extra), end `<$>`.
    A start while open closes the open one on the line before. Lines outside any paragraph drop."""
    out, cur = [], None
    for k, t in lines:
        if '<%>' in t or k in extra_starts:
            if cur is not None:
                out.append(cur)
            cur = [k]
        elif cur is not None:
            cur.append(k)
        if '<$>' in t and cur is not None:
            out.append(cur); cur = None
    if cur is not None:
        out.append(cur)
    return out

def open_at(lines, key):
    """is a paragraph open just before line `key`"""
    cur = False
    for k, t in lines:
        if k == key:
            return cur
        if '<%>' in t:
            cur = True
        if '<$>' in t:
            cur = False
    raise KeyError(key)

def short_last(ps):
    ls = [len(p) for p in ps]
    return ls[-1] < sum(ls) / len(ls)

R = {}
for tag, f in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    R[tag] = L.load(os.path.join(DATA, f))
pageset = {}; pcount = {}
for tag in R:
    pageset[tag] = [k for k, v in R[tag].items() if k[1:2].isdigit() and eligible(v)
                    and len(paragraphs(L.plines(v))) >= 2]
    pcount[tag] = sum(len(paragraphs(L.plines(R[tag][k]))) - 1 for k in pageset[tag])
var_pages = {}
for tag in R:
    var_pages[tag] = 0; lastshort = 0
    for k in pageset[tag]:
        ps = paragraphs(L.plines(R[tag][k])); ls = [len(p) for p in ps]
        var_pages[tag] += len(set(ls)) > 1
        lastshort += short_last(ps)
    var_pages[tag + '_last'] = lastshort
chk('C01', 'ZL3b T784-eligible pages', 131, len(pageset['ZL']))
chk('C02', 'IT2a T784-eligible pages', 136, len(pageset['IT']))
chk('C03', 'ZL3b adjacent pairs', 251, pcount['ZL'])
chk('C04', 'IT2a adjacent pairs', 282, pcount['IT'])
chk('C05', 'ZL3b variable pages (T885)', 119, var_pages['ZL'])
chk('C06', 'IT2a variable pages (T885)', 127, var_pages['IT'])
chk('C07', 'ZL3b T885 last-short', 33, var_pages['ZL_last'])
chk('C08', 'IT2a T885 last-short', 49, var_pages['IT_last'])
H885 = {'ZL': 'a9d32d35cd289f89386c778aa95eedcc1b3ed1fa59b515933b58ee16e4ed52e3',
        'IT': 'c6789305a014b3a001be257c3534615a120a5561ea6dba56f4c6112f6b3ec2c2'}
for i, tag in enumerate(('ZL', 'IT')):
    T = []
    for k in pageset[tag]:
        ls = [len(p) for p in paragraphs(L.plines(R[tag][k]))]
        m = sum(ls) / len(ls)
        T.append((k, 1, len(ls) - 1, sum(1 for x in ls if x < m)))
    h = hashlib.sha256(repr(sorted(T)).encode()).hexdigest()
    chk('C%02d' % (9 + i), tag + ' T885 margin hash', H885[tag], h)

common = [k for k in pageset['ZL'] if k in set(pageset['IT'])]
chk('C11', 'eligible in both', 131, len(common))
same = [k for k in common if [x for x, _ in L.plines(R['ZL'][k])] == [x for x, _ in L.plines(R['IT'][k])]]
chk('C12', 'identical ordered P keys', 131, len(same))
for k in common:
    if k not in same:
        print('  keys differ', k)

pages = []   # kept pages
unitlog = []
for k in same:
    lz, li = L.plines(R['ZL'][k]), L.plines(R['IT'][k])
    keys = [x for x, _ in lz]
    cand = keys[1:]
    sz = {x for x, t in lz if '<%>' in t and x in cand}
    si = {x for x, t in li if '<%>' in t and x in cand}
    U = [x for x in cand if x in sz or x in si]
    if len(U) < 2:
        continue
    only = [x for x in U if (x in sz) != (x in si)]
    pages.append(dict(page=k, U=U, n=len(U), k=len(only), only=only, sz=sz, si=si,
                      last=U[-1], lastsingle=U[-1] in only))
chk('C13', 'pages with >=2 union starts after first P line', 73, len(pages))
varp = [p for p in pages if 0 < p['k'] < p['n']]
chk('C14', 'variable pages', 28, len(varp))
chk('C15', 'sum n', 221, sum(p['n'] for p in pages))
chk('C16', 'sum k', 33, sum(p['k'] for p in pages))
zl_only = sum(1 for p in pages for x in p['only'] if x in p['sz'])
it_only = sum(1 for p in pages for x in p['only'] if x in p['si'])
print('  single-reader starts: ZL-only', zl_only, 'IT-only', it_only)
X = sum(p['lastsingle'] for p in pages)
chk('C17', 'X', 19, X)

# exact upper tail, two routes
probs = [Fraction(p['k'], p['n']) for p in pages if 0 < p['k'] < p['n']]
fixed1 = sum(1 for p in pages if p['k'] == p['n'])     # prob 1
assert fixed1 == 0
dist = [Fraction(1)]
for q in probs:
    new = [Fraction(0)] * (len(dist) + 1)
    for i, d in enumerate(dist):
        new[i] += d * (1 - q); new[i + 1] += d * q
    dist = new
mean = float(sum(Fraction(p['k'], p['n']) for p in pages))
pex = sum(dist[X:])
# route 2: divide and conquer product, integers over common denominator
def polymul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r
polys = [[p['n'] - p['k'], p['k']] for p in pages if 0 < p['k'] < p['n']]
den = 1
for p in pages:
    if 0 < p['k'] < p['n']: den *= p['n']
def dc(ps):
    if len(ps) == 1: return ps[0]
    h = len(ps) // 2
    return polymul(dc(ps[:h]), dc(ps[h:]))
P2 = dc(polys)
pex2 = Fraction(sum(P2[X:]), den)
chk('C18', 'null mean (sum k/n)', '10.64', '%.4f' % mean, ok=abs(mean - 10.6444444) < 1e-4)
chk('C19a', 'exact upper p, two exact routes agree', 'equal', 'equal' if pex == pex2 else 'differ', ok=pex == pex2)
chk('C19', 'exact upper p to 3 s.f.', '0.000785', '%.3g' % float(pex), ok='%.3g' % float(pex) == '0.000785')
print('  exact p %.12f  as fraction %s' % (float(pex), str(pex)[:60]))
print('  mean exact', sum(Fraction(p['k'], p['n']) for p in pages))
json.dump(dict(X=X, mean=mean, p=float(pex), pages=len(pages), variable=len(varp)),
          open(os.path.join(OUT, 'recount.json'), 'w'))

# margins.csv comparison
ref = {r['page']: (int(r['n']), int(r['k'])) for r in csv.DictReader(open(os.path.join(sys.argv[3], 'margins.csv')))}
mine = {p['page']: (p['n'], p['k']) for p in pages}
diff = sorted(set(ref) ^ set(mine)) + [k for k in mine if k in ref and mine[k] != ref[k]]
chk('C20', 'margins.csv page-by-page (n,k)', 0, len(diff))
for k in diff: print('  margin diff', k, ref.get(k), mine.get(k))
tup = sorted((p['page'], 1, p['n'] - 1, p['k']) for p in pages)
hh = hashlib.sha256(repr(tup).encode()).hexdigest()
H886 = 'e7c67c31e7b752b05b99017780b9b996a27b6f533154faa6fba01f60fa9b5760'
chk('C21', 'T886 margin hash', H886, hh)

# insertion
rows = []; summ = {}
before = {'ZL': 0, 'IT': 0}; after = {'ZL': 0, 'IT': 0}
for tag in ('ZL', 'IT'):
    summ[tag] = dict(merges=0, drops=0, oneline=0)
for p in pages:
    k = p['page']
    for tag, own in (('ZL', p['sz']), ('IT', p['si'])):
        lines = L.plines(R[tag][k])
        ps0 = paragraphs(lines)
        before[tag] += short_last(ps0)
        add = ()
        if p['lastsingle'] and p['last'] not in own:
            s = p['last']
            kind = 'merge' if open_at(lines, s) else 'drop'
            add = {s}
            summ[tag]['merges' if kind == 'merge' else 'drops'] += 1
        ps1 = paragraphs(lines, add)
        after[tag] += short_last(ps1)
        if add:
            summ[tag]['oneline'] += len(ps1[-1]) == 1
            rows.append(dict(page=k, line=int(s.split('.')[1]), missing=tag, kind=kind,
                             before=' '.join(str(len(x)) for x in ps0),
                             after=' '.join(str(len(x)) for x in ps1)))
N = len(pages)
for tag, nm in (('ZL', 'ZL3b'), ('IT', 'IT2a')):
    print(' ', tag, summ[tag], 'short', before[tag], '->', after[tag])
chk('C22', 'ZL merges,drops', '16,1', '%d,%d' % (summ['ZL']['merges'], summ['ZL']['drops']))
chk('C23', 'IT merges,drops', '2,0', '%d,%d' % (summ['IT']['merges'], summ['IT']['drops']))
chk('C24', 'ZL short before->after', '14->29', '%d->%d' % (before['ZL'], after['ZL']))
chk('C25', 'IT short before->after', '26->27', '%d->%d' % (before['IT'], after['IT']))
g0 = 100 * (before['ZL'] - before['IT']) / N; g1 = 100 * (after['ZL'] - after['IT']) / N
chk('C26', 'ZL minus IT gap points', '-16.44->+2.74', '%+.2f->%+.2f' % (g0, g1),
    ok=('%+.2f' % g0 == '-16.44' and '%+.2f' % g1 == '+2.74'))
chk('C27', 'ZL insertions giving a one-line closing paragraph', 12, summ['ZL']['oneline'])
dr = [r for r in rows if r['kind'] == 'drop']
chk('C28', 'drop cases are f84v.46 in ZL only', 'f84v.46 ZL', ' '.join('%s.%d %s' % (r['page'], r['line'], r['missing']) for r in dr),
    ok=[(r['page'], r['line'], r['missing']) for r in dr] == [('f84v', 46, 'ZL')])
dd = [r for r in dr]
print('  drop case', dd)
refrep = {(r['page'], r['missing']): r for r in csv.DictReader(open(os.path.join(sys.argv[3], 'repairs.csv')))}
mr = {(r['page'], {'ZL': 'ZL3b', 'IT': 'IT2a'}[r['missing']]): r for r in rows}
bad = []
for key in sorted(set(refrep) | set(mr)):
    a, b = refrep.get(key), mr.get(key)
    if not a or not b or not (int(a['locus']) == b['line'] and a['kind'] == b['kind'] and
                              a['before'] == b['before'] and a['after'] == b['after']):
        bad.append((key, a, b))
chk('C29', 'repairs.csv per-page agreement (locus, kind, lengths before/after)', 0, len(bad))
for x in bad: print('  repair diff', x)
with open(os.path.join(OUT, 'recount_pages.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['page', 'n', 'k', 'last', 'last_single', 'single_starts', 'union'])
    for p in pages:
        w.writerow([p['page'], p['n'], p['k'], p['last'], int(p['lastsingle']), ' '.join(p['only']), ' '.join(p['U'])])
with open(os.path.join(OUT, 'recount_repairs.csv'), 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(OUT, 'checks_part1.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['id', 'check', 'expected', 'got', 'status']); w.writerows(checks)
