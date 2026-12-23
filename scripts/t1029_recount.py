"""T1029: independent recount of the plume (ch/sh) and loop (k/t) disagreements between ZL3b and IT2a.

Usage: python3 -I -B t1029_recount.py DATA_DIR OUT_DIR [pass1|pass2]
Standard library only.
"""
import re, sys, os, csv, itertools
from fractions import Fraction
from math import comb

PASS1 = dict(ptype='any', gap='split', alt='first', brace='strip', apos='keep', page='any', comma='any',
             order='comment_first')
# Reviewed convention, read from the T442 reader and T862 gate after pass 1 was frozen:
# pages named f<digits>[rv][digit] only (fRos excluded); P locus type is P plus any suffix; [a:b] resolved
# before comments and <@..> tags are removed; braces dropped, contents kept; apostrophes kept (unreadable);
# <-> and <~> split words; a comma counts when the first separator before some token is a comma and no
# gap sits in that separator run.
PASS2 = dict(ptype='any', gap='split', alt='first', brace='strip', apos='keep', page='f_digits', comma='run',
             order='alt_first')

LOC = re.compile(r'^<(f[^.>]*)\.([^,>]*),([^>]*)>\s*(.*?)\s*$')
HDR = re.compile(r'^<(f[^.>]*)>\s+<!(.*)>')
PAGE = re.compile(r'f\d+[rv]\d?$')
UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
WORD = re.compile(r'[a-z]+$')


def load(path):
    """returns page->lang map (None if absent) and list of (lineno, page, num, typ, text)"""
    langs, rows = {}, []
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if line.startswith('#'):
                continue
            m = HDR.match(line)
            if m:
                lm = re.search(r'\$L=(\w)', m.group(2))
                langs[m.group(1)] = lm.group(1) if lm else None
                continue
            m = LOC.match(line)
            if m:
                rows.append((n, m.group(1), m.group(2), m.group(3), m.group(4)))
    return langs, rows


def tokens(text, cv):
    t = text
    def alts(t):
        while True:
            t2 = re.sub(r'\[([^\]:]*):[^\]]*\]', (lambda m: m.group(1)) if cv['alt'] == 'first' else (lambda m: '?'), t)
            if t2 == t:
                return t
            t = t2
    if cv['order'] == 'alt_first':
        t = alts(t)
        t = re.sub(r'<!.*?>|<@[^>]*>', '', t)
    else:
        t = re.sub(r'<!.*?>', '', t)
        t = alts(t)
    t = t.replace('<%>', '').replace('<$>', '')
    gap = '\x01' if cv['gap'] == 'split' else ''
    t = re.sub(r'<[-~]>', gap, t)
    t = re.sub(r'<[^>]*>', '', t)
    if cv['brace'] == 'strip':
        t = t.replace('{', '').replace('}', '')
    if cv['apos'] == 'drop':
        t = t.replace("'", '')
    t = ''.join(c for c in t if not c.isspace())
    if cv['comma'] == 'any':
        comma = ',' in t
        toks = [x for x in re.split('[.,\x01]', t) if x != '']
    else:
        comma = False
        toks, run = [], ''
        cur = ''
        for ch in t + '.':
            if ch in '.,\x01':
                if cur:
                    toks.append(cur)
                    if run[:1] == ',':
                        comma = True
                    cur, run = '', ''
                kind = ch
                run = kind if not run or (kind == '\x01') else run
                if kind == '\x01':
                    run = '\x01'
            else:
                cur += ch
        # note: a comma in the separator run before the first token counts; trailing run ignored
    return toks, comma


def is_p(typ, cv):
    if len(typ) < 2 or typ[1] != 'P':
        return False
    return True if cv['ptype'] == 'any' else typ[2:3].isdigit()


