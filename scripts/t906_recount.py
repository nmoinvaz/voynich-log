"""T906: independent recount of T890's first-line adjacent pair statistic.

Usage: t906_recount.py IVTFF_DIR OUTDIR [alt=a|b] [fros=0|1] [mode=...]
Own code only. Does not import or read T890's scripts.
"""
import sys, re, os, csv, hashlib, itertools, random, math

IV = sys.argv[1]
OUT = sys.argv[2]
OPT = dict(a.split('=') for a in sys.argv[3:])
ALT = OPT.get('alt', 'a')          # which side of [a:b] to keep
FROS = OPT.get('fros', '0') == '1' # admit non-folio pages
STRICT = OPT.get('strict', '0') == '1'  # '<%>' must be the first text on the line, comments included
SUB0 = OPT.get('sub0', '0') == '1'      # only locus subtype 0 (P0)
os.makedirs(OUT, exist_ok=True)

FILES = {'ZL': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
LOC = re.compile(r'^<(f[^>.,]*)\.([^,>]*),([^>\s]*)>\s*(.*)$')
PAGE = re.compile(r'^f\d+[rv]\d*$')


def clean(txt):
    txt = re.sub(r'<![^>]*>', '', txt)
    txt = txt.replace('<$>', '')
    # [a:b] with possible nested {}
    pat = re.compile(r'\[([^\[\]]*?):([^\[\]]*?)\]')
    while True:
        new = pat.sub(lambda m: m.group(1 if ALT == 'a' else 2), txt)
        if new == txt:
            break
        txt = new
    txt = txt.replace('{', '').replace('}', '')
    return txt


def read_first_lines(path):
    lines = []
    for ln in open(path, encoding='latin-1'):
        ln = ln.rstrip('\n')
        m = LOC.match(ln)
        if not m:
            continue
        page, num, tag, txt = m.groups()
        # tag like '@P0', '+P0'; type letter is the first letter
        mt = re.match(r'^[@*+=&~/!-]?([A-Z])', tag)
        if not mt or mt.group(1) != 'P':
            continue
        if SUB0 and not re.match(r'^[@*+=&~/!-]?P0', tag):
            continue
        if not PAGE.match(page) and not FROS:
            continue
        pre = txt if STRICT else re.sub(r'<![^>]*>', '', txt).lstrip()
        if not pre.startswith('<%>'):
            continue
        lines.append((page, num, pre[3:]))
    return lines


def split_words(txt, join_commas=False):
    """returns (words, seps) where seps[i] is the separator between words[i] and words[i+1]"""
    txt = clean(txt)
    txt = txt.replace('<->', '\x01').replace('<~>', '\x01')
    if join_commas:
        txt = txt.replace(',', '')
    toks = re.split(r'([.,\x01])', txt)
    words, seps = [], []
    pend = None
    for t in toks:
        if t in ('.', ',', '\x01'):
            pend = t
        elif t != '':
            if words:
                seps.append({'.': 'space', ',': 'comma', '\x01': 'gap'}.get(pend, 'space'))
            words.append(t)
            pend = None
    return words, seps


def marker(kind):
    if kind == 'pf':
        return lambda w: ('p' in w or 'f' in w)
    if kind == 't':
        return lambda w: ('t' in w and 'p' not in w and 'f' not in w)
    if kind == 'k':
        return lambda w: ('k' in w and 'p' not in w and 'f' not in w)
    raise ValueError


def prep(lines, kind, join_commas=False):
    mk = marker(kind)
    out = []
    for page, num, txt in lines:
        words, seps = split_words(txt, join_commas)
        slots = words[1:]
        sseps = seps[1:]
        if len(slots) < 3:
            continue
        marks = [mk(w) for w in slots]
        if not any(marks):
            continue
        out.append(dict(page=page, num=num, n=len(slots), marks=marks, seps=sseps))
    return out


def binof(i, n):
    return int((i + .5) * 5 / n)


# ---- exact m-subset model with place weights x[i] (pure python) -----------
def _pre_suf(x, m):
    n = len(x)
    pre = [[0.0] * (m + 1) for _ in range(n + 1)]
    pre[0][0] = 1.0
    for i in range(n):
        a, b = pre[i], pre[i + 1]
        b[0] = a[0]
        for k in range(1, m + 1):
            b[k] = a[k] + x[i] * a[k - 1]
    suf = [[0.0] * (m + 1) for _ in range(n + 2)]
    suf[n][0] = 1.0
    for i in range(n - 1, -1, -1):
        a, b = suf[i + 1], suf[i]
        b[0] = a[0]
        for k in range(1, m + 1):
            b[k] = a[k] + x[i] * a[k - 1]
    return pre, suf


def incl_probs(x, m):
    n = len(x)
    pre, suf = _pre_suf(x, m)
    Z = pre[n][m]
    pi = []
    for i in range(n):
        e = sum(pre[i][k] * suf[i + 1][m - 1 - k] for k in range(m))
        pi.append(x[i] * e / Z)
    return pi


def pair_incl(x, m):
    n = len(x)
    pre, suf = _pre_suf(x, m)
    Z = pre[n][m]
    res = []
    for i in range(n - 1):
        if m < 2:
            res.append(0.0)
            continue
        e = sum(pre[i][k] * suf[i + 2][m - 2 - k] for k in range(m - 1))
        res.append(x[i] * x[i + 1] * e / Z)
    return res


def fit_weights(recs, iters=20000, tol=1e-13):
    obs = [0.0] * 5
    for r in recs:
        n = r['n']
        for i, mk in enumerate(r['marks']):
            if mk:
                obs[binof(i, n)] += 1
    w = [1.0] * 5
    for it in range(iters):
        exp = [0.0] * 5
        for r in recs:
            n = r['n']
            m = sum(r['marks'])
            x = [w[binof(i, n)] for i in range(n)]
            pi = incl_probs(x, m)
            for i in range(n):
                exp[binof(i, n)] += pi[i]
        rel = max(abs(e - o) / o for e, o in zip(exp, obs))
        if rel < tol:
            break
        w = [a * o / e for a, o, e in zip(w, obs, exp)]
        mean = sum(w) / 5
        w = [a / mean for a in w]
    return w, obs, exp, rel


def pair_dist(x, m):
    """distribution of the adjacent-pair count over all m-subsets, weight prod x"""
    n = len(x)
    maxp = max(m - 1, 0)
    dp = {(0, 0): [1.0] + [0.0] * maxp}
    for i in range(n):
        nd = {}
        for (k, l), arr in dp.items():
            key = (k, 0)
            if key in nd:
                nd[key] = [u + v for u, v in zip(nd[key], arr)]
            else:
                nd[key] = list(arr)
            if k < m:
                add = [a * x[i] for a in arr]
                if l:
                    add = [0.0] + add[:-1]
                key = (k + 1, 1)
                if key in nd:
                    nd[key] = [u + v for u, v in zip(nd[key], add)]
                else:
                    nd[key] = add
        dp = nd
    a = dp.get((m, 0), [0.0] * (maxp + 1))
    b = dp.get((m, 1), [0.0] * (maxp + 1))
    tot = [u + v for u, v in zip(a, b)]
    s = sum(tot)
    return [t / s for t in tot]


def convolve(a, b):
    out = [0.0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        if u == 0.0:
            continue
        for j, v in enumerate(b):
            out[i + j] += u * v
    return out


def run(recs):
    w, obs, exp, rel = fit_weights(recs)
    A = 0
    E = 0.0
    V = 0.0
    dists = []
    sep_obs = {'space': 0, 'comma': 0, 'gap': 0}
    sep_exp = {'space': 0.0, 'comma': 0.0, 'gap': 0.0}
    for r in recs:
        n = r['n']
        m = sum(r['marks'])
        x = [w[binof(i, n)] for i in range(n)]
        d = pair_dist(x, m)
        mu = sum(k * v for k, v in enumerate(d))
        var = sum(k * k * v for k, v in enumerate(d)) - mu * mu
        E += mu
        V += var
        dists.append(d)
        pi = pair_incl(x, m)
        for i in range(n - 1):
            s = r['seps'][i]
            if r['marks'][i] and r['marks'][i + 1]:
                A += 1
                sep_obs[s] += 1
            sep_exp[s] += pi[i]
    tot = [1.0]
    for d in dists:
        tot = convolve(tot, d)
    p = sum(tot[A:])
    sd = math.sqrt(V)
    return dict(lines=len(recs), pairs=A, expected=E, sd=sd, oe=A / E, p=p,
                upper=(A + 1.645 * sd) / E, w=w, fitrel=rel, sep_obs=sep_obs,
                sep_exp=sep_exp, tot=tot, obs_bins=obs, mu_sum=E, var_sum=V)


if __name__ == '__main__':
    rows = []
    prof = []
    sha = {}
    for rd, fn in FILES.items():
        path = os.path.join(IV, fn)
        sha[rd] = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        fl = read_first_lines(path)
        print(rd, 'first lines', len(fl), flush=True)
        rows.append((rd, 'first_lines', len(fl)))
        for kind in ('pf', 't', 'k'):
            for jc in (False, True):
                recs = prep(fl, kind, jc)
                r = run(recs)
                print(rd, kind, 'joined' if jc else 'split', r['lines'], r['pairs'],
                      round(r['expected'], 3), round(r['sd'], 3), round(r['oe'], 4),
                      '%.6f' % r['p'], round(r['upper'], 4), 'fit', r['fitrel'], flush=True)
                rows.append((rd, kind + ('_joined' if jc else ''), r))
                if kind == 'pf' and not jc:
                    prof.append((rd, r['w'], r['sep_obs'], r['sep_exp']))
        # fifth shares
        for kind in ('pf',):
            mk = marker(kind)
            allsl = [(split_words(t)[0][1:]) for _, _, t in fl]
            allsl = [s for s in allsl if len(s) >= 3]
            tot = [0.0] * 5
            hit = [0.0] * 5
            for s in allsl:
                n = len(s)
                for i, w_ in enumerate(s):
                    tot[binof(i, n)] += 1
                    hit[binof(i, n)] += mk(w_)
            rows.append((rd, 'share_allslots3', [round(h / t, 3) for h, t in zip(hit, tot)]))
            recs = prep(fl, 'pf')
            tot = [0.0] * 5
            hit = [0.0] * 5
            for r in recs:
                n = r['n']
                for i, v in enumerate(r['marks']):
                    tot[binof(i, n)] += 1
                    hit[binof(i, n)] += v
            rows.append((rd, 'share_fitlines', [round(h / t, 3) for h, t in zip(hit, tot)]))
    tag = 'alt%s_fros%d_strict%d_sub0%d' % (ALT, int(FROS), int(STRICT), int(SUB0))
    with open(os.path.join(OUT, 'recount_%s.csv' % tag), 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['reading', 'mark', 'lines', 'pairs', 'expected', 'sd', 'oe', 'p', 'upper', 'weights'])
        for rd, kind, r in rows:
            if isinstance(r, dict):
                wr.writerow([rd, kind, r['lines'], r['pairs'], '%.6f' % r['expected'], '%.5f' % r['sd'],
                             '%.5f' % r['oe'], '%.6g' % r['p'], '%.5f' % r['upper'],
                             ' '.join('%.5f' % v for v in r['w'])])
            else:
                wr.writerow([rd, kind, r])
        for rd, w, so, se in prof:
            wr.writerow([rd, 'sep_obs', so])
            wr.writerow([rd, 'sep_exp', {k: round(v, 2) for k, v in se.items()}])
        for rd, v in sha.items():
            wr.writerow([rd, 'sha256', v])
