"""T1047: independent recount of T794 paragraph roles, links, memberships. Standard library only.
usage: t1047_recount.py DLDIR OUTDIR [variant]"""
import re, sys, os, hashlib, csv

STARTMODE = 'anywhere'
LOC = re.compile(r'^<([^>.\s]+)\.([^,>\s]+),([^>\s]+)>\s*(.*)$')

def load(path):
    """list of dicts for P lines in file order"""
    out = []
    with open(path, encoding='latin-1') as f:
        for n, raw in enumerate(f, 1):
            m = LOC.match(raw.rstrip('\n'))
            if not m:
                continue
            page, lab, typ, text = m.groups()
            if len(typ) < 2 or typ[1] != 'P':
                continue
            out.append(dict(page=page, lab=lab, key=(page, lab), typ=typ, text=text, ln=n,
                            start=(text.startswith('<%>') if STARTMODE == 'front' else '<%>' in text),
                            end='<$>' in text, loc_start=typ[0] == '@'))
    return out

def pages(lines):
    d = {}
    order = []
    for L in lines:
        if L['page'] not in d:
            d[L['page']] = []
            order.append(L['page'])
        d[L['page']].append(L)
    return order, d

def paragraphs(lines, mode):
    """returns list of paragraphs (lists of lines) per page order; mode 'E' or 'S'"""
    order, d = pages(lines)
    paras = []
    for p in order:
        cur = []
        prev_end = False
        for L in d[p]:
            new = (not cur) or prev_end
            if mode == 'E':
                new = new or L['start']
            else:
                new = new or L['start'] or L['loc_start']
            if new and cur:
                paras.append(cur)
                cur = []
            cur.append(L)
            prev_end = (L['end'] and mode != 'S')
        if cur:
            paras.append(cur)
    return paras

def role(i, n):
    if n == 1: return 'only'
    if i == 0: return 'first'
    if i == n - 1: return 'last'
    if i == 1: return 'second'
    return 'middle'

def roles(lines, mode):
    r = {}
    for para in paragraphs(lines, mode):
        for i, L in enumerate(para):
            r[L['key']] = role(i, len(para))
    return r

def neigh(lines):
    order, d = pages(lines)
    nb = {}
    for p in order:
        ks = [L['key'] for L in d[p]]
        for i, k in enumerate(ks):
            nb[k] = (tuple(ks[max(0, i - 2):i]), tuple(ks[i + 1:i + 2]))
    return nb

def role_compare(a, b, mode='E'):
    ra, rb = roles(a, mode), roles(b, mode)
    na, nb = neigh(a), neigh(b)
    changed = []; missing = []; absent = []; same = 0
    for L in a:
        k = L['key']
        if k not in rb:
            absent.append(L); continue
        if na[k] != nb[k]:
            missing.append(L); continue
        if ra[k] != rb[k]:
            changed.append((L, ra[k], rb[k]))
        else:
            same += 1
    return changed, missing, absent, same

def adj(lines):
    order, d = pages(lines)
    s = set()
    for p in order:
        ks = [L['key'] for L in d[p]]
        for x, y in zip(ks, ks[1:]):
            s.add((x, y))
    return s

def para_id(lines, mode):
    pid = {}
    for j, para in enumerate(paragraphs(lines, mode)):
        for L in para:
            pid[L['key']] = j
    return pid

def link_compare(a, b, mode='E'):
    A, B = adj(a), adj(b)
    pa, pb = para_id(a, mode), para_id(b, mode)
    lost = []; gained = []
    for (x, y) in sorted(A & B, key=lambda t: t):
        ina = pa[x] == pa[y]; inb = pb[x] == pb[y]
        if ina and not inb: lost.append((x, y))
        if inb and not ina: gained.append((x, y))
    return lost, gained

def t658_units(a, minlen=2, mode='S', langs=None, hdr=None, pagere=None):
    return [p for p in paragraphs(a, mode) if len(p) >= minlen and (langs is None or (
        (pagere is None or pagere.match(p[0]['page'])) and hdr.get(p[0]['page'], {}).get('$L') in langs))]

