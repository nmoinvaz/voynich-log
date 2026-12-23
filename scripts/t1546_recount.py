"""T1546: independent recount of T092 (line-final -m, paragraph-final vs other lines).
Standard library only. Usage: python3 -I -B t1546_recount.py DL OUT"""
import sys, re, os, csv
from math import comb

DL, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(DL, 'ivtff', 'ZL3b-n.txt')

HDR = re.compile(r'^<(f\d+[rv]\d*)>\s+<!(.*)>\s*$')
LOC = re.compile(r'^<(f\d+[rv]\d*)\.(\d+)[^,>]*,([@+*=&])([A-Za-z])(\w*)>\s+(.*)$')


def read():
    """yield (lineno, page, lang, locus_type, subtype, raw text)"""
    lang = {}
    out = []
    cur = None
    with open(SRC, encoding='utf-8') as f:
        for n, ln in enumerate(f, 1):
            ln = ln.rstrip('\n')
            m = HDR.match(ln)
            if m:
                cur = m.group(1)
                l = re.search(r'\$L=(\S)', m.group(2))
                lang[cur] = l.group(1) if l else None
                continue
            m = LOC.match(ln)
            if m:
                out.append((n, m.group(1), m.group(3), m.group(4), m.group(5), m.group(6)))
    return lang, out


def clean(txt, braces='keep', alt='first', dash='join', filt='none'):
    para_final = txt.rstrip().endswith('<$>')
    t = re.sub(r'<!.*?>', '', txt)
    t = t.replace('<%>', '').replace('<$>', '')
    if dash == 'join':
        t = t.replace('<->', '').replace('<~>', '')
    else:
        t = t.replace('<->', '.').replace('<~>', '.')
    t = re.sub(r'<[^>]*>', '', t)
    while True:
        t2 = re.sub(r'\[([^\[\]:]*):([^\[\]]*)\]',
                    lambda m: m.group(1) if alt == 'first' else m.group(2), t)
        if t2 == t:
            break
        t = t2
    if braces == 'keep':
        t = t.replace('{', '').replace('}', '')
    else:
        t = re.sub(r'\{[^}]*\}', '', t)
    words = [w for w in re.split(r'[.,]', t.strip()) if w]
    if filt == 'az':
        words = [w for w in words if re.fullmatch(r'[a-z]+', w)]
    return para_final, words


def fisher(a, n1, b, n2, side):
    """a hits of n1 (group 1), b hits of n2; P of >= a in group 1 (greater) or two-sided"""
    k = a + b
    N = n1 + n2
    den = comb(N, k)
    lo, hi = max(0, k - n2), min(k, n1)
    pm = {x: comb(n1, x) * comb(n2, k - x) for x in range(lo, hi + 1)}
    if side == 'greater':
        return sum(v for x, v in pm.items() if x >= a) / den
    if side == 'less':
        return sum(v for x, v in pm.items() if x <= a) / den
    p0 = pm[a]
    return sum(v for v in pm.values() if v <= p0) / den


def count(lang, loci, types='P', braces='keep', alt='first', dash='join', filt='none', langs='AB'):
    res = {}
    for L in langs:
        pf = [0, 0]  # lines, m
        ot = [0, 0]
        for n, page, mark, typ, sub, txt in loci:
            if lang.get(page) != L or typ not in types:
                continue
            fin, words = clean(txt, braces, alt, dash, filt)
            if not words:
                continue
            tgt = pf if fin else ot
            tgt[0] += 1
            tgt[1] += words[-1].endswith('m')
        res[L] = (pf, ot)
    return res


def row(L, pf, ot):
    s1, s2 = pf[1] / pf[0], ot[1] / ot[0]
    return dict(lang=L, pf_lines=pf[0], pf_m=pf[1], pf_share=f'{100*s1:.1f}%',
                ot_lines=ot[0], ot_m=ot[1], ot_share=f'{100*s2:.1f}%', ratio=f'{s1/s2:.2f}',
                p_greater=f'{fisher(pf[1], pf[0], ot[1], ot[0], "greater"):.4f}',
                p_two=f'{fisher(pf[1], pf[0], ot[1], ot[0], "two"):.4g}')


