"""T1019 independent recount of T918's page-half clumping. Standard library only.
usage: python3 -I -B t1019_recount.py IVTFF_DIR OUT_DIR PASSNAME [key=value ...]
"""
import sys, re, csv, math, os, json
from collections import Counter, defaultdict

CONV = dict(
    glyph_digraphs="ch,sh",
    response="D",            # D | logD | D-1
    scale="none",            # none | std
    tie="alpha",
    half_start=0,            # page index in group that goes to half 1 (0 = first page)
    n_for_cols="half",       # half | total
    wcol="w",                # w in loss
    pair_count="types",      # types | tokens
    glyph_count="types",
    ridge=1.0,
    conv="plan",             # plan | code (pass 2: reviewed code's parse order and tallies)
)

def parse_args():
    dl, out, name = sys.argv[1:4]
    conv = dict(CONV)
    for kv in sys.argv[4:]:
        k, v = kv.split("=", 1)
        conv[k] = float(v) if k == "ridge" else (int(v) if k == "half_start" else v)
    return dl, out, name, conv

HDR = re.compile(r'^<(f[0-9A-Za-z]+)>\s*<!(.*)>')
LOC = re.compile(r'^<(f[0-9A-Za-z]+)\.(\d+),(.)(\w+)>\s*(.*)$')

def clean(text, stats):
    stats['gap'] += text.count('<->') + text.count('<~>')
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    stats['comma'] += text.count(',')
    text = text.replace(',', '.')
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r'\[([^:\[\]]*):[^\[\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    return text

def read(path, conv=None):
    code = conv is not None and conv.get('conv') == 'code'
    pages = {}
    order = []
    stats = Counter()
    for ln, line in enumerate(open(path, encoding='latin-1'), 1):
        line = line.rstrip('\n')
        m = HDR.match(line)
        if m:
            attrs = dict(re.findall(r'\$(\w)=(\w+)' if code else r'\$(\w)=(\S+)', m.group(2)))
            pages[m.group(1)] = dict(attrs=attrs, words=[], lines=[])
            order.append(m.group(1))
            continue
        if code:
            m = re.match(r'<(f\w+)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)$', line)
            if (m and m.group(4).startswith('P') and m.group(1) in pages
                    and pages[m.group(1)]['attrs'].get('L') in ('A', 'B')):
                t = m.group(5)
                stats['gap'] += len(re.findall(r'<[-~]>', t))
                t = re.sub(r'<[-~]>', '.', t)
                t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t)
                t = re.sub(r'<[^>]*>', '', t)
                t = re.sub(r'\{([^}]*)\}', r'\1', t)
                stats['comma'] += t.count(',')
                raw = [x for x in t.replace(',', '.').split('.') if x]
                ws = [x for x in raw if re.fullmatch(r'[a-z]+', x)]
                stats['dropped'] += len(raw) - len(ws)
                pages[m.group(1)]['words'].extend(ws)
                pages[m.group(1)]['lines'].extend([ln] * len(ws))
            continue
        m = LOC.match(line)
        if m and m.group(4).startswith('P') and m.group(1) in pages:
            for w in clean(m.group(5), stats).split('.'):
                if not w:
                    continue
                if re.fullmatch(r'[a-z]+', w):
                    pages[m.group(1)]['words'].append(w)
                    pages[m.group(1)]['lines'].append(ln)
                else:
                    stats['dropped'] += 1
    return pages, order, stats

def glyphs(w, di):
    out = []; i = 0
    while i < len(w):
        for k in (3, 2):
            if w[i:i+k] in di:
                out.append(w[i:i+k]); i += k
                break
        else:
            out.append(w[i]); i += 1
    return out