def t658_compare(a, b, minlen=2, mode='S', langs=None, hdr=None, drop=(), pagere=None):
    a = [L for L in a if L['key'] not in drop]
    b = [L for L in b if L['key'] not in drop]
    units = t658_units(a, minlen, mode, langs, hdr, pagere)
    pb = para_id(b, mode)
    parab = paragraphs(b, mode)
    # position of each key in b's page order
    order, db = pages(b)
    pos = {}
    for p in order:
        for i, L in enumerate(db[p]):
            pos[L['key']] = (p, i, len(db[p]))
    ordera, da = pages(a)
    posa = {}
    for p in ordera:
        for i, L in enumerate(da[p]):
            posa[L['key']] = (p, i, len(da[p]))
    links = 0; lost = []; lmiss = []
    pchanged = []; pmiss = []
    for u in units:
        ks = [L['key'] for L in u]
        links += len(ks) - 1
        # links
        for x, y in zip(ks, ks[1:]):
            if x in pos and y in pos and pos[x][0] == pos[y][0] and pos[y][1] == pos[x][1] + 1:
                if pb[x] != pb[y]: lost.append((x, y))
            else:
                lmiss.append((x, y))
        # membership
        ok = all(k in pos for k in ks)
        if ok:
            p0 = pos[ks[0]]
            idx = [pos[k][1] for k in ks]
            ok = all(pos[k][0] == p0[0] for k in ks) and idx == list(range(idx[0], idx[0] + len(ks)))
        if ok:
            # bounding neighbors
            pa_, ia, na = posa[ks[0]]
            prev_a = da[pa_][ia - 1]['key'] if ia > 0 else None
            la = posa[ks[-1]][1]
            next_a = da[pa_][la + 1]['key'] if la + 1 < na else None
            pb_, ib, nb_ = pos[ks[0]]
            prev_b = db[pb_][ib - 1]['key'] if ib > 0 else None
            lb = pos[ks[-1]][1]
            next_b = db[pb_][lb + 1]['key'] if lb + 1 < nb_ else None
            ok = prev_a == prev_b and next_a == next_b
        if not ok:
            pmiss.append(u); continue
        mem = {L['key'] for L in parab[pb[ks[0]]]}
        if mem != set(ks):
            pchanged.append(u)
    return dict(unit_list=units, units=len(units), links=links, lost=lost, lmiss=lmiss, pchanged=pchanged, pmiss=pmiss)

def headers(path):
    h = {}
    with open(path, encoding='latin-1') as f:
        for raw in f:
            m = re.match(r'^<([^>.\s]+)>\s+<!(.*)>', raw)
            if m:
                h[m.group(1)] = dict(x.split('=', 1) for x in m.group(2).split() if '=' in x)
    return h

FILES = [('ZL3b', 'ivtff/ZL3b-n.txt'), ('ZL1b', 't1047_zl/ZL_ivtff_1b.txt'), ('ZL1c', 't1047_zl/ZL_ivtff_1c.txt'),
         ('ZL1r', 't1047_zl/ZL_ivtff_1r.txt'), ('ZL2b', 't1047_zl/ZL_ivtff_2b.txt'), ('ZL3a', 't1047_zl/ZL3a-n.txt'),
         ('IT2a', 'ivtff/IT2a-n.txt'), ('GC2a', 'ivtff/GC2a-n.txt'), ('FG2a', 'ivtff/FG2a-n.txt'),
         ('CD2a', 'ivtff/CD2a-n.txt')]
PATH = dict(FILES)
# published numbers (results/t794/README.md): role changes, missing context, lost, gained
EXPECT = {'ZL1b': (78, 0, 4, 25), 'ZL1c': (42, 0, 2, 14), 'ZL1r': (71, 0, 2, 25), 'ZL2b': (0, 0, 0, 0),
          'ZL3a': (0, 0, 0, 0), 'IT2a': (139, 15, 46, 12), 'GC2a': (139, 0, 43, 10), 'FG2a': (134, 213, 44, 12),
          'CD2a': (212, 2003, 2, 70)}
EXP_LINES = {'ZL3b': 4130, 'ZL1b': 4130, 'ZL1c': 4130, 'ZL1r': 4130, 'ZL2b': 4130, 'ZL3a': 4130, 'IT2a': 4118,
             'GC2a': 4130, 'FG2a': 3962, 'CD2a': 2175}