def analyze(zl, it, cv):
    zlang, zrows = zl
    _, irows = it
    ab = {p for p, l in zlang.items() if l in ('A', 'B') and (cv['page'] == 'any' or PAGE.match(p))}
    def keyed(rows):
        d = {}
        for n, p, num, typ, text in rows:
            if p in ab and is_p(typ, cv) and num.isdigit():
                d.setdefault((p, int(num)), []).append((n, text))
        return d
    zk, ik = keyed(zrows), keyed(irows)
    allk = set(zk) | set(ik)
    cov = dict(keys=len(allk), nopair=0, unequal=0, equal=0, words=0, readable=0, matching=0, withsite=0)
    pages = {}   # page -> [a,b,dp,dk,a_nc,b_nc,dp_nc,dk_nc]
    cases = []   # (file, line, kind, detail)
    for k in sorted(allk):
        if len(zk.get(k, [])) != 1 or len(ik.get(k, [])) != 1:
            cov['nopair'] += 1
            for fn, dd in (('ZL3b-n.txt', zk), ('IT2a-n.txt', ik)):
                for ln, _ in dd.get(k, []):
                    cases.append((fn, ln, 'nopair', '%s.%d count ZL %d IT %d' % (k[0], k[1], len(zk.get(k, [])), len(ik.get(k, [])))))
            continue
        (zn, zt), (inn, itx) = zk[k][0], ik[k][0]
        zt_, zc = tokens(zt, cv)
        it_, ic = tokens(itx, cv)
        nocomma = not (zc or ic)
        if len(zt_) != len(it_):
            cov['unequal'] += 1
            cases.append(('ZL3b-n.txt', zn, 'unequal', '%s:%d vs %d' % (k, len(zt_), len(it_))))
            continue
        cov['equal'] += 1
        for w1, w2 in zip(zt_, it_):
            cov['words'] += 1
            if not (WORD.match(w1) and WORD.match(w2)):
                continue
            cov['readable'] += 1
            u1, u2 = UNIT.findall(w1), UNIT.findall(w2)
            fam = lambda u: 'P' if u in ('ch', 'sh') else 'K' if u in ('k', 't') else u
            if [fam(u) for u in u1] != [fam(u) for u in u2]:
                continue
            cov['matching'] += 1
            sites = [(a, b) for a, b in zip(u1, u2) if fam(a) in ('P', 'K')]
            if not sites:
                continue
            cov['withsite'] += 1
            r = pages.setdefault(k[0], [0] * 8)
            for a, b in sites:
                fi = 0 if fam(a) == 'P' else 1
                r[fi] += 1
                if nocomma:
                    r[4 + fi] += 1
                if a != b:
                    r[2 + fi] += 1
                    if nocomma:
                        r[6 + fi] += 1
                    cases.append(('ZL3b-n.txt', zn, 'plume' if fi == 0 else 'loop', '%s %s/%s IT2a-n.txt:%d' % (w1, a, b, inn)))
    return cov, pages, cases, zlang


def convolve(rows):
    """rows: (a, b, d) per page. exact distribution of pooled plume mismatches as (dict x->int, denominator)"""
    dist, den = {0: 1}, 1
    for a, b, d in rows:
        if a + b == 0:
            continue
        w = {x: comb(a, x) * comb(b, d - x) for x in range(max(0, d - b), min(a, d) + 1)}
        nd = {}
        for x, c in dist.items():
            for y, v in w.items():
                nd[x + y] = nd.get(x + y, 0) + c * v
        dist, den = nd, den * comb(a + b, d)
    return dist, den


def summarize(pages, langs, sel):
    """sel: 'ALL','A','B','NC'; returns dict"""
    off = 4 if sel == 'NC' else 0
    rows, n = [], 0
    sa = sb = xp = xk = 0
    exp = Fraction(0)
    for p, r in sorted(pages.items()):
        if sel in ('A', 'B') and langs.get(p) != sel:
            continue
        a, b, dp, dk = r[off:off + 4]
        if a + b == 0:
            continue
        n += 1
        sa += a; sb += b; xp += dp; xk += dk
        rows.append((a, b, dp + dk))
        exp += Fraction((dp + dk) * a, a + b)
    dist, den = convolve(rows)
    tail = sum(v for x, v in dist.items() if x >= xp)
    return dict(pages=n, plume_sites=sa, plume_dis=xp, loop_sites=sb, loop_dis=xk,
                expected=float(exp), expected_exact=str(exp), p_upper=float(Fraction(tail, den)))


def run(zl_path, it_path, cv):
    zl, it = load(zl_path), load(it_path)
    cov, pages, cases, langs = analyze(zl, it, cv)
    return cov, pages, cases, langs, {s: summarize(pages, langs, s) for s in ('ALL', 'A', 'B', 'NC')}


def fmt(res):
    s = res
    return '%d pages; plume %d/%d; loop %d/%d; exp %.4f; p %.6f' % (
        s['pages'], s['plume_dis'], s['plume_sites'], s['loop_dis'], s['loop_sites'], s['expected'], s['p_upper'])


VARIANTS = [('page', 'f_digits'), ('comma', 'run'), ('order', 'alt_first'), ('gap', 'join'), ('apos', 'drop'),
            ('brace', 'keep'), ('alt', 'second_unreadable'), ('ptype', 'digit')]


