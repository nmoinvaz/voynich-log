"""T1463, second pass: recount under the reviewed code's conventions (read after t1463_recount.py's counts
were saved to results/t1463/blind_counts). Own reimplementation, standard library only; nothing imported from the
reviewed task's scripts.

Usage: python3 -I -B t1463_code.py <ivtff dir> <bible dir> <out dir> [draws]
"""
import csv
import html
import os
import random
import re
import sys
import unicodedata
from multiprocessing import Pool

IVTFF, BIBLE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DRAWS = int(sys.argv[4]) if len(sys.argv) > 4 else 50000
TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
PF = {'p', 'f', 'cph', 'cfh'}


def parse(path, braces):
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.GAP.')
        start, end = '<%>' in t or m[3] == '@', '<$>' in t
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if braces == 'kept' else '', t).replace(',', '.')
        ws = [TOK.findall(x) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if ws and lang.get(m[1]):
            out.append((lang[m[1]], m[1], ws, start, end))
    return out


def heads(L):
    paras, cur = [], []
    for l in L:
        if (l[3] or (cur and cur[-1][1] != l[1])) and cur:
            paras.append(cur)
            cur = []
        cur.append(l)
        if l[4]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    out, first = {}, {}
    for p in paras:
        pg = p[0][1]
        first.setdefault(pg, p)
        if len(p) >= 2:
            out.setdefault(pg, []).append(p[0][2])
    return {pg: hs for pg, hs in out.items() if len(hs) >= 2 and len(first[pg]) >= 2}


def m1(ws, bare=False):
    n = sum(len(w) for w in ws)
    pf = {'p', 'f'} if bare else PF
    return sum(g in pf for w in ws for g in w) / n if n else 0.0


def kstat(v):
    s = 0
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            s += (v[j] > v[i]) - (v[j] < v[i])
    return s


def test(vals, seed):
    rng = random.Random(seed)
    obs = sum(kstat(v[1:]) for v in vals)
    work = [v[1:] for v in vals]
    hits = tot = tot2 = 0
    for _ in range(DRAWS):
        k = 0
        for w in work:
            rng.shuffle(w)
            k += kstat(w)
        tot += k
        tot2 += k * k
        hits += k <= obs
    mean = tot / DRAWS
    return obs, mean, max(tot2 / DRAWS - mean * mean, 0) ** .5, hits, (hits + 1) / (DRAWS + 1)


def profile(vals):
    cols = [[] for _ in range(5)]
    for v in vals:
        for i, x in enumerate(v):
            cols[min(i, 4)].append(x)
    return ' / '.join('%.3f (%d)' % (sum(c) / len(c), len(c)) if c else '-' for c in cols)


def clean(text):
    t = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    t = ''.join({'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}.get(c, c) for c in t.lower())
    return ''.join(c for c in t if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')


def latin_words():
    raw = open(os.path.join(BIBLE, 'Latin.xml'), encoding='utf-8').read()
    out = []
    for seg in re.findall(r'''<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>''', raw, flags=re.S):
        out += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    return [w for w in (clean(x) for x in out) if w]


def poured(L, lat):
    it = iter(lat)
    return [(lg, pg, [list(next(it)) for _ in ws], st, en) for lg, pg, ws, st, en in L]


def plant(L, latpf, rate, seed):
    r = random.Random(seed)
    paras, cur = [], []
    for i, l in enumerate(L):
        if (l[3] or (cur and L[cur[-1]][1] != l[1])) and cur:
            paras.append(cur)
            cur = []
        cur.append(i)
        if l[4]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    idx, cnt = {}, {}
    for p in paras:
        if len(p) >= 2:
            pg = L[p[0]][1]
            idx[p[0]] = cnt.get(pg, 0)
            cnt[pg] = cnt.get(pg, 0) + 1
    out = []
    for i, (lg, pg, ws, st, en) in enumerate(L):
        k = idx.get(i, 0)
        if k >= 1:
            ws = [list(r.choice(latpf)) if r.random() < rate / k else w for w in ws]
        out.append((lg, pg, ws, st, en))
    return out


def job(a):
    name, L, lg, bare = a
    H = heads([l for l in L if l[0] == lg])
    pages = sorted(p for p in H if len(H[p]) >= 3)
    vals = [[m1(h, bare) for h in H[p]] for p in pages]
    res = test(vals, 'T1463code|' + name + lg)
    sides = []
    for side in 'rv':
        hs = [H[p][0] for p in H if p.rstrip('0123456789')[-1] == side]
        sides.append((side, len(hs), sum(m1(h, bare) for h in hs) / len(hs)))
    return name, lg, len(pages), res, profile(vals), sides


def main():
    os.makedirs(OUT, exist_ok=True)
    lat = latin_words()
    latpf = sorted({tuple(w) for w in lat if 'p' in w or 'f' in w})
    jobs = []
    for braces in ('kept', 'deleted'):
        ZL = parse(os.path.join(IVTFF, 'ZL3b-n.txt'), braces)
        IT = parse(os.path.join(IVTFF, 'IT2a-n.txt'), braces)
        for lg in 'AB':
            jobs.append(('ZL|%s' % braces, ZL, lg, False))
            jobs.append(('IT2a|%s' % braces, IT, lg, False))
        if braces == 'kept':
            for lg in 'AB':
                jobs.append(('ZL|%s|bare_pf' % braces, ZL, lg, True))
                jobs.append(('IT2a|%s|bare_pf' % braces, IT, lg, True))
            LZ = poured(ZL, lat)
            for lg in 'AB':
                jobs.append(('latin', LZ, lg, False))
                jobs.append(('plant_.3/k', plant(LZ, latpf, .3, 4136), lg, False))
    with Pool(4) as pool:
        res = pool.map(job, jobs, chunksize=1)
    with open(os.path.join(OUT, 'code_counts.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['cell', 'layout', 'pages', 'K', 'null_mean', 'null_sd', 'hits_le_K', 'draws', 'p_fade',
                    'share_by_place_0_1_2_3_4plus(n)', 'recto(n,share)', 'verso(n,share)'])
        for name, lg, n, (obs, mean, sd, hits, p), prof, sides in res:
            w.writerow([name, lg, n, obs, '%.3f' % mean, '%.2f' % sd, hits, DRAWS, '%.5f' % p, prof] +
                       ['%d, %.3f' % (s[1], s[2]) for s in sides])


if __name__ == '__main__':
    main()
