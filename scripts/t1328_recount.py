"""Recount of T770. Usage: t1328_recount.py IVTFF_DIR OUT.json [--mode=blind|reviewed]"""
import bisect, json, os, random, re, sys

CONVENTIONS = ('pages', 'tags', 'gap', 'room')
PAIRS = {('y','o'),('y','d'),('o','q'),('d','q'),('s','q'),('q','ch'),('q','sh')}
NAMES = ['y>o','y>d','o>q','d>q','s>q','q>ch','q>sh']
SUCC = {}
for a, b in PAIRS:
    SUCC.setdefault(a, set()).add(b)
CATS = ['o','d','q','ch','sh','-']
READINGS = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
DRAWS, BOOT, COPIES, SEED = 10000, 2000, 200, 1328

def cls(w):
    for p, c in (('cth','t'),('ckh','k'),('cph','p'),('cfh','f'),('ch','ch'),('sh','sh')):
        if w.startswith(p):
            return c
    return w[0] if w[0] in 'qodystkpf' else 'other'

def words(text, opts):
    text = re.sub(r'<![^>]*>', '', text)
    text = re.sub(r'\[([^\]:]*)(:[^\]]*)?\]', r'\1', text)
    text = re.sub(r'\{([^}]*)\}', lambda m: '#' if '@' in m.group(1) else m.group(1), text)
    text = re.sub(r'@\d+;', '#', text)
    text = text.replace('<%>', '').replace('<$>', '')
    if 'tags' in opts:
        text = text.replace('<->', '|')
        text = re.sub(r'<[^>]*>', '', text).replace("'", '')
    else:
        text = re.sub(r'<[^>]*>', '|', text)
    out, stem = [], False
    for tok in re.split(r'([.,|\s])', text):
        if tok == '|':
            stem = True
        elif tok and tok not in ('.', ',') and not tok.isspace():
            out.append((tok, stem))
            stem = False
    return out

def paragraphs(path, opts=()):
    paras, cur, page, lang = [], [], None, {}
    def close():
        if cur:
            paras.append((cur[0][0], [c[1] for c in cur]))
            cur.clear()
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        m = re.match(r'<(f[^.>]+)>\s*(<!.*>)?\s*$', line)
        if m:
            close()
            v = re.search(r'\$L=(\w)', line)
            lang[m.group(1)] = v.group(1) if v else '?'
            continue
        m = re.match(r'<(f[^.>]+)\.[^,>]+,(.)(\w)[^>]*>\s*(.*)$', line)
        if not m or m.group(3) != 'P':
            continue
        if 'pages' in opts and not (re.fullmatch(r'f\d+[rv]\d?', m.group(1)) and lang.get(m.group(1)) in ('A', 'B')):
            continue
        page, text = m.group(1), m.group(4)
        if cur and cur[0][0] != page or '<%>' in text:
            close()
        w = words(text, opts)
        if w:
            cur.append((page, w))
        if '<$>' in text:
            close()
    close()
    return paras, lang

def units_of(paras, lang, opts=()):
    n = dict(pairs=0, no_pair=0, no_second=0, lower_q=0, stem=0)
    units = []
    for page, lines in paras:
        for i in range(1, len(lines) - 1):
            up, low = lines[i], lines[i + 1]
            n['pairs'] += 1
            u1 = cls(up[0][0])
            if u1 not in SUCC:
                n['no_pair'] += 1
                continue
            readable = [w for w in up if not w[0].startswith('?')]
            if len(readable) < 2:
                n['no_second'] += 1
                continue
            if low[0][0].startswith('?'):
                n['lower_q'] += 1
                continue
            second = readable[1]
            upto = up.index(second)
            n['stem'] += any(w[1] for w in up[1:upto + 1]) if 'gap' in opts else second[1]
            units.append(dict(page=page, lang=lang[page], u1=u1, u2=cls(second[0]),
                              u3=cls(readable[2][0]) if len(readable) > 2 else None,
                              low=cls(low[0][0])))
    n['units'] = len(units)
    n['pages'] = len({u['page'] for u in units})
    n['third'] = sum(u['u3'] is not None for u in units)
    return units, n

def strata(units, by_class):
    d = {}
    for i, u in enumerate(units):
        d.setdefault((u['page'], u['u1']) if by_class else u['page'], []).append(i)
    return list(d.values())

def hit(a, b):
    return (a, b) in PAIRS

def expect(units, word, st):
    """per-unit expected hit under exchange within strata"""
    e = [0.0] * len(units)
    for s in st:
        lows = {}
        for i in s:
            lows[units[i]['low']] = lows.get(units[i]['low'], 0) + 1
        for i in s:
            e[i] = sum(lows.get(b, 0) for b in SUCC.get(units[i][word], ())) / len(s)
    return e