CODE = dict(braces='drop', alt='first', dash='break', filt='az')

if __name__ == '__main__':
    lang, loci = read()
    variants = [
        ('blind: letters in {} kept, <-> joins, all words kept', dict()),
        ('reviewed-code reading (all four steps)', CODE),
        ('code reading, but {} letters kept', dict(CODE, braces='keep')),
        ('code reading, but words with ? @ \' kept', dict(CODE, filt='none')),
        ('code reading, but <-> joins', dict(CODE, dash='join')),
        ('code reading, second alt of [a:b]', dict(CODE, alt='second')),
        ('code reading, all loci types (P L R C)', dict(CODE, types='PLRC')),
    ]
    rows = []
    for name, kw in variants:
        for L, (pf, ot) in count(lang, loci, **kw).items():
            r = row(L, pf, ot)
            r['variant'] = name
            rows.append(r)
    cols = ['variant', 'lang', 'pf_lines', 'pf_m', 'pf_share', 'ot_lines', 'ot_m', 'ot_share',
            'ratio', 'p_greater', 'p_two']
    with open(os.path.join(OUT, 'counts.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    # lines where the blind and the code reading give a different line-final word
    diff = []
    for n, page, mark, typ, sub, txt in loci:
        L = lang.get(page)
        if L is None or typ != 'P':
            continue
        fa, wa = clean(txt)
        fb, wb = clean(txt, **CODE)
        if wa and wb and wa[-1] != wb[-1]:
            diff.append((L, 'para-final' if fa else 'other', f'dl/ivtff/ZL3b-n.txt:{n}', page,
                         wa[-1], wb[-1], wa[-1].endswith('m'), wb[-1].endswith('m')))
    with open(os.path.join(OUT, 'final_word_diffs.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['lang', 'line_kind', 'where', 'page', 'blind_final', 'code_final', 'blind_m', 'code_m'])
        w.writerows(diff)

    # checks against the logged T092 table (results/t127_129_092.md:36-37)
    target = {'A': (234, '10.7%', 1323, '11.0%', '0.97', '0.6'),
              'B': (475, '8.2%', 1992, '20.2%', '0.41', '1')}
    checks = []
    for tag, kw in (('blind', {}), ('code', CODE)):
        res = count(lang, loci, **kw)
        for L, (pf, ot) in res.items():
            t = target[L]
            line = 'results/t127_129_092.md:' + {'A': '36', 'B': '37'}[L]
            p = fisher(pf[1], pf[0], ot[1], ot[0], 'greater')
            own = (pf[0], f'{100*pf[1]/pf[0]:.1f}%', ot[0], f'{100*ot[1]/ot[0]:.1f}%',
                   f'{(pf[1]/pf[0])/(ot[1]/ot[0]):.2f}', f'{p:.2g}')
            names = ['para_final_lines', 'para_final_m_share', 'other_lines', 'other_m_share',
                     'ratio', 'fisher_p_greater']
            for nm, a, b in zip(names, t, own):
                checks.append([tag, L, nm, a, b, 'exact at printed digit', 'pass' if str(a) == str(b) else 'FAIL',
                               '' if str(a) == str(b) else line])
            call_t = 'not end-marker-like'
            ok = (pf[1]/pf[0])/(ot[1]/ot[0]) < 1.5 or p >= 0.01
            checks.append([tag, L, 'call', call_t, call_t if ok else 'end-marker-like',
                           'ratio < 1.5 or p >= 0.01', 'pass' if ok else 'FAIL', '' if ok else line])
    with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 'lang', 'value', 'logged', 'own', 'tolerance', 'result', 'fail_case'])
        w.writerows(checks)
    for r in rows:
        print(*[r[c] for c in cols], sep=' | ')
    nf = [c for c in checks if c[6] == 'FAIL']
    print('checks', len(checks), 'fail', len(nf), 'code-reading fails', sum(1 for c in nf if c[0] == 'code'))