def write(out, which, cv, cov, res, cases):
    with open(os.path.join(out, which + '_summary.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample', 'pages', 'plume_sites', 'plume_dis', 'loop_sites', 'loop_dis', 'expected', 'p_upper'])
        for s, r in res.items():
            w.writerow([s, r['pages'], r['plume_sites'], r['plume_dis'], r['loop_sites'], r['loop_dis'],
                        '%.4f' % r['expected'], '%.6f' % r['p_upper']])
    with open(os.path.join(out, which + '_coverage.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        for k, v in cov.items():
            w.writerow([k, v])
    with open(os.path.join(out, which + '_cases.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['file', 'line', 'kind', 'detail'])
        for c in cases:
            w.writerow(c)


if __name__ == '__main__':
    data, out = sys.argv[1], sys.argv[2]
    zlp, itp = os.path.join(data, 'ivtff/ZL3b-n.txt'), os.path.join(data, 'ivtff/IT2a-n.txt')
    os.makedirs(out, exist_ok=True)
    for which, cv in (('pass1', PASS1), ('pass2', PASS2)):
        cov, pages, cases, langs, res = run(zlp, itp, cv)
        write(out, which, cv, cov, res, cases)
        print(which, cv)
        print(cov)
        for s, r in res.items():
            print(s, fmt(r))
    runs = {w: run(zlp, itp, cv) for w, cv in (('pass1', PASS1), ('pass2', PASS2))}
    REP = [  # check, sample, reported value
        ('pages', 'ALL', 196), ('pages', 'A', 114), ('pages', 'B', 82), ('pages', 'NC', 195),
        ('plume_sites', 'ALL', 9393), ('plume_dis', 'ALL', 42), ('loop_sites', 'ALL', 9218), ('loop_dis', 'ALL', 58),
        ('plume_sites', 'A', 3460), ('plume_dis', 'A', 24), ('loop_sites', 'A', 2476), ('loop_dis', 'A', 14),
        ('plume_sites', 'B', 5933), ('plume_dis', 'B', 18), ('loop_sites', 'B', 6742), ('loop_dis', 'B', 44),
        ('plume_sites', 'NC', 6548), ('plume_dis', 'NC', 25), ('loop_sites', 'NC', 6343), ('loop_dis', 'NC', 41),
        ('expected', 'ALL', 49.77), ('expected', 'A', 21.24), ('expected', 'B', 28.53), ('expected', 'NC', 33.19),
        ('p_upper', 'ALL', 0.955445), ('p_upper', 'A', 0.223336), ('p_upper', 'B', 0.998145), ('p_upper', 'NC', 0.986956)]
    COV = [('keys', 4024), ('nopair', 1), ('unequal', 1145), ('equal', 2878), ('words', 23499), ('readable', 23284),
           ('matching', 21832), ('withsite', 15687)]
    def val(w, kind, sample, name):
        cov, pages, cases, langs, res = runs[w]
        v = cov[name] if kind == 'cov' else res[sample][name]
        return v
    def same(name, rep, v):
        if name == 'expected':
            return round(v, 1) == round(rep, 1) and abs(v - rep) < 0.005
        if name == 'p_upper':
            return abs(v - rep) < 5e-7
        return v == rep
    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['check', 'sample', 'reported', 'pass1', 'pass2', 'pass2_status', 'pass1_status', 'failing_cases'])
        for name, sample, rep in REP + [(n, 'pooled', r) for n, r in COV]:
            kind = 'cov' if sample == 'pooled' else 'res'
            v1, v2 = val('pass1', kind, sample, name), val('pass2', kind, sample, name)
            def show(v):
                return ('%.6f' if name == 'p_upper' else '%.4f') % v if isinstance(v, float) else str(v)
            fail1 = ''
            if not same(name, rep, v1) and name in ('keys', 'nopair'):
                p2 = {(c[0], c[1]) for c in runs['pass2'][2] if c[2] == 'nopair'}
                fail1 = ' '.join('%s:%d' % (c[0], c[1]) for c in runs['pass1'][2]
                                 if c[2] == 'nopair' and (c[0], c[1]) not in p2)
            w.writerow([name, sample, rep, show(v1), show(v2), 'ok' if same(name, rep, v2) else 'FAIL',
                        'ok' if same(name, rep, v1) else 'FAIL', fail1])
    with open(os.path.join(out, 'variants.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['base', 'step', 'value', 'keys', 'nopair', 'readable', 'withsite', 'pages', 'plume_sites', 'plume_dis',
                    'loop_sites', 'loop_dis', 'expected', 'p_upper'])
        for base, bcv in (('pass1', PASS1), ('pass2', PASS2)):
            for step, val in [(None, None)] + VARIANTS:
                cv = dict(bcv)
                if step:
                    cv[step] = val
                cov, pages, cases, langs, res = run(zlp, itp, cv)
                r = res['ALL']
                w.writerow([base, step or 'none', val or '', cov['keys'], cov['nopair'], cov['readable'], cov['withsite'],
                            r['pages'], r['plume_sites'], r['plume_dis'], r['loop_sites'], r['loop_dis'],
                            '%.4f' % r['expected'], '%.6f' % r['p_upper']])
    with open(os.path.join(out, 'pages.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['page', 'lang', 'plume_sites', 'loop_sites', 'plume_dis', 'loop_dis', 'plume_sites_nocomma',
                    'loop_sites_nocomma', 'plume_dis_nocomma', 'loop_dis_nocomma'])
        _, pg, _, lg, _ = runs['pass2']
        for p_, r in sorted(pg.items()):
            w.writerow([p_, lg.get(p_), r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]])