def expected_pages(N, Ls, n):
    tot = math.comb(N, n)
    return sum(1 - math.comb(N - L, n) / tot if N - L >= n else 1.0 for L in Ls)

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / pv
            if f:
                Mr, Mc = M[r], M[c]
                for k in range(c, n + 1):
                    Mr[k] -= f * Mc[k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x

def ridge_resid(X, y, w, npen_from, lam, wsq=False):
    p = len(X[0])
    ww = [wi for wi in w]
    A = [[0.0] * p for _ in range(p)]
    b = [0.0] * p
    for xi, yi, wi in zip(X, y, ww):
        for j in range(p):
            wx = wi * xi[j]
            b[j] += wx * yi
            Aj = A[j]
            for k in range(j, p):
                Aj[k] += wx * xi[k]
    for j in range(p):
        for k in range(j):
            A[j][k] = A[k][j]
    for j in range(npen_from, p):
        A[j][j] += lam
    beta = solve(A, b)
    return [yi - sum(bj * xj for bj, xj in zip(beta, xi)) for xi, yi in zip(X, y)]

def wcorr(a, b, w):
    sw = sum(w)
    ma = sum(wi * x for wi, x in zip(w, a)) / sw
    mb = sum(wi * x for wi, x in zip(w, b)) / sw
    sab = sum(wi * (x - ma) * (y - mb) for wi, x, y in zip(w, a, b))
    saa = sum(wi * (x - ma) ** 2 for wi, x in zip(w, a))
    sbb = sum(wi * (y - mb) ** 2 for wi, y in zip(w, b))
    return sab / math.sqrt(saa * sbb)

def run(path, conv, outdir, tag):
    di = set(conv['glyph_digraphs'].split(',')) - {''}
    pages, order, stats = read(path, conv)
    bpages = [p for p in order if pages[p]['attrs'].get('L') == 'B' and pages[p]['words']]
    groups = defaultdict(list)
    for p in bpages:
        a = pages[p]['attrs']
        groups[(a.get('I', 'None'), a.get('H', 'None'))].append(p)
    half = {}
    for g, ps in groups.items():
        for i, p in enumerate(ps):
            half[p] = 0 if (i + conv['half_start']) % 2 == 0 else 1
    tok = sum(len(pages[p]['words']) for p in bpages)
    types_all = set(w for p in bpages for w in pages[p]['words'])
    cnt = [Counter(), Counter()]
    cell = [defaultdict(Counter), defaultdict(Counter)]   # half -> group -> type -> {page: n}
    percount = {}
    for p in bpages:
        g = (pages[p]['attrs'].get('I', 'None'), pages[p]['attrs'].get('H', 'None'))
        h = half[p]
        c = Counter(pages[p]['words'])
        percount[p] = c
        for t, n in c.items():
            cnt[h][t] += n
    keep = sorted(t for t in types_all if cnt[0][t] >= 3 and cnt[1][t] >= 3)
    # expected / observed
    D = [{}, {}]
    for h in (0, 1):
        gp = {}
        for g, ps in groups.items():
            hp = [p for p in ps if half[p] == h]
            gp[g] = (hp, sum(len(pages[p]['words']) for p in hp))
        for t in keep:
            ob = ex = 0.0
            for g, (hp, N) in gp.items():
                if not hp:
                    continue
                n = sum(percount[p][t] for p in hp)
                if n == 0:
                    continue
                ob += sum(1 for p in hp if percount[p][t] > 0)
                ex += expected_pages(N, [len(pages[p]['words']) for p in hp], n)
            D[h][t] = ob / ex
    # design
    gl = {t: ['^'] + glyphs(t, di) + ['$'] for t in keep}
    gcount = Counter(); pcount = Counter()
    for t in keep:
        inner = gl[t][1:-1]
        wt = 1 if conv['glyph_count'] == 'types' else cnt[0][t] + cnt[1][t]
        for x in inner: gcount[x] += wt
        wp = 1 if conv['pair_count'] == 'types' else cnt[0][t] + cnt[1][t]
        for a, b in zip(gl[t], gl[t][1:]): pcount[a + ' ' + b] += wp
    gsel = sorted(g for g, c in gcount.items() if c >= 10)
    if conv['tie'] == 'rev':
        byname = sorted(pcount.items(), key=lambda kv: tuple(kv[0].split(' ')), reverse=True)
        psel = [k for k, _ in sorted(byname, key=lambda kv: -kv[1])[:40]]
    else:
        psel = [k for k, _ in sorted(pcount.items(), key=lambda kv: (-kv[1], tuple(kv[0].split(' '))))[:40]]
    w = [math.sqrt(min(cnt[0][t], cnt[1][t])) for t in keep]
    res = []
    for h in (0, 1):
        X = []
        for t in keep:
            n = cnt[h][t] if conv['n_for_cols'] == 'half' else cnt[0][t] + cnt[1][t]
            row = [1.0, math.log(n), math.log(n) ** 2, 1.0 / n, float(len(gl[t]) - 2)]
            gc = Counter(gl[t][1:-1])
            row += [float(gc[g]) for g in gsel]
            pc = Counter(a + ' ' + b for a, b in zip(gl[t], gl[t][1:]))
            row += [float(pc[k]) for k in psel]
            X.append(row)
        if conv['scale'] == 'std':
            for j in range(4, len(X[0])):
                col = [r[j] for r in X]
                m = sum(col) / len(col); s = math.sqrt(sum((c - m) ** 2 for c in col) / len(col)) or 1.0
                for r in X: r[j] = (r[j] - m) / s
        resp = conv['response']
        y = [D[h][t] if resp == 'D' else (math.log(D[h][t]) if resp == 'logD' else D[h][t] - 1) for t in keep]
        res.append(ridge_resid(X, y, w, 4, conv['ridge']))
    r = wcorr(res[0], res[1], w)
    gdesc = ' '.join('%s%s:%d' % (g[0], g[1], len(ps)) for g, ps in groups.items())
    summ = dict(cell=tag, pages=len(bpages), tokens=tok, fros=len(pages['fRos']['words']) if 'fRos' in pages else 0, types=len(types_all), analysis_types=len(keep),
                r=round(r, 6), dropped=stats['dropped'], gap=stats['gap'], comma=stats['comma'],
                glyph_cols=len(gsel), pair_cols=len(psel),
                pair40=sorted(pcount.values(), reverse=True)[39], pair41=sorted(pcount.values(), reverse=True)[40], groups=gdesc)
    with open(os.path.join(outdir, '%s_types.csv' % tag), 'w', newline='') as f:
        cw = csv.writer(f)
        cw.writerow(['type', 'n1', 'n2', 'D1', 'D2', 'resid1', 'resid2'])
        for i, t in enumerate(keep):
            cw.writerow([t, cnt[0][t], cnt[1][t], '%.6f' % D[0][t], '%.6f' % D[1][t], '%.6f' % res[0][i], '%.6f' % res[1][i]])
    return summ

def main():
    dl, out, name, conv = parse_args()
    os.makedirs(out, exist_ok=True)
    rows = []
    for tag, fn in (('ZL3b-B', 'ZL3b-n.txt'), ('IT2a-B', 'IT2a-n.txt')):
        rows.append(run(os.path.join(dl, fn), conv, out, '%s_%s' % (name, tag)))
        rows[-1]['cell'] = tag
    with open(os.path.join(out, '%s_summary.csv' % name), 'w', newline='') as f:
        cw = csv.DictWriter(f, fieldnames=list(rows[0]))
        cw.writeheader(); cw.writerows(rows)
    with open(os.path.join(out, '%s_conv.json' % name), 'w') as f:
        json.dump(conv, f, indent=1, sort_keys=True)
    for r in rows:
        print({k: v for k, v in r.items() if k != 'groups'}); print(' ', r['groups'])

main()
