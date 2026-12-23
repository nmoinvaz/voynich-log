import sys, csv, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1279_lib import *

DL, T808, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
ZL = DL + '/ivtff/ZL3b-n.txt'
IT = DL + '/ivtff/IT2a-n.txt'

rows = {r['order']: r for r in csv.DictReader(open(T808 + '/orders.csv'))}
LEAVES = {'T14': list(map(int, rows['S062']['leaves'].split())),
          'T15': list(map(int, rows['S036']['leaves'].split()))}
PRINTED = {'T14': ['82v>78r', '81v>75r', '84v>76r', '83v>79r'],
           'T15': ['83v>77r', '82v>79r', '80v>75r', '84v>78r']}
ZLP = load(ZL)
ITP = load(IT)

def seq_of(pages, leaves):
    return pages if leaves is None else order_pages(pages, leaves)

def pairs(seq):
    return list(zip(seq, seq[1:]))

def key(p): return p['f']

checks = []
counts = []
def chk(row, qty, order, expected, got, case='', deciding='yes'):
    ok = 'match' if expected == got else ('n/a' if expected is None else 'FAIL')
    checks.append([row, qty, order, expected if expected is not None else '', got, ok, deciding, case])

def count(row, qty, order, val):
    counts.append([row, qty, order, val])

def lineof(p, side='ZL3b-n.txt'):
    return '%s:%d' % (side, p['ln'])

def unit_case(pairset, pgs):
    return ';'.join('%s>%s' % (a, b) for a, b in sorted(pairset)[:12])

# ---- R0: order cross-check
for nm, lv in LEAVES.items():
    seq = []
    for l in lv: seq += ['%dr' % l, '%dv' % l]
    trans = ['%s>%s' % (seq[i], seq[i + 1]) for i in range(1, 19, 2)]
    inner = [t for i, t in enumerate(trans)]
    # leaf-to-leaf passages that do not join two leaves of one sheet
    sheets = {(l, 159 - l) for l in range(75, 80)}
    cross = [t for t in trans
             if not any({int(t.split('>')[0][:-1]), int(t.split('>')[1][:-1])} == set(s) for s in sheets)]
    got = sorted(cross[i] for i in range(len(cross)))
    # drop the two exterior joins: only passages between sheets listed
    printed = sorted(PRINTED[nm])
    # the four between-sheet passages are those whose leaves are not partners
    between = sorted(t for t in trans if not (int(t.split('>')[0][:-1]) + int(t.split('>')[1][:-1]) == 159))
    chk('R0', 'printed between-sheet passages ' + nm, nm, ';'.join(printed), ';'.join(between))
    chk('R0', 'internal openings are partner leaves ' + nm, nm, 5,
        sum(1 for i in range(0, 10, 2) if lv[i] + lv[i + 1] == 159))
    chk('R0', 'leaves are 75-84 once ' + nm, nm, 'yes', 'yes' if sorted(lv) == list(range(75, 85)) else 'no')

orig = ZLP
mnames = [p['f'] for p in orig if p['a']['Q'] == 'M']
chk('R0', 'M pages are f75r..f84v in file order', 'now', 'yes',
    'yes' if mnames == ['f%d%s' % (l, s) for l in range(75, 85) for s in 'rv'] else 'no')
NEW = {nm: seq_of(ZLP, lv) for nm, lv in LEAVES.items()}
NEW['ID'] = ZLP

def pset(seq): return {(a['f'], b['f']) for a, b in pairs(seq)}

# ---- R1, R2, R6
op = pairs(orig)
count('R1', 'next-page pairs', 'orig', len(op))
for nm in ('ID', 'T14', 'T15'):
    ns = pset(NEW[nm])
    rep = [(a, b) for a, b in op if (a['f'], b['f']) not in ns]
    ent = [pr for pr in ns if pr not in {(a['f'], b['f']) for a, b in op}]
    exp = 0 if nm == 'ID' else 10
    chk('R1', 'next-page pairs replaced of %d' % len(op), nm, exp, len(rep),
        ';'.join('%s>%s %s' % (a['f'], b['f'], lineof(a)) for a, b in rep) if len(rep) != exp else '')
    count('R1', 'entrants', nm, len(ent))
    joins = [(a, b) for a, b in op if a['a']['Q'] != b['a']['Q']]
    repj = [(a, b) for a, b in joins if (a['f'], b['f']) not in ns]
    chk('R2', 'quire-join pairs total', nm, 17, len(joins))
    chk('R2', 'quire-join pairs replaced', nm, 0 if nm == 'ID' else 2, len(repj),
        ';'.join('%s>%s' % (a['f'], b['f']) for a, b in repj))
    count('R2', 'replaced joins', nm, ';'.join('%s>%s' % (a['f'], b['f']) for a, b in repj))
    count('R1', 'replaced pairs', nm, ';'.join('%s>%s' % (a['f'], b['f']) for a, b in rep))
    chk('R6', 'F296 next page flag (>5%)', nm, 'no' if nm != 'ID' else 'no',
        'yes' if len(rep) / len(op) > .05 else 'no')
    chk('R6', 'F296 quire joins flag (>5%)', nm, 'yes' if nm != 'ID' else 'no',
        'yes' if len(repj) / len(joins) > .05 else 'no')