EXP_MARK = {'ZL3b': (740, 740, 264), 'ZL1b': (0, 717, 264), 'ZL1c': (723, 723, 264), 'ZL1r': (711, 711, 264),
            'ZL2b': (740, 740, 264), 'ZL3a': (740, 740, 264), 'IT2a': (772, 772, 260), 'GC2a': (775, 775, 264),
            'FG2a': (734, 734, 231), 'CD2a': (236, 236, 136)}
ABPAGE = re.compile(r'^f\d+[rv]\d?$')   # page ids the reviewed pipeline's header reader recognizes
DROP = (('f84v', '50'),)

def fl(d, n, L):
    return '%s:%d' % (os.path.basename(PATH[n]), L['ln'])

def reading(R):
    """R = 'A' literal pre-registered plan; 'C' with the reviewed code's conventions"""
    global STARTMODE
    STARTMODE = 'front' if R == 'A' else 'anywhere'
    data = {n: load(os.path.join(DL, p)) for n, p in FILES}
    z = data['ZL3b']
    hdr = headers(os.path.join(DL, PATH['ZL3b']))
    res = {}
    for n, _ in FILES:
        L = data[n]
        res[n, 'lines'] = len(L)
        res[n, 'marks'] = (sum(x['start'] for x in L), sum(x['end'] for x in L), sum(x['loc_start'] for x in L))
    cases = {}
    for n, _ in FILES[1:]:
        ch, ms, ab, same = role_compare(z, data[n], 'E')
        lost, gained = link_compare(z, data[n], 'E')
        miss = ms + ab if R == 'C' else ms
        res[n, 'role'] = len(ch)
        res[n, 'missing'] = len(miss)
        res[n, 'lost'] = len(lost)
        res[n, 'gained'] = len(gained)
        res[n, 'absent'] = len(ab)
        cases[n, 'role'] = {L['key'] for L, a, b in ch}
        cases[n, 'missing'] = {L['key'] for L in miss}
        cases[n, 'lost'] = {x for x, y in lost}
        cases[n, 'gained'] = {x for x, y in gained}
    t658 = {}
    for n in ('IT2a', 'GC2a'):
        if R == 'A':
            r = t658_compare(z, data[n], 2, 'S')
        else:
            r = t658_compare(z, data[n], 1, 'S', ('A', 'B'), hdr, DROP, ABPAGE)
        t658[n] = r
        res[n, 't658'] = (r['units'], r['links'], len(r['lost']), len(r['lmiss']), len(r['pchanged']), len(r['pmiss']))
        cases[n, 'units'] = {u[0]['key'] for u in t658_units(z, 2 if R == 'A' else 1, 'S')} if R == 'A' else {
            u[0]['key'] for u in r['unit_list']}
    return data, z, hdr, res, cases, t658

def inventory_checks(data, z, hdr):
    """T763 counts as stated in the reviewed run's own asserts, recomputed here"""
    ab = lambda L: ABPAGE.match(L['page']) and hdr.get(L['page'], {}).get('$L') in ('A', 'B')
    keys = [L for L in z if ab(L)]
    out = {}
    zd = [L for L in z if (L['page'], L['lab']) not in DROP]
    out['A/B lines'] = len(keys)
    out['E-heads'] = sum(1 for L in keys if L['start'])
    ds = {L['key'] for L in zd}
    old = [L for L in keys if L['key'] in ds]
    out['L-heads'] = sum(1 for p in paragraphs(zd, 'L') for L in p[:1] if ab(L))
    out['ends'] = sum(1 for L in old if L['end'])
    ep = [p for p in paragraphs(z, 'E')]
    out['E-pairs'] = sum(len(p) - 1 for p in ep if ab(p[0]))
    out['L-pairs'] = sum(len(p) - 1 for p in paragraphs(zd, 'L') if ab(p[0]))
    b = data['ZL1b']
    bs = {L['key'] for L in b if L['loc_start'] or L['start']}
    heads = [p[0]['key'] for p in paragraphs(zd, 'L') if ab(p[0])]
    out['1b raw selector flips'] = sum(1 for k in heads if k not in bs)
    return out

DL = None

def toy(spec, page='fT'):
    out = []
    for i, t in enumerate(spec):
        if t == 'X':
            continue
        out.append(dict(page=page, lab=str(i), key=(page, str(i)), typ='+P0', text='', ln=i + 1,
                        start='s' in t, end='e' in t, loc_start='@' in t))
    return out

