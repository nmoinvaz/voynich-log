"""T1405: recount of T156 under the reviewed code's conventions, with single-step flips.
Standard library only. usage: python3 -I -B t1405_adopted.py ZL3b-n.txt T156_MD OUTDIR
"""
import re, sys, os, math, json, csv
from collections import Counter

TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
HDR = re.compile(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])')
LOC = re.compile(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)')

BASE = dict(mid_scope='all', drop_single='yes', start_at='yes', tilde='join', brace='keep',
            apos='dropword', alt='first', vocab='mid', ordinary='repeat', same_open='yes', gap='split')
FLIPS = dict(mid_scope='lines2', drop_single='no', start_at='no', tilde='gap', brace='delete',
             apos='remove', alt='second', vocab='lines2', ordinary='vocab', same_open='no', gap='join')


def load(path, o):
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = HDR.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOC.match(raw)
        if not m:
            continue
        t = m[4]
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', lambda x: x[1] if o['alt'] == 'first' else (x[2][1:] if x[2] else x[1]), t)
        t = t.replace('<->', '.' if o['gap'] == 'split' else '')
        if o['tilde'] == 'gap':
            t = t.replace('<~>', '.')
        start = '<%>' in t or (m[3] == '@' if o['start_at'] == 'yes' else m[3] == '*')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if o['brace'] == 'keep' else '', t)
        t = t.replace(',', '.')
        ws = []
        for x in t.split('.'):
            if o['apos'] == 'remove':
                x = x.replace("'", '')
            if re.fullmatch(r'[a-z]+', x):
                ws.append(tuple(TOK.findall(x)))
        if ws:
            out.append((lang.get(m[1]), m[1], ws, start))
    return out


def paras(L, Z):
    out, last = [], None
    for lg, pg, ws, st in Z:
        if lg != L:
            continue
        if st or not out or pg != last:
            out.append([])
        out[-1].append(ws)
        last = pg
    return out


def fisher_greater(a, b, c, d):
    n = a + b + c + d; r1 = a + b; c1 = a + c
    tot = math.comb(n, r1)
    return sum(math.comb(c1, k) * math.comb(n - c1, r1 - k) for k in range(a, min(r1, c1) + 1)) / tot


def run(Z, o):
    res = {}
    for L in 'AB':
        P = paras(L, Z)
        mid = [w for p in P for ln in p for w in ln[1:]]
        mid2 = [w for p in P for ln in p[1:] for w in ln[1:]]
        known = set(mid if o['vocab'] == 'mid' else mid2)
        scope = mid if o['mid_scope'] == 'all' else mid2
        cnt = Counter(mid)
        base = sum(cnt[w] > 1 for w in mid) / len(mid) if o['ordinary'] == 'repeat' else sum(w[1:] in known for w in mid) / len(mid)
        lf = [ln[0] for p in P for ln in p[1:] if (len(ln[0]) > 1 or o['drop_single'] == 'no')]
        firsts = Counter(w[0] for w in lf)
        mids = [w for w in scope if (len(w) > 1 or o['drop_single'] == 'no') and (w[0] in firsts or o['same_open'] == 'no')]
        rows = []
        def test(name, units, ms):
            a = sum(u[1:] in known for u in units); b = sum(u[1:] in known for u in ms)
            rows.append(dict(name=name, nf=len(units), sf=a / len(units), nm=len(ms), sm=b / len(ms), base=base,
                             p=fisher_greater(a, len(units) - a, b, len(ms) - b), a=a, b=b))
        test(f'Voynich {L}', lf, mids)
        for g, _ in firsts.most_common(4):
            test(f'Voynich {L}, opening {g}', [w for w in lf if w[0] == g], [w for w in mids if w[0] == g])
        res[L] = rows
        res[L + '_npara'] = len(P)
    return res


def target(md):
    T, lines = {}, open(md, encoding='utf-8').read().split('\n')
    for i, ln in enumerate(lines, 1):
        c = [x.strip() for x in ln.strip('|').split('|')]
        if ln.startswith('| Voynich') and i < 20 and len(c) == 7:
            T[c[0]] = dict(line=i, nf=int(c[1].replace(',', '')), sf=c[2], nm=int(c[3].replace(',', '')), sm=c[4], base=c[5], p=c[6])
        if ln.startswith("{'ctl'"):
            T['floats'] = (i, eval(ln))
    return T