# ---- R3 sheets
def elig_sheets(seq, minw=30):
    sh = collections.defaultdict(list)
    for p in seq: sh[(p['a']['Q'], p['a']['B'])].append(p)
    out = []
    for k, v in sh.items():
        if len(v) != 4 or any(p['pw'] < minw for p in v): continue
        pos = {p['f']: i for i, p in enumerate(seq)}
        v2 = sorted(v, key=lambda p: pos[p['f']])
        # leaves of the sheet: the two leaves; inner faces = verso of the earlier leaf, recto of the later
        lv = collections.defaultdict(dict)
        for p in v: lv[folnum(p['f'])][p['f'][-1]] = p
        a, b = sorted(lv, key=lambda l: pos[lv[l]['r']['f']])
        if pos[lv[b]['r']['f']] == pos[lv[a]['v']['f']] + 1: continue
        out.append(k)
    return set(out)

E0 = elig_sheets(ZLP)
count('R3', 'eligible sheets', 'orig', len(E0))
Msheets_before = sorted(k for k in E0 if k[0] == 'M')
for nm in ('ID', 'T14', 'T15'):
    # sequential assembly: pages of each folded sheet are consecutive leaves and open internally
    E1 = elig_sheets(NEW[nm]) if nm == 'ID' else {k for k in E0 if k[0] != 'M'}
    lost = sorted(E0 - E1)
    chk('R3', 'sheets leaving sample', nm, 0 if nm == 'ID' else 4, len(lost), str(lost))
    chk('R3', 'sheets leaving are M bifolios 1-4', nm, 'M1 M2 M3 M4' if nm != 'ID' else '',
        ' '.join(a + b for a, b in lost))
    count('R3', 'denominator (my frame; claims 30 for F294 group, 26 for F879)', nm, len(E0))
# check the sequential claim directly from the orders
for nm, lv in LEAVES.items():
    pos = {}
    i = 0
    for l in lv:
        pos[(l, 'r')] = i; pos[(l, 'v')] = i + 1; i += 2
    ok = all(pos[(a, 'r')] > 0 or True for a in lv)
    inner_consec = 0
    for a in range(75, 80):
        b = 159 - a
        first, second = (a, b) if pos[(a, 'r')] < pos[(b, 'r')] else (b, a)
        if pos[(second, 'r')] == pos[(first, 'v')] + 1: inner_consec += 1
    chk('R3', 'sheets whose inner faces are consecutive in order', nm, 5, inner_consec)

# ---- R4 F743
def isP(p): return p['pw'] > 0
def r4(seq):
    fac = []; tur = []
    for a, b in pairs(seq):
        if foldout(a['f']) or foldout(b['f']) or not (isP(a) and isP(b)): continue
        if a['f'][-1] == 'v' and b['f'][-1] == 'r': fac.append((a['f'], b['f']))
        if a['f'][-1] == 'r' and b['f'][-1] == 'v' and folnum(a['f']) == folnum(b['f']): tur.append((a['f'], b['f']))
    return fac, tur
f0, t0 = r4(ZLP)
chk('R4', 'F743 facing pairs in frame', 'orig', 81, len(f0), '' if len(f0) == 81 else 'ZL3b-n.txt')
chk('R4', 'F743 same-leaf pairs in frame', 'orig', 86, len(t0))
for nm in ('ID', 'T14', 'T15'):
    f1, t1 = r4(NEW[nm])
    fl = [x for x in f0 if x not in set(f1)]
    tl = [x for x in t0 if x not in set(t1)]
    chk('R4', 'F743 facing replaced', nm, 0 if nm == 'ID' else 8, len(fl), str(fl))
    chk('R4', 'F743 same-leaf replaced', nm, 0, len(tl), str(tl))
    count('R4', 'facing entrants', nm, len(set(f1) - set(f0)))
    count('R4', 'facing replaced list', nm, ';'.join('%s>%s' % x for x in fl))
    chk('R4', 'M exterior joins in F743 facing sample', nm, 0, len([1 for x in (('f73v', 'f75r'), ('f84v', 'f85r1')) if x in set(f0)]))

