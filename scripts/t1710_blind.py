"""T1710: independent recount of T693's last-word D by hand. Standard library only.

usage: python3 -I -B scripts/t1710_blind.py DL [conv]
conv: blind (default) or a comma list of overrides, see CONV below.
"""
import math
import random
import re
import sys

DL = sys.argv[1]
CONV = dict(
    brace='delete',      # {..}: delete | keep
    alt='first',         # [a:b]: first | second
    comma='sep',         # ',' : sep | join
    apos='drop',         # apostrophe: drop | unit
    split='none',        # possible-split rule: none | ...
    glyph=True,          # EVA glyph units
    page_min=1,
)
if len(sys.argv) > 2 and sys.argv[2] != 'blind':
    for kv in sys.argv[2].split(','):
        k, v = kv.split('=')
        CONV[k] = {'True': True, 'False': False}.get(v, v)
        if v.isdigit():
            CONV[k] = int(v)

READINGS = [('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'), ('GC2a', 'GC2a-n.txt')]
HEAD = re.compile(r'<(f\w+)>\s+<!(.*)>')
LINE = re.compile(r'<(f\w+)\.(\d+)[^>]*,([^>]*)>\s+(.*)$')
UNIT_EVA = re.compile(r'cth|ckh|cph|cfh|ch|sh|@\d+;|.')
UNIT_CH = re.compile(r'@\d+;|.')


def read(fn):
    pages, order = {}, []
    for l in open(DL + '/ivtff/' + fn, encoding='utf-8', errors='replace').read().split('\n'):
        m = HEAD.match(l)
        if m:
            pages[m.group(1)] = {'hdr': dict(re.findall(r'\$(\w)=(\w+)', m.group(2))), 'lines': []}
            order.append(m.group(1))
            continue
        m = LINE.match(l)
        if m and m.group(3)[1:2] == 'P' and m.group(1) in pages:
            pages[m.group(1)]['lines'].append((int(m.group(2)), m.group(3), m.group(4)))
    return pages, order


def words(txt, eva):
    final = '<$>' in txt
    t = re.sub(r'<[-~]>', '.', txt)
    t = re.sub(r'<[^>]*>', '', t)
    if CONV['brace'] == 'delete':
        t = re.sub(r'\{[^}]*\}', '', t)
    else:
        t = t.replace('{', '').replace('}', '')
    t = re.sub(r'\[([^\[\]:]*):([^\[\]]*)\]', lambda m: m.group(1 if CONV['alt'] == 'first' else 2), t)
    if CONV['apos'] == 'drop':
        t = t.replace("'", '')
    seps = '.,' if CONV['comma'] == 'sep' else '.'
    t = re.sub('[' + re.escape(seps) + ']', '.', t)
    if CONV['comma'] != 'sep':
        t = t.replace(',', '')
    ws = [w for w in t.split('.') if w]
    unit = UNIT_EVA if (eva and CONV['glyph']) else UNIT_CH
    return [len(unit.findall(w)) for w in ws], ws, final


def mean(x):
    return sum(x) / len(x)


def lineD(x):
    return x[-1] - (sum(x) - x[-1]) / (len(x) - 1)


def interval(pg_sum, pg_n, B=2000, seed=663):
    rng = random.Random(seed)
    k = len(pg_sum)
    idx = range(k)
    out = []
    for _ in range(B):
        ch = rng.choices(idx, k=k)
        out.append(sum(pg_sum[i] for i in ch) / sum(pg_n[i] for i in ch))
    out.sort()
    return pct(out, 2.5), pct(out, 97.5)


def pct(s, p):
    pos = (len(s) - 1) * p / 100
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def f6(v, sign=False):
    return ('%+.6f' if sign else '%.6f') % v


