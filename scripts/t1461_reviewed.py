"""T413b under the reviewed code's conventions, written without importing it.
Usage: t1461_reviewed.py DL OUT.json seeds N | replay | counts"""
import collections, html, json, math, random, re, statistics, sys, unicodedata
from pathlib import Path
from t1461_recount import UNIT, band, junction

FOLD = {'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}


def load(path, braces='keep', tilde='join', odd='drop'):
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.GAP.')
        if tilde == 'split':
            t = t.replace('<~>', '.')
        end = '<$>' in t
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if braces == 'keep' else '', t).replace(',', '.')
        words, gaps, gap = [], [], False
        for x in t.split('.'):
            if x == 'GAP':
                gap = True
                continue
            if odd == 'strip':
                x = re.sub(r'[^a-z]', '', x)
            if re.fullmatch(r'[a-z]+', x):
                gaps.append(gap and bool(words))
                words.append(UNIT.findall(x))
                gap = False
        if words and lang.get(m[1]):
            out.append((lang[m[1]], m[1], words, gaps, end))
    return out


def latin(dl, lines):
    raw = Path(f'{dl}/bible/Latin.xml').read_text(encoding='utf-8')
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for w in re.findall(r'[^\W\d_]+', html.unescape(seg).lower()):
            w = ''.join(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c) != 'Mn')
            w = ''.join(FOLD.get(c, c) for c in w.lower())
            w = ''.join(c for c in w if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
            if w:
                words.append(w)
    it = iter(words)
    return [(lg, pg, [list(next(it)) for _ in ws], gaps, end) for lg, pg, ws, gaps, end in lines]


def swap(lines, rng):
    pool = collections.defaultdict(list)
    for _, pg, ws, _, _ in lines:
        for w in ws:
            pool[pg, len(w)].append(w)
    out = []
    for lg, pg, ws, gaps, end in lines:
        ws = list(ws)
        if len(ws) >= 3 and not end and rng.random() < .5:
            ws[-1] = rng.choice(pool[pg, len(ws[-1])])
        out.append((lg, pg, ws, gaps, end))
    return out


def pairs(lines):
    last, mid, para = [], [], []
    for _, pg, ws, gaps, end in lines:
        n = len(ws)
        if n < 3:
            continue
        for k in range(2, n):
            if not gaps[k]:
                p = (pg, ws[k - 1][-1], ws[k][0], band(len(ws[k])))
                (mid if k < n - 1 else para if end else last).append(p)
    return last, mid, para


def shuffled_junction(ps, rng):
    """Same statistic, consuming the random stream as one shuffle per page and permutation."""
    a, b = [p[1] for p in ps], [p[2] for p in ps]
    pages = collections.defaultdict(list)
    for i, p in enumerate(ps):
        pages[p[0]].append(i)

    def mi(x, y):
        n = len(x)
        cx, cy, cxy = collections.Counter(x), collections.Counter(y), collections.Counter(zip(x, y))
        return sum(c / n * math.log(c * n / (cx[i] * cy[j])) for (i, j), c in cxy.items())

    obs, null = mi(a, b), []
    for _ in range(100):
        nb = b[:]
        for idx in pages.values():
            v = [b[i] for i in idx]
            rng.shuffle(v)
            for i, x in zip(idx, v):
                nb[i] = x
        null.append(mi(a, nb))
    m = statistics.mean(null)
    return (obs - m) / statistics.pstdev(null), obs - m


def cell(lines, rng, junc):
    last, mid, para = pairs(lines)
    z, excess = junc(last, rng)
    para_z = junc(para, rng)[0]
    pool = collections.defaultdict(list)
    for p in mid:
        pool[p[0], p[3]].append(p)
    want = collections.Counter((p[0], p[3]) for p in last)
    zs, es = [], []
    for _ in range(100):
        s = []
        for key, k in sorted(want.items()):
            c = pool.get(key) or [p for b in range(4) for p in pool.get((key[0], b), [])]
            if c:
                s += rng.sample(c, min(k, len(c))) + [rng.choice(c) for _ in range(k - min(k, len(c)))]
        a, b = junc(s, rng)
        zs.append(a)
        es.append(b)
    zs.sort()
    p5, ratio = zs[5], excess / statistics.median(es)
    call = 'as mid-line' if z >= p5 else 'weaker' if ratio < .5 else 'between'
    same = lambda ps: sum(p[1] == p[2] for p in ps) / len(ps)
    return dict(n=len(last), z=z, p5=p5, median=statistics.median(zs), p95=zs[95], ratio=ratio, call=call,
                same_last=same(last), same_mid=same(mid), para_n=len(para), para_z=para_z)


def texts(dl, braces, swap_rng):
    zl = load(f'{dl}/ivtff/ZL3b-n.txt', braces)
    return [('latin', latin(dl, zl)), ('swap', swap(zl, swap_rng)), ('ZL', zl),
            ('IT2a', load(f'{dl}/ivtff/IT2a-n.txt', braces))]


if __name__ == '__main__':
    dl, dest, mode = sys.argv[1:4]
    res = {}
    if mode == 'seeds':
        for s in range(1, int(sys.argv[4]) + 1):
            res[s] = {f'{br} {name} {lg}': cell([l for l in L if l[0] == lg], random.Random(f'{s} {name} {lg}'), junction)
                      for br in ('keep', 'delete')
                      for name, L in texts(dl, br, random.Random(f'{s} swap')) for lg in 'AB'}
            print('seed', s, 'done', flush=True)
    elif mode == 'replay':  # exploratory: one stream seeded 413, swap stream 4131
        rng = random.Random(413)
        res = {f'keep {name} {lg}': cell([l for l in L if l[0] == lg], rng, shuffled_junction)
               for name, L in texts(dl, 'keep', random.Random(4131)) for lg in 'AB'}
    else:  # pair counts under each parse choice
        for label, kw in [('reviewed', {}), ('braces deleted', {'braces': 'delete'}), ('<~> splits words', {'tilde': 'split'}),
                          ('odd characters stripped, word kept', {'odd': 'strip'})]:
            for ed, f in [('ZL', 'ZL3b-n'), ('IT2a', 'IT2a-n')]:
                L = load(f'{dl}/ivtff/{f}.txt', **kw)
                for lg in 'AB':
                    last, mid, para = pairs([l for l in L if l[0] == lg])
                    res[f'{label} | {ed} {lg}'] = dict(last=len(last), mid=len(mid), para=len(para))
    json.dump(res, open(dest, 'w'), indent=1, sort_keys=True)