def checks(res, T, md):
    out = []
    for L in 'AB':
        for r in res[L]:
            t = T[r['name']]
            ref = f'{md}:{t["line"]}'
            pr = f'{r["p"]:.2g}'
            vals = [('n_first', r['nf'], t['nf'], r['nf'] == t['nf']),
                    ('share_first', f'{r["sf"]:.1%}', t['sf'], f'{r["sf"]:.1%}' == t['sf']),
                    ('n_mid', r['nm'], t['nm'], r['nm'] == t['nm']),
                    ('share_mid', f'{r["sm"]:.1%}', t['sm'], f'{r["sm"]:.1%}' == t['sm']),
                    ('ordinary', f'{r["base"]:.1%}', t['base'], f'{r["base"]:.1%}' == t['base']),
                    ('p', pr, t['p'], pr == t['p'])]
            for k, a, b, ok in vals:
                out.append((r['name'], k, a, b, 'pass' if ok else 'FAIL', ref))
    i, fl = T['floats']
    for L in 'AB':
        r = res[L][0]
        a, b, p, base = fl[L]
        for k, own, tg, tol in [('float_share_first', r['sf'], a, 1e-12), ('float_share_mid', r['sm'], b, 1e-12),
                                ('float_p', r['p'], p, abs(p) * 1e-9), ('float_ordinary', r['base'], base, 1e-12)]:
            out.append((f'Voynich {L}', k, repr(own), repr(tg), 'pass' if abs(own - tg) <= tol else 'FAIL', f'{md}:{i}'))
    return out


def main():
    path, md, outd = sys.argv[1:4]
    os.makedirs(outd, exist_ok=True)
    T = target(md)
    results = {}
    runs = [('adopted', {})] + [(f'flip:{k}={v}', {k: v}) for k, v in FLIPS.items()]
    unst = []
    for name, ch in runs:
        o = dict(BASE); o.update(ch)
        Z = load(path, o)
        res = run(Z, o)
        ck = checks(res, T, 'results/t156_161.md')
        nfail = sum(c[4] == 'FAIL' for c in ck)
        results[name] = (res, ck)
        A, B = res['A'][0], res['B'][0]
        unst.append([name, len(ck), nfail, A['nf'], A['nm'], f'{A["sf"]:.4f}', f'{A["sm"]:.4f}', f'{A["p"]:.3g}', B['nf'], B['nm'], f'{B["sf"]:.4f}', f'{B["sm"]:.4f}', f'{B["p"]:.3g}', f'{A["base"]:.4f}', f'{B["base"]:.4f}'])
    res, ck = results['adopted']
    with open(os.path.join(outd, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['row', 'quantity', 'own', 'logged', 'result', 'logged_at'])
        w.writerows(ck)
    with open(os.path.join(outd, 'unstated.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['run', 'checks', 'fails', 'A_nf', 'A_nm', 'A_sf', 'A_sm', 'A_p', 'B_nf', 'B_nm', 'B_sf', 'B_sm', 'B_p', 'A_ord', 'B_ord'])
        w.writerows(unst)
    with open(os.path.join(outd, 'adopted_rows.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['row', 'n_first', 'k_first', 'share_first', 'n_mid', 'k_mid', 'share_mid', 'ordinary', 'p'])
        for L in 'AB':
            for r in res[L]:
                w.writerow([r['name'], r['nf'], r['a'], f'{r["sf"]:.6f}', r['nm'], r['b'], f'{r["sm"]:.6f}', f'{r["base"]:.6f}', f'{r["p"]:.6g}'])
    print('paragraphs A', res['A_npara'], 'B', res['B_npara'])
    for u in unst:
        print(u[0], 'checks', u[1], 'fails', u[2])
    for c in ck:
        if c[4] == 'FAIL':
            print('FAIL', c)

main()