def main():
    zl, zorder = read('ZL3b-n.txt')
    hand = {p: (zl[p]['hdr'].get('L'), zl[p]['hdr'].get('H')) for p in zl}
    out = []
    P = out.append
    samples = {}
    inv = {}
    for rname, fn in READINGS:
        pages, order = read(fn)
        eva = rname != 'GC2a'
        for sec in 'AB':
            c = dict(phys=0, nolast=0, split=0, short=0, final=0, main=0, mass=0, fass=0, momit=0, fomit=0)
            for p in order:
                L, H = hand.get(p, (None, None))
                if L != sec or p == 'fRos':
                    continue
                for (n, code, txt) in pages[p]['lines']:
                    c['phys'] += 1
                    lens, ws, fin = words(txt, eva)
                    if not lens:
                        c['nolast'] += 1
                        continue
                    if len(lens) < 4:
                        c['short'] += 1
                        continue
                    key = 'final' if fin else 'main'
                    c[key] += 1
                    ok = (sec == 'A' and H == '1') or (sec == 'B' and H in ('2', '3', '5'))
                    c[('f' if fin else 'm') + ('ass' if ok else 'omit')] += 1
                    if ok:
                        samples.setdefault((rname, sec, H, fin), {}).setdefault(p, []).append(lens)
            inv[(rname, sec)] = c
    P('## Line inventory')
    P('| Reading | Phys | No-last | Short | Main | Final | Main-assigned | Final-assigned | Main-omitted | Final-omitted |')
    P('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    for (rname, sec), c in sorted(inv.items(), key=lambda kv: (kv[0][0] != 'ZL3b', kv[0][0] != 'IT2a', kv[0][1])):
        P('| %s-%s | %d | %d | %d | %d | %d | %d | %d | %d | %d |' % (
            rname, sec, c['phys'], c['nolast'], c['short'], c['main'], c['final'], c['mass'], c['fass'], c['momit'], c['fomit']))
    P('')
    P('## Continuing lines')
    P('| Reading | Hand | Pages | Lines | Final | Word-SD | Null-SD | Mean | Low | High | Mean/null-SD | brute-null-SD |')
    P('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    rows = {}
    for rname, _ in READINGS:
        for sec, H in (('A', '1'), ('B', '2'), ('B', '3'), ('B', '5')):
            main = samples.get((rname, sec, H, False), {})
            plist = sorted(main)
            alll = [x for p in plist for x in main[p]]
            tok = [v for x in alll for v in x]
            mu = mean(tok)
            sd = math.sqrt(sum((v - mu) ** 2 for v in tok) / len(tok))
            pg_sum = [sum(lineD(x) / sd for x in main[p]) for p in plist]
            pg_n = [len(main[p]) for p in plist]
            N = sum(pg_n)
            md = sum(pg_sum) / N
            nv = 0.0
            bv = 0.0
            for x in alll:
                n = len(x)
                nv += (n * sum(v * v for v in x) - sum(x) ** 2) / (n - 1) ** 2
                ds = [(x[i] - (sum(x) - x[i]) / (n - 1)) for i in range(n)]
                m0 = sum(ds) / n
                bv += sum((d - m0) ** 2 for d in ds) / n
            nsd = math.sqrt(nv) / sd / N
            bsd = math.sqrt(bv) / sd / N
            lo, hi = interval(pg_sum, pg_n)
            fin = sum(len(v) for v in samples.get((rname, sec, H, True), {}).values())
            rows[(rname, sec, H)] = dict(plist=plist, alll=alll, sd=sd, nsd=nsd, md=md, lo=lo, hi=hi,
                                         pg_n=pg_n, N=N)
            P('| %s-%s | %s | %d | %d | %d | %.5f | %.7f | %s | %s | %s | %s | %.7f |' % (
                rname, sec, H, len(plist), N, fin, sd, nsd, f6(md, 1), f6(lo, 1), f6(hi, 1), '%+.4f' % (md / nsd), bsd))
    P('')
    P('## Paragraph-final (continuing-line SD)')
    P('| Reading | Hand | Pages | Lines | Mean | Low | High |')
    P('| --- | --- | --- | --- | --- | --- | --- |')
    for (rname, sec, H), r in rows.items():
        fm = samples.get((rname, sec, H, True), {})
        pl = sorted(fm)
        ps = [sum(lineD(x) / r['sd'] for x in fm[p]) for p in pl]
        pn = [len(fm[p]) for p in pl]
        if not pl:
            continue
        lo, hi = interval(ps, pn)
        P('| %s-%s | %s | %d | %d | %s | %s | %s |' % (rname, sec, H, len(pl), sum(pn), f6(sum(ps) / sum(pn), 1), f6(lo, 1), f6(hi, 1)))
    P('')
    P('## Calibration (200 shuffles) and plants (first 20)')
    P('| Reading | Hand | Mean | Variance | Mean-in-SE | Unplanted-neg | Detections | Status |')
    P('| --- | --- | --- | --- | --- | --- | --- | --- |')
    pooled = []
    cal = {}
    for (rname, sec, H), r in rows.items():
        rng = random.Random(663)
        base = [sorted(x) for x in r['alll']]
        sd = r['sd']
        pages_of = []
        for pp, n in zip(r['plist'], r['pg_n']):
            pages_of.append(n)
        stds = []
        det = neg = 0
        for d in range(200):
            tot = []
            ptot = []
            for x in base:
                y = x[:]
                rng.shuffle(y)
                tot.append(lineD(y) / sd)
                if d < 20:
                    y2 = y[:]
                    y2[-1] -= 0.12 * sd
                    ptot.append(lineD(y2) / sd)
            stds.append(sum(tot) / len(tot) / r['nsd'])
            if d < 20:
                cuts = []
                off = 0
                ps0 = []
                ps1 = []
                for n in pages_of:
                    ps0.append(sum(tot[off:off + n]))
                    ps1.append(sum(ptot[off:off + n]))
                    off += n
                if interval(ps1, pages_of)[1] < 0:
                    det += 1
                if interval(ps0, pages_of)[1] < 0:
                    neg += 1
                cal.setdefault((rname, sec, H), []).append(sum(ptot) / len(ptot) - sum(tot) / len(tot))
        pooled += stds
        m = mean(stds)
        v = sum((s - m) ** 2 for s in stds) / 200
        rows[(rname, sec, H)].update(cm=m, cv=v, det=det)
        P('| %s-%s | %s | %s | %.6f | %s | %d | %d | %s |' % (
            rname, sec, H, f6(m, 1), v, '%+.5f' % (m * math.sqrt(200)), neg, det, 'testable' if det >= 16 else 'untestable'))
    pm = mean(pooled)
    pv = sum((s - pm) ** 2 for s in pooled) / len(pooled)
    P('')
    P('%d draws. Mean %s, variance %.6f, max |text mean in SE| %.5f' % (
        len(pooled), f6(pm, 1), pv, max(abs(r['cm']) * math.sqrt(200) for r in rows.values())))
    sh = [v for vs in cal.values() for v in vs]
    P('plant shift in mean D: min %.6f max %.6f (0.12 SD/line mean over lines = -0.12 expected on D scale: %.6f)' % (
        min(sh), max(sh), mean(sh)))
    P('')
    P('## Decision')
    zb = [(H, rows[('ZL3b', 'B', H)]) for H in '235']
    test = [(H, r) for H, r in zb if r['det'] >= 16]
    below = [H for H, r in test if r['hi'] < 0]
    if len(test) < 2:
        call = 'untestable'
    elif len(below) == len(test):
        call = 'shared'
    elif len(below) == 1 and all(r['lo'] < 0 < r['hi'] for H, r in test if H not in below):
        call = "one hand's"
    else:
        call = 'mixed'
    P('ZL B testable hands %s, below zero %s: %s' % (','.join(H for H, r in test), ','.join(below), call))
    print('\n'.join(out))


main()