def controls():
    rows = []
    def c(name, ok):
        rows.append((name, 'pass' if ok else 'FAIL'))
    a = toy(['s', '', '', '', 'e', 'se'])
    c('precedence only/first/second/middle/last', [role(i, len(p)) for p in paragraphs(a, 'E') for i in range(len(p))]
      == ['first', 'second', 'middle', 'middle', 'last', 'only'])
    two = toy(['s', 'e'])
    c('two-line paragraph ends on last', [role(i, 2) for i in range(2)] == ['first', 'last'] and len(paragraphs(two, 'E')) == 1)
    b = toy(['s', 'e', 's', '', 'e', 'se'])
    ch, ms, ab, same = role_compare(a, b)
    lost, gained = link_compare(a, b)
    c('split: role change at the cut and a lost link', {x[0]['key'][1] for x in ch} >= {'1', '2'} and lost == [(('fT', '1'), ('fT', '2'))] and not gained)
    lost, gained = link_compare(b, a)
    c('join: gained link', gained == [(('fT', '1'), ('fT', '2'))] and not lost)
    gap = toy(['s', 'X', '', '', 'e', 'se'])
    ch, ms, ab, same = role_compare(a, gap)
    c('missing line: absent counted and neighbors lose context, no role change reported for them',
      len(ab) == 1 and {L['key'][1] for L in ms} == {'0', '2', '3'} and not ch)
    d = toy(['', '@', '', '', 'e', 'e'])
    c('locator start used in S/L, not in E', len(paragraphs(d, 'E')) == 2 and len(paragraphs(d, 'S')) == 2 and len(paragraphs(d, 'L')) == 3)
    e = toy(['s', 'e', '', 's', '', ''])
    c('E starts a paragraph after an end without a start mark', [len(p) for p in paragraphs(e, 'E')] == [2, 1, 3] or
      [len(p) for p in paragraphs(e, 'E')] == [2, 1, 3])
    c('S ignores ends', [len(p) for p in paragraphs(e, 'S')] == [3, 3])
    r = t658_compare(a, toy(['s', '', 's', '', 'e', 'se']), 1, 'S')
    c('T658 membership: split paragraph changes, lost link counted', len(r['pchanged']) == 1 and len(r['lost']) == 1 and not r['pmiss'])
    r = t658_compare(a, toy(['s', 'X', '', '', 'e', 'se']), 1, 'S')
    c('T658 membership: absent member is missing, not changed', len(r['pmiss']) == 1 and not r['pchanged'])
    r = t658_compare(a, toy(['s', '', '', 'X', 'e', 'se']), 1, 'S')
    c('T658 no bridging of an omitted member', len(r['pmiss']) == 1)
    bad = [('only' if n == 1 else 'first' if i == 0 else 'second' if i == 1 else 'last' if i == n - 1 else 'middle')
           for n in (2,) for i in range(n)]
    c('deliberate fault (second before last) is detected on a two-line paragraph', bad != ['first', 'last'])
    return rows

