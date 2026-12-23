"""Recount of T413b from its report. Usage: t1461_recount.py DL OUT.json SEED..."""
import json, math, random, re, sys
import xml.etree.ElementTree as ET
from collections import Counter

UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def load(path, loader):
    lang, lines = {}, []
    for raw in open(path, encoding='utf-8', errors='replace'):
        head = re.match(r'<(f\w+)>\s', raw)
        if head:
            m = re.search(r'\$L=(\w)', raw)
            lang[head[1]] = m[1] if m else None
            continue
        m = re.match(r'<(f\w+)\.\w+,.(\w)\w*>\s+(.*)', raw.rstrip('\n'))
        if not m or m[2] != 'P':
            continue
        page, t = m[1], m[3]
        last = '<$>' in t
        t = re.sub(r'<!.*?>', '', t).replace('<%>', '').replace('<$>', '')
        t = t.replace('<->', '.|.').replace('<~>', '.')
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if loader == 'logged' else t.replace('{', '').replace('}', '')
        t = re.sub(r'@\d+;', '', t)
        words, gaps, gap = [], [], False
        for tok in re.split(r'[.,]', t):
            if tok == '|':
                gap = True
                continue
            w = re.sub(r'[^a-z]', '', tok)
            if w:
                words.append(w)
                gaps.append(gap)  # gap before this word
                gap = False
        lines.append(dict(page=page, lang=lang.get(page), last=last, words=words, gaps=gaps))
    return lines


def units(lines):
    return [dict(l, words=[UNIT.findall(w) for w in l['words']]) for l in lines]


def latin(dl, lines):
    root = ET.parse(f'{dl}/bible/Latin.xml').getroot()
    words = []
    for seg in root.iter():
        if seg.tag.endswith('seg'):
            words += re.findall(r'[a-z]+', ''.join(seg.itertext()).lower())
    out, i = [], 0
    for l in lines:
        n = len(l['words'])
        out.append(dict(l, words=[list(w) for w in words[i:i + n]]))
        i += n
    assert i <= len(words)
    return out


def swap(lines, rng):
    pool = {}
    for li, l in enumerate(lines):
        for wi, w in enumerate(l['words']):
            pool.setdefault((l['page'], len(w)), []).append((li, wi, w))
    out = []
    for li, l in enumerate(lines):
        words = l['words']
        if len(words) >= 3 and not l['last'] and rng.random() < .5:
            donors = [d[2] for d in pool[l['page'], len(words[-1])] if (d[0], d[1]) != (li, len(words) - 1)]
            if donors:
                words = words[:-1] + [rng.choice(donors)]
        out.append(dict(l, words=words))
    return out


def band(n):
    return 0 if n <= 2 else 1 if n <= 4 else 2 if n <= 6 else 3


def pairs(lines, lang):
    last, mid, para = [], [], []
    for l in lines:
        w, n = l['words'], len(l['words'])
        if l['lang'] != lang or n < 3:
            continue
        pair = lambda k: (l['page'], w[k - 1][-1], w[k][0], band(len(w[k])))
        if not l['gaps'][n - 1]:
            (para if l['last'] else last).append(pair(n - 1))
        mid += [pair(k) for k in range(2, n - 1) if not l['gaps'][k]]
    return last, mid, para


def junction(ps, rng, perms=100):
    n = len(ps)
    ids = {}
    left = [ids.setdefault(p[1], len(ids)) * 1000 for p in ps]
    right = [ids.setdefault(p[2], len(ids)) for p in ps]
    pages = {}
    for i, p in enumerate(ps):
        pages.setdefault(p[0], []).append(i)
    groups = [g for g in pages.values() if len(g) > 1]
    clog = [0.] + [c * math.log(c) for c in range(1, n + 1)]
    base = math.log(n) - (sum(clog[c] for c in Counter(left).values()) +
                          sum(clog[c] for c in Counter(right).values())) / n

    def mi():
        return base + sum(map(clog.__getitem__, Counter(map(int.__add__, left, right)).values())) / n

    obs = mi()
    rand = rng.random
    null = []
    for _ in range(perms):
        for g in groups:  # Fisher-Yates within the page; shuffles carry over between permutations
            for i in range(len(g) - 1, 0, -1):
                a, b = g[i], g[int(rand() * (i + 1))]
                right[a], right[b] = right[b], right[a]
        null.append(mi())
    mean = sum(null) / perms
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / perms)
    return (obs - mean) / sd, obs - mean


def same(ps):
    return sum(p[1] == p[2] for p in ps) / len(ps)


def cell(lines, lang, rng):
    last, mid, para = pairs(lines, lang)
    z, excess = junction(last, rng)
    want = Counter((p[0], p[3]) for p in last)
    pool = {}
    for p in mid:
        pool.setdefault((p[0], p[3]), []).append(p)
    zs, ex = [], []
    for _ in range(100):
        s = []
        for key, k in want.items():
            c = pool.get(key)
            if c:
                s += rng.sample(c, k) if len(c) >= k else rng.choices(c, k=k)
        a, b = junction(s, rng)
        zs.append(a)
        ex.append(b)
    zs.sort()
    ex.sort()
    med = lambda v: (v[49] + v[50]) / 2
    p5, ratio = zs[5], excess / med(ex)
    call = 'as mid-line' if z >= p5 else 'weaker' if ratio < .5 else 'between'
    return dict(n=len(last), z=z, p5=p5, median=med(zs), p95=zs[94], ratio=ratio, call=call,
                same_last=same(last), same_mid=same(mid), para_n=len(para), para_z=junction(para, rng)[0],
                matched_n=len(s), mid_n=len(mid))


def run(dl, seed):
    out = {}
    for loader in ('logged', 'committed'):
        zl = units(load(f'{dl}/ivtff/ZL3b-n.txt', loader))
        texts = {'latin': latin(dl, zl),
                 'swap': swap(zl, random.Random(f'{seed} swap')),
                 'ZL': zl,
                 'IT2a': units(load(f'{dl}/ivtff/IT2a-n.txt', loader))}
        for name, lines in texts.items():
            for lang in 'AB':
                out[f'{loader} {name} {lang}'] = cell(lines, lang, random.Random(f'{seed} {name} {lang}'))
    return out


if __name__ == '__main__':
    dl, dest, seeds = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3:]]
    res = {}
    for s in seeds:
        res[s] = run(dl, s)
        print('seed', s, 'done', flush=True)
    json.dump(res, open(dest, 'w'), indent=1, sort_keys=True)