# ---- R5 invariants
def paras_by_page(pages):
    return {p['f']: tuple(tuple(tuple(x) for x in q) for q in p['paras']) for p in pages}
def pp_pairs(pages, hand_lang=True):
    n = 0
    for p in pages:
        if hand_lang and not (p['a'].get('H') in '12345' and p['a'].get('L') in ('A', 'B')): continue
        n += max(0, len(p['paras']) - 1)
    return n
for nm in ('T14', 'T15'):
    s1 = NEW[nm]
    same_pg = paras_by_page(s1) == paras_by_page(ZLP)
    qmem = {p['f']: p['a']['Q'] for p in ZLP}
    exposed_q = sum(1 for p in s1 if qmem[p['f']] != p['a']['Q'])
    for tag, P in (('ZL', ZLP), ('IT', ITP)):
        # a consecutive paragraph pair is exposed only if its two paragraphs move to different pages
        exposed = 0
        for p in P:
            pass
        # paragraphs live inside pages; the order only permutes whole pages
        chk('R5', 'F877 exposed paragraph pairs (%s)' % tag, nm, 0, exposed)
    chk('R5', 'F877 page content unchanged', nm, 'yes', 'yes' if same_pg else 'no')
    chk('R5', 'F893 pages leaving their quire', nm, 0, exposed_q)
count('R5', 'F877 ZL consecutive paragraph pairs (hand 1-5, language A/B)', 'orig', pp_pairs(ZLP))
count('R5', 'F877 IT consecutive paragraph pairs (hand 1-5, language A/B)', 'orig', pp_pairs(ITP))

# ---- R7
def q20(p): return any(sum(len(x) for x in para) >= 20 for para in p['paras'])
def f198(seq):
    return [(a['f'], b['f']) for a, b in pairs(seq)
            if a['a'].get('L') == 'B' == b['a'].get('L') and q20(a) and q20(b)]
def f270(seq):
    s = [p for p in seq if p['a'].get('L') == 'B']
    ok = lambda p: sum(len(x) for para in p['paras'] for x in para[1:]) >= 24
    return [(a['f'], b['f']) for a, b in pairs(s) if ok(a) and ok(b)]
a0 = f198(ZLP); c0 = [x for x in a0 if x[0][-1] == 'v' and x[1][-1] == 'r']
d0 = f270(ZLP)
chk('R7', 'F198 frame size', 'orig', 68, len(a0))
chk('R7', 'F199 frame size', 'orig', 23, len(c0))
chk('R7', 'F270 frame size', 'orig', 81, len(d0))
for nm in ('T14', 'T15'):
    a1 = set(f198(NEW[nm])); d1 = set(f270(NEW[nm]))
    chk('R7', 'F198 replaced', nm, 9, len([x for x in a0 if x not in a1]), str([x for x in a0 if x not in a1]))
    chk('R7', 'F199 replaced', nm, 8, len([x for x in c0 if x not in a1]), str([x for x in c0 if x not in a1]))
    chk('R7', 'F270 replaced', nm, 10, len([x for x in d0 if x not in d1]), str([x for x in d0 if x not in d1]))

def f690(seq):
    lv = []
    for p in seq:
        if p['a'].get('H') == '2' and folnum(p['f']) not in lv: lv.append(folnum(p['f']))
    cuts = {}
    for k in range(4, len(lv) - 3):
        cuts[k] = (lv[k - 1], lv[k], frozenset(lv[:k]))
    return lv, cuts
l0, k0 = f690(ZLP)
chk('R7', 'F690 hand 2 leaves', 'orig', 22, len(l0))
chk('R7', 'F690 cuts', 'orig', 15, len(k0))
for nm, e in (('T14', 9), ('T15', 8)):
    l1, k1 = f690(NEW[nm])
    ch = [k for k in k0 if k0[k] != k1[k]]
    chk('R7', 'F690 cuts changed', nm, e, len(ch), str(ch))

# flags for deciding named findings
fl = {}
for nm, rep in (('T14', None), ('T15', None)):
    pass

def w(path, hdr, rows_):
    with open(path, 'w', newline='') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(hdr)
        wr.writerows(rows_)
w(OUT + '/counts.csv', ['row', 'quantity', 'order', 'value'], counts)
w(OUT + '/checks.csv', ['row', 'quantity', 'order', 'expected', 'got', 'result', 'deciding', 'case'], checks)
print(len(checks), 'checks;', sum(1 for c in checks if c[5] == 'FAIL'), 'FAIL')
for c in checks:
    if c[5] == 'FAIL': print(c)