CACHE = {}
def stratum_dist(uppers, lows):
    key = (uppers, lows)
    if key in CACHE:
        return CACHE[key]
    states = {(lows, 0): 1.0}
    total = sum(lows)
    for step, a in enumerate(uppers):
        left = total - step
        new = {}
        for (rem, k), p in states.items():
            for j, c in enumerate(rem):
                if c:
                    r = rem[:j] + (c - 1,) + rem[j + 1:]
                    key2 = (r, k + (CATS[j] in SUCC[a]))
                    new[key2] = new.get(key2, 0.0) + p * c / left
        states = new
    dist = [0.0] * (len(uppers) + 1)
    for (_, k), p in states.items():
        dist[k] += p
    CACHE[key] = dist
    return dist

def exact_dist(units, lows, word, st):
    out = [1.0]
    for s in st:
        uppers = tuple(sorted(units[i][word] for i in s if units[i][word] in SUCC))
        if not uppers:
            continue
        cnt = [0] * len(CATS)
        for i in s:
            cnt[CATS.index(lows[i]) if lows[i] in CATS else -1] += 1
        d = stratum_dist(uppers, tuple(cnt))
        while d and d[-1] == 0:
            d = d[:-1]
        first = next(i for i, x in enumerate(d) if x)
        new = [0.0] * (len(out) + len(d) - 1)
        for j in range(first, len(d)):
            q = d[j]
            for i, p in enumerate(out):
                new[i + j] += p * q
        out = new
    return out

def tail(dist, t):
    return min(1.0, sum(dist[t:]))

def quantile_se(xs, q):
    b = len(xs)
    d = max(1, round((b * q * (1 - q)) ** 0.5))
    k = int(q * b)
    return (xs[min(b - 1, k + d)] - xs[max(0, k - d)]) / 2

def analyse(units, word):
    units = [u for u in units if u[word] is not None]
    res = {}
    for ex, by_class in (('page', False), ('class', True)):
        st = strata(units, by_class)
        e = expect(units, word, st)
        lows = [u['low'] for u in units]
        ups = [u[word] for u in units]
        obs = [hit(a, b) for a, b in zip(ups, lows)]
        langs = [u['lang'] for u in units]
        groups = {'AB': None, 'A': 'A', 'B': 'B'}
        O = {g: sum(o for o, l in zip(obs, langs) if v in (None, l)) for g, v in groups.items()}
        ge = dict.fromkeys(groups, 0)
        sa = [l == 'A' for l in langs]
        sb = [l == 'B' for l in langs]
        rng = random.Random(SEED)
        cur = lows[:]
        movable = [s for s in st if len(s) > 1]
        for _ in range(DRAWS):
            for s in movable:
                vals = [lows[i] for i in s]
                rng.shuffle(vals)
                for i, v in zip(s, vals):
                    cur[i] = v
            h = [(a, b) in PAIRS for a, b in zip(ups, cur)]
            ge['AB'] += sum(h) >= O['AB']
            ge['A'] += sum(map(bool.__and__, h, sa)) >= O['A']
            ge['B'] += sum(map(bool.__and__, h, sb)) >= O['B']
        for g, v in groups.items():
            pp = {}
            for i, u in enumerate(units):
                if v in (None, u['lang']):
                    x = pp.setdefault(u['page'], [0, 0.0])
                    x[0] += obs[i]
                    x[1] += e[i]
            vals = list(pp.values())
            E = sum(x[1] for x in vals)
            brng = random.Random(SEED)
            boot = []
            for _ in range(BOOT):
                s = brng.choices(vals, k=len(vals))
                boot.append(sum(x[0] for x in s) / sum(x[1] for x in s))
            boot.sort()
            sub = [s for s in st if v in (None, units[s[0]]['lang'])]
            exact = None
            if word != 'u1':
                exact = tail(exact_dist(units, lows, word, sub), O[g])
            elif ex == 'class':
                exact = 1.0
            res[f'{g}|{ex}'] = dict(
                units=sum(v in (None, l) for l in langs), O=O[g], E=E, OE=O[g] / E,
                lo=boot[int(.025 * BOOT)], hi=boot[int(.975 * BOOT) - 1],
                lo_se=quantile_se(boot, .025), hi_se=quantile_se(boot, .975),
                p=(1 + ge[g]) / (DRAWS + 1), p_exact=exact)
    return res