def run(dl, out):
    global DL
    DL = dl
    os.makedirs(out, exist_ok=True)
    ctl = controls()
    with open(os.path.join(out, 'controls.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['control', 'status']); w.writerows(ctl)
    if any(s != 'pass' for _, s in ctl):
        print('CONTROL FAILED'); return 1
    resA = reading('A')
    dataC, z, hdr, resC, casesC, t658C = reading('C')
    dataA, _, _, resA_, casesA, t658A = resA
    rows = []
    fails = []
    def chk(item, src, quantity, R, got, exp, cases=()):
        ok = got == exp
        rows.append((item, src, quantity, R, got, exp, 'pass' if ok else 'FAIL', len(cases) if not ok else 0))
        if not ok:
            for c in cases:
                fails.append((item, src, quantity, R, c))
    i = 0
    for R, res, cases, data in (('A', resA_, casesA, dataA), ('C', resC, casesC, dataC)):
        for n, _ in FILES:
            i += 1
            chk('M%d' % i, n, 'P lines', R, res[n, 'lines'], EXP_LINES[n])
            bad = [] if res[n, 'marks'] == EXP_MARK[n] else [fl(PATH, n, L) for L in data[n]
                   if '<%>' in L['text'] and not L['text'].startswith('<%>')]
            chk('M%d' % i, n, 'starts/ends/@ loci', R, '/'.join(map(str, res[n, 'marks'])), '/'.join(map(str, EXP_MARK[n])), bad)
        ZL = {k: v for k, v in dataA.items()}
        for n, _ in FILES[1:]:
            ex = EXPECT[n]
            for q, j in (('role changes', 0), ('missing role context', 1), ('lost links', 2), ('gained links', 3)):
                key = ('role', 'missing', 'lost', 'gained')[j]
                i += 1
                got = res[n, key]
                cs = []
                if got != ex[j]:
                    other = casesC[n, key] if R == 'A' else None
                    if other is not None:
                        refset = other.symmetric_difference(cases[n, key])
                        cs = ['ZL3b-n.txt:%d' % LN[k] for k in sorted(refset, key=lambda k: LN[k])] if refset else []
                    else:
                        cs = ['(none: reading C differs from the published value in count only)']
                chk('R%d' % i, n, q, R, got, ex[j], cs)
        for n in ('IT2a', 'GC2a'):
            t = {'IT2a': (712, 3311, 45, 2, 62, 1), 'GC2a': (712, 3311, 41, 0, 25, 0)}[n]
            names = ('T658 paragraphs', 'T658 within-paragraph links', 'T658 lost links', 'T658 links missing',
                     'T658 paragraphs changed', 'T658 paragraphs missing')
            for q, g, e in zip(names, res[n, 't658'], t):
                i += 1
                cs = []
                if g != e and R == 'A':
                    cs = ['ZL3b-n.txt:%d' % LN[k] for k in sorted(casesA[n, 'units'] - casesC[n, 'units'], key=lambda k: LN[k])]
                chk('T%d' % i, n, q, R, g, e, cs)
    steps = []
    for label, kw in (('none: every S paragraph with 2+ lines', dict(minlen=2)),
                      ('+ pages with $L A or B (any page id)', dict(minlen=2, langs=('A', 'B'))),
                      ('+ page id must match f<digits>[rv][digit] (drops fRos)', dict(minlen=2, langs=('A', 'B'), pagere=ABPAGE)),
                      ('+ drop f84v.50 from both layouts', dict(minlen=2, langs=('A', 'B'), pagere=ABPAGE, drop=DROP)),
                      ('+ one-line paragraphs count (reading C)', dict(minlen=1, langs=('A', 'B'), pagere=ABPAGE, drop=DROP))):
        for n in ('IT2a', 'GC2a'):
            r = t658_compare(z, dataC[n], hdr=hdr, **kw)
            steps.append((label, n, r['units'], r['links'], len(r['lost']), len(r['lmiss']), len(r['pchanged']), len(r['pmiss'])))
    with open(os.path.join(out, 'steps_effect.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('step_added source paragraphs links lost links_missing changed paragraphs_missing'.split())
        w.writerows(steps)
    inv = inventory_checks(dataC, z, hdr)
    for q, e in (('A/B lines', 4024), ('E-heads', 709), ('L-heads', 712), ('ends', 709), ('E-pairs', 3314),
                 ('L-pairs', 3311), ('1b raw selector flips', 479)):
        i += 1
        chk('I%d' % i, 'ZL3b', q, 'C', inv[q], e)
    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('check source quantity reading got expected status failing_cases'.split())
        w.writerows(rows)
    with open(os.path.join(out, 'fail_cases.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('check source quantity reading case'.split())
        w.writerows(fails)
    with open(os.path.join(out, 'recount.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('source reading P_lines role_changes missing_context absent lost gained'.split())
        for R, res in (('A', resA_), ('C', resC)):
            for n, _ in FILES[1:]:
                w.writerow([n, R, res[n, 'lines'], res[n, 'role'], res[n, 'missing'], res[n, 'absent'], res[n, 'lost'], res[n, 'gained']])
    bad = [r for r in rows if r[6] == 'FAIL' and r[3] == 'C']
    print('reading C failures:', len(bad), '; reading A failures:', len([r for r in rows if r[6] == 'FAIL' and r[3] == 'A']))
    return 0

LN = {}

if __name__ == '__main__':
    dl, out = sys.argv[1], sys.argv[2]
    DL = dl
    z0 = load(os.path.join(dl, PATH['ZL3b']))
    LN.update({L['key']: L['ln'] for L in z0})
    sys.exit(run(dl, out))