def per_pair(units, word):
    uu = [u for u in units if u[word] is not None]
    st = strata(uu, False)
    pages = {}
    out = {}
    for name in NAMES:
        a, b = name.split('>')
        O = sum(u[word] == a and u['low'] == b for u in uu)
        E = 0.0
        for s in st:
            E += sum(uu[i][word] == a for i in s) * sum(uu[i]['low'] == b for i in s) / len(s)
        out[name] = [O, E]
    return out

def gate(units, opts=()):
    n = len(units)
    st = strata(units, False)
    cst = strata(units, True)
    lows0 = [u['low'] for u in units]
    ups = [u['u2'] for u in units]
    E = sum(expect(units, 'u2', st))
    pdist = exact_dist(units, lows0, 'u2', st)
    mean = sum(i * p for i, p in enumerate(pdist))
    sd = sum((i - mean) ** 2 * p for i, p in enumerate(pdist)) ** .5
    cut = next(t for t in range(len(pdist)) if tail(pdist, t) < .05)
    rng = random.Random(SEED)
    movable = [s for s in st if len(s) > 1]
    weights = [len(s) * (len(s) - 1) for s in movable]
    goals, planted = [], []
    c = dict(completed=0, page=0, both=0, false=0)

    def detect(lows, total):
        ce = 0.0
        for s in cst:
            cnt = {}
            for i in s:
                cnt[lows[i]] = cnt.get(lows[i], 0) + 1
            for i in s:
                ce += sum(cnt.get(b, 0) for b in SUCC.get(ups[i], ())) / len(s)
        page = tail(pdist, total) < .05 and total / E > 1
        both = page and tail(exact_dist(units, lows, 'u2', cst), total) < .05 and total / ce > 1
        return page, both

    for _ in range(COPIES):
        lows = lows0[:]
        for s in movable:
            vals = [lows[i] for i in s]
            rng.shuffle(vals)
            for i, v in zip(s, vals):
                lows[i] = v
        total = sum(map(hit, ups, lows))
        c['false'] += detect(lows, total)[1]
        goal = sum(rng.random() < 1.31 * E / n for _ in range(n))
        fails = 0
        while total < goal and fails < 200000:
            s = rng.choices(movable, weights)[0]
            i, j = rng.sample(s, 2)
            gain = (hit(ups[i], lows[j]) + hit(ups[j], lows[i])
                    - hit(ups[i], lows[i]) - hit(ups[j], lows[j]))
            if 0 < gain <= (goal - total if 'room' in opts else 2):
                lows[i], lows[j] = lows[j], lows[i]
                total += gain
                fails = 0
            else:
                fails += 1
        goals.append(goal)
        planted.append(total)
        if total >= goal:
            c['completed'] += 1
            page, both = detect(lows, total)
            c['page'] += page
            c['both'] += both

    def ms(x):
        m = sum(x) / len(x)
        return m, (sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** .5
    return dict(units=n, E=E, sd=sd, cut=cut, cut_pmf=pdist[cut], copies=COPIES,
                goal=ms(goals), planted=ms(planted), **c)

def quick(src, fn, opts):
    paras, lang = paragraphs(os.path.join(src, fn), opts)
    units, n = units_of(paras, lang, opts)
    st = strata(units, False)
    n['O'] = sum(hit(u['u2'], u['low']) for u in units)
    n['E'] = round(sum(expect(units, 'u2', st)), 4)
    n['E_class'] = round(sum(expect(units, 'u2', strata(units, True))), 4)
    return n

def main():
    src, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3].split('=')[1] if len(sys.argv) > 3 else 'blind'
    opts = CONVENTIONS if mode == 'reviewed' else ()
    res = {}
    for name, fn in READINGS.items():
        paras, lang = paragraphs(os.path.join(src, fn), opts)
        units, counts = units_of(paras, lang, opts)
        r = dict(counts=counts)
        for w in ('u1', 'u2', 'u3'):
            r[w] = analyse(units, w)
            r[w + '_pairs'] = per_pair(units, w)
        r['gate'] = gate(units, opts)
        if mode == 'reviewed':
            r['single'] = {k: quick(src, fn, o) for k, o in [('blind', ())] + [(c, (c,)) for c in CONVENTIONS[:3]]}
            r['without'] = {c: quick(src, fn, tuple(x for x in CONVENTIONS if x != c)) for c in CONVENTIONS[:3]}
            g = gate(units, tuple(x for x in CONVENTIONS if x != 'room'))
            r['without_room_gate'] = g
        res[name] = r
        print(name, counts, flush=True)
    with open(out, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')

if __name__ == '__main__':
    main()
