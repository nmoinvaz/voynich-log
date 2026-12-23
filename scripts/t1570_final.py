"""Recount of T101 and T102 under the reviewed code's conventions. Writes values.csv and checks.csv."""
import collections, csv, html, json, math, os, random, re, statistics, sys, unicodedata

Counter = collections.Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.expanduser('~/Source/voynich-log/dl')
RESEARCH = os.path.expanduser('~/Source/voynich-research')
OUT = sys.argv[1] if len(sys.argv) > 1 else None
csv.field_size_limit(10**9)

PITCH = '9abcdefghjklmnopqrs'
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
KEYS = ['pair order', 'place info', 'two-way pairs', 'next-symbol bits', 'symbols per unit',
        'top-5 share', 'next word repeats', 'next word one-off']
PCT = {'pair order', 'place info', 'two-way pairs', 'top-5 share'}
CAP, PAGE, RESEEDS = 20000, 300, 20


# chant -----------------------------------------------------------------

def chant_rows():
    with open(DL + '/cantus/csv/chant.csv', encoding='utf-8') as f:
        rows = [(r['id'], r['source_id'], r['folio'], r['sequence'], r['volpiano'])
                for r in csv.DictReader(f) if r['volpiano']]
    return rows


def seq(s):
    try:
        return float(s)
    except ValueError:
        return 1e9


def sample(rows):
    def key(r):
        m = re.match(r'(\d+)([rv]?)', r[2] or '')
        return (r[1], (int(m[1]), m[2]) if m else (10**9, ''), seq(r[3]))
    pool = sorted(rows, key=key)
    random.Random(1).shuffle(pool)
    out, n = [], 0
    for r in pool:
        k = len(re.findall(r'-{3,}', r[4]))
        if k >= 8:
            out.append(r[4])
            n += k
            if n >= 30000:
                break
    return out


def words_of(v):
    """(gap before, word as list of neumes) for one melody."""
    v = re.sub(r'^1', '', v).replace('77', ' P ').replace('7', ' S ')
    v = re.sub(r'[345]', ' B ', v).replace('6', ' G ')
    v = re.sub(r'[iIwxyzWXYZ0128]', '', v)
    out, word, neume, gap = [], [], '', False
    for tok in re.findall(r' [PSBG] |[9a-sA-S]+|-+', v) + ['---']:
        if tok[0] not in ' -':
            neume += tok
            continue
        level = 3 if tok[0] == ' ' else min(len(tok), 3)
        if neume:
            word.append(neume.lower())
            neume = ''
        if level == 3 and word:
            out.append((gap, word))
            word, gap = [], False
        if tok == ' G ':
            gap = True
    return out


def chant(vols, level, coding):
    pages = []
    for v in vols:
        prev, page = None, []
        for gap, word in words_of(v):
            if gap:
                prev = None
            for u in (word if level == 'neume' else [''.join(word)]):
                if coding == 'interval':
                    iv = []
                    for n in u:
                        if prev is not None:
                            d = max(-4, min(4, PITCH.index(n) - PITCH.index(prev)))
                            iv.append('%+d' % d if d else '0')
                        prev = n
                    u = iv
                if u:
                    page.append(tuple(u))
        if page:
            pages.append(page)
    return pages


# Voynich ---------------------------------------------------------------

def voynich(braces):
    lang, pages = {}, collections.OrderedDict()
    for raw in open(DL + '/ivtff/ZL3b-n.txt', encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[2]).replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{[^}]*\}', '', t) if braces == 'delete' else re.sub(r'\{([^}]*)\}', r'\1', t)
        words = [tuple(GLYPH.findall(w)) for w in t.replace(',', '.').split('.')
                 if re.fullmatch(r'[a-z]+', w)]
        if words:
            pages.setdefault(m[1], []).extend(words)
    return {x: [u for p, u in pages.items() if lang.get(p) == x] for x in 'AB'}


# the other references of the agreement rule ----------------------------

def bible(name, norm='NFC'):
    raw = open(DL + '/bible/%s.xml' % name, encoding='utf-8').read()
    words = []
    for seg in re.findall(r'<seg(?:\s[^>]*)?>(.*?)</seg>', raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize(norm, html.unescape(seg).lower()) + ' ':
            if unicodedata.category(ch)[0] in 'LM':
                cur.append(ch)
            elif cur:
                words.append(cur)
                cur = []
        if len(words) >= CAP * 3:
            break
    return words


def roman():
    r = random.Random(0)
    vals = range(1, 1001)
    table = [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'),
             (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iiij'), (1, 'i')]
    out = []
    for n in r.choices(list(vals), [1 / n for n in vals], k=CAP):
        s = ''
        for v, t in table:
            while n >= v:
                s += t
                n -= v
        out.append(list(s[:-1] + 'j' if s.endswith('i') and len(s) > 1 else s))
    return out


def chant_reference(rows):
    def key(r):
        m = re.search(r'(\d+)([rv]?)', r[2] or '')
        return (r[1], (int(m[1]), m[2]) if m else (10**9, r[2] or ''), seq(r[3]))
    out = []
    for r in sorted(rows, key=key):
        v = re.sub(r'[34567]', '---', r[4].replace('1', '', 1))
        v = re.sub(r'[^9a-sA-S-]|[iI]', '', v)
        for word in re.split(r'-{3,}', v):
            w = word.replace('-', '').lower()
            if w:
                out.append(list(w))
        if len(out) >= CAP:
            break
    return out


def references(rows):
    ref = {n: bible(n) for n in ('Latin', 'Italian', 'German', 'Turkish', 'Finnish', 'Hungarian', 'Hindi')}
    ref['Hebrew'] = [[c for c in w if unicodedata.category(c)[0] == 'L'] for w in bible('Hebrew', 'NFD')]
    ref['Vietnamese'] = bible('Vietnamese', 'NFD')
    korean = bible('Korean')
    ref['Korean blocks'] = [list(unicodedata.normalize('NFD', ch)) for w in korean for ch in w
                            if '\uac00' <= ch <= '\ud7a3']
    ref['Korean words'] = [list(unicodedata.normalize('NFD', ''.join(w))) for w in korean]
    ref['Roman numerals, random'] = roman()
    ref['Chant'] = chant_reference(rows)
    with open(RESEARCH + '/voynich_phase6/data/timm_generated_text.txt') as f:
        ref['Timm generator'] = [GLYPH.findall(w) for l in f if not l.startswith('#') for w in l.split()]
    return ref


# measures --------------------------------------------------------------

def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi(pairs):
    n = len(pairs)
    a, b, ab = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def best_order(words):
    """Share of within-word symbol pairs following the best single order found by moving one symbol."""
    c = Counter((w[i], w[j]) for w in words for i in range(len(w)) for j in range(i + 1, len(w))
                if w[i] != w[j])
    syms = sorted({s for p in c for s in p})
    order = sorted(syms, key=lambda s: -sum(c[s, t] - c[t, s] for t in syms))

    def good(o):
        rank = {s: i for i, s in enumerate(o)}
        return sum(v for (a, b), v in c.items() if rank[a] < rank[b])
    best, moved = good(order), True
    while moved:
        moved = False
        for s in list(order):
            rest = [x for x in order if x != s]
            for k in range(len(rest) + 1):
                cand = rest[:k] + [s] + rest[k:]
                g = good(cand)
                if g > best:
                    order, best, moved = cand, g, True
    return best / sum(c.values())


def edit1(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def one_off(words, seed):
    r, obs, exp = random.Random(seed), 0, 0
    for i in range(0, len(words) - PAGE + 1, PAGE):
        s = words[i:i + PAGE]
        obs += sum(edit1(s[j], s[j + 1]) for j in range(len(s) - 1))
        exp += sum(edit1(s[j], s[r.randrange(len(s))]) for j in range(len(s) - 1) for _ in range(5)) / 5
    return obs / exp


def measures(units):
    words = [list(w) for w in units if w][:CAP]
    sym = Counter(s for w in words for s in w)
    n = sum(sym.values())
    common = {s for s, v in sym.items() if v / n >= 0.005}
    pos, joint, big = Counter(), Counter(), Counter()
    for w in words:
        for i, s in enumerate(w):
            p = 'alone' if len(w) == 1 else 'first' if i == 0 else 'last' if i == len(w) - 1 else 'mid'
            pos[p] += 1
            joint[s, p] += 1
            if i:
                big[w[i - 1], s] += 1
    prev = Counter()
    for (a, _), v in big.items():
        prev[a] += v
    t = Counter((a, b) for w in words for a, b in zip(w, w[1:]) if a != b and a in common and b in common)
    both = sum(2 * min(t[a, b], t.get((b, a), 0)) for a, b in list(t) if a < b)
    keys = [''.join(w) for w in words]
    obs = exp = 0
    for i in range(0, len(keys) - PAGE + 1, PAGE):
        s = keys[i:i + PAGE]
        p = sum(v * (v - 1) for v in Counter(s).values()) / (len(s) * (len(s) - 1))
        obs += sum(a == b for a, b in zip(s, s[1:]))
        exp += p * (len(s) - 1)
    vals = [best_order([[s for s in w if s in common] for w in words]),
            (entropy(sym) + entropy(pos) - entropy(joint)) / entropy(sym), both / sum(t.values()),
            entropy(big) - entropy(prev), n / len(words), sum(v for _, v in sym.most_common(5)) / n,
            obs / exp, one_off(words, 0)]
    return dict(zip(KEYS, vals)), words


def shuffled(pages, seed):
    r = random.Random(seed)
    return [r.sample(p, len(p)) for p in pages]


def edge_pairs(pages):
    return [(a[-1], b[0]) for p in pages for a, b in zip(p, p[1:])]


def edge_excess(pages, base):
    return mi(edge_pairs(pages)) - sum(mi(edge_pairs(shuffled(pages, base + s))) for s in range(5)) / 5


CACHE = {}


def share(pages):
    hit = tot = 0
    for p in pages:
        for i, w in enumerate(p):
            tot += 1
            for j in range(max(0, i - 10), i):
                k = (p[j], w)
                r = CACHE.get(k)
                if r is None:
                    r = CACHE[k] = edit1(p[j], w)
                if r:
                    hit += 1
                    break
    return hit / tot


def near_excess(pages, base, real=None):
    real = share(pages) if real is None else real
    return 100 * (real - sum(share(shuffled(pages, base + s)) for s in range(5)) / 5)


def score(m, lo, hi):
    return [k for k in KEYS if lo[k] <= m[k] <= hi[k]]


# run -------------------------------------------------------------------

def main():
    values, sd = collections.OrderedDict(), {}
    rows = chant_rows()
    loaders = {b: voynich(b) for b in ('delete', 'keep')}
    ref = {n: measures(w)[0] for n, w in references(rows).items()}
    voy, voy_words = {}, {}
    for L in 'AB':
        voy[L], voy_words[L] = measures([u for p in loaders['delete'][L] for u in p])
    lo, hi = {}, {}
    for k in KEYS:
        tol = 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values()))
        lo[k] = min(voy['A'][k], voy['B'][k]) - tol
        hi[k] = max(voy['A'][k], voy['B'][k]) + tol
        values['range,%s,lo' % k], values['range,%s,hi' % k] = lo[k], hi[k]
    for n, m in ref.items():
        for k in KEYS:
            values['ref,%s,%s' % (n, k)] = m[k]
    for L in 'AB':
        name = 'Voynich ' + L
        for k in KEYS:
            values['%s,%s' % (name, k)] = voy[L][k]
        sd[name, 'next word one-off'] = statistics.stdev(one_off(voy_words[L], 100 + i) for i in range(RESEEDS))
        keep = measures([u for p in loaders['keep'][L] for u in p])[0]
        for k in KEYS:
            values['%s keep-braces,%s' % (name, k)] = keep[k]
        for b, suffix in (('delete', ''), ('keep', ' keep-braces')):
            pages = loaders[b][L]
            CACHE.clear()
            real = share(pages)
            values['%s%s,units' % (name, suffix)] = sum(map(len, pages))
            values['%s%s,near' % (name, suffix)] = near_excess(pages, 0, real)
            sd[name + suffix, 'near'] = statistics.stdev(
                near_excess(pages, 100 + 5 * i, real) for i in range(RESEEDS))
    vols = sample(rows)
    values['chant,sample'] = len(vols)
    for level in ('word', 'neume'):
        for coding in ('pitch', 'interval'):
            name = 'Chant %s, %s' % (level, coding)
            pages = chant(vols, level, coding)
            m, words = measures([u for p in pages for u in p])
            for k in KEYS:
                values['%s,%s' % (name, k)] = m[k]
            values['%s,agrees' % name] = ' '.join(k for k in score(m, lo, hi))
            values['%s,score' % name] = len(score(m, lo, hi))
            values['%s,units' % name] = sum(map(len, pages))
            within = mi([(x, y) for p in pages for w in p for x, y in zip(w, w[1:])])
            e = edge_excess(pages, 0)
            CACHE.clear()
            real = share(pages)
            values.update({'%s,edge' % name: e, '%s,within' % name: within, '%s,R' % name: e / within,
                           '%s,near' % name: near_excess(pages, 0, real)})
            es = [edge_excess(pages, 100 + 5 * i) for i in range(RESEEDS)]
            sd[name, 'edge'] = statistics.stdev(es)
            sd[name, 'R'] = statistics.stdev(x / within for x in es)
            sd[name, 'near'] = statistics.stdev(near_excess(pages, 100 + 5 * i, real) for i in range(RESEEDS))
            sd[name, 'next word one-off'] = statistics.stdev(one_off(words, 100 + i) for i in range(RESEEDS))
            print(name, 'done', file=sys.stderr, flush=True)
    write(values, sd)


def write(values, sd):
    os.makedirs(OUT, exist_ok=True)
    with open(OUT + '/values.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'value', 'reseed_sd'])
        for k, v in values.items():
            a, _, b = k.rpartition(',')
            s = sd.get((a, b))
            w.writerow([k, v if isinstance(v, (int, str)) else '%.6f' % v, '' if s is None else '%.6f' % s])
        for (a, b), s in sd.items():
            if '%s,%s' % (a, b) not in values:
                w.writerow(['%s,%s' % (a, b), '', '%.6f' % s])
    checks = []

    def add(name, source, logged, own, fmt, drawn=None, half=0.0, deciding=True):
        if drawn is None:
            tol, ok, shown = 'exact', fmt % own == logged, fmt % own
        else:
            t = 4 * math.sqrt(2) * sd[drawn] + half
            tol, ok = '%.5f' % t, abs(float(logged.rstrip('%')) - own) <= t
            shown = fmt % own
        checks.append([name, logged, shown, tol, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL', source])

    report = open(ROOT + '/results/t101_104.md', encoding='utf-8').read().split('\n## T103')[0]
    near_rows = []
    for no, line in enumerate(report.split('\n'), 1):
        cells = [c.strip().strip('*') for c in line.strip().strip('|').split('|')]
        src = 'results/t101_104.md:%d' % no
        if len(cells) == 10 and (cells[0].startswith('Voynich') or cells[0].startswith('Chant')):
            name = cells[0]
            for k, c in zip(KEYS, cells[1:9]):
                bare = c.replace(' ✗', '')
                own = values['%s,%s' % (name, k)]
                pct = k in PCT
                drawn = (name, k) if k == 'next word one-off' else None
                if pct:
                    add('%s: %s' % (name, k), src, bare, 100 * own, '%.0f%%')
                else:
                    add('%s: %s' % (name, k), src, bare, own, '%.2f', drawn, 0.005)
                if name.startswith('Chant'):
                    mark = 'differs' if c.endswith('✗') else 'agrees'
                    mine = 'agrees' if k in values[name + ',agrees'] else 'differs'
                    add('%s: %s mark' % (name, k), src, mark, mine, '%s')
            if name.startswith('Chant'):
                add(name + ': score', src, cells[9].split('/')[0], values[name + ',score'], '%d')
        elif len(cells) == 6 and ', ' in cells[0]:
            name = 'Chant ' + cells[0]
            near_rows.append(name)
            add(name + ': compare8 (table 2)', src, cells[1].split('/')[0], values[name + ',score'], '%d')
            add(name + ': edge excess', src, cells[2], values[name + ',edge'], '%+.3f', (name, 'edge'), 0.0005)
            add(name + ': within MI', src, cells[3], values[name + ',within'], '%.3f')
            add(name + ': R', src, cells[4], values[name + ',R'], '%.2f', (name, 'R'), 0.005)
            add(name + ': near-variant excess %', src, cells[5], values[name + ',near'], '%+.3f',
                (name, 'near'), 0.05)
    for L, logged, line in (('A', '+2.8%', 'findings.csv:100'), ('B', '+3.1%', 'findings.csv:100')):
        name = 'Voynich ' + L
        add(name + ': near-variant excess %', line, logged, values[name + ',near'], '%+.3f', (name, 'near'), 0.05)
        add(name + ': near-variant excess %, keep-braces loader', line, logged,
            values[name + ' keep-braces,near'], '%+.3f', (name + ' keep-braces', 'near'), 0.05, False)
    f098 = 'findings.csv:99'
    add('F098: word interval score', f098, '3', values['Chant word, interval,score'], '%d')
    add('F098: neume interval score', f098, '2', values['Chant neume, interval,score'], '%d')
    add('F098: word pitch score', f098, '3', values['Chant word, pitch,score'], '%d')
    add('F098: neume pitch score', f098, '2', values['Chant neume, pitch,score'], '%d')
    add('F098: word two-way', f098, '87%', 100 * values['Chant word, interval,two-way pairs'], '%.0f%%')
    add('F098: neume two-way', f098, '60%', 100 * values['Chant neume, interval,two-way pairs'], '%.0f%%')
    add('F098: word top-5', f098, '96%', 100 * values['Chant word, interval,top-5 share'], '%.0f%%')
    add('F098: word R', f098, '1.52', values['Chant word, interval,R'], '%.2f', ('Chant word, interval', 'R'), 0.005)
    add('F098: neume R', f098, '1.45', values['Chant neume, interval,R'], '%.2f', ('Chant neume, interval', 'R'), 0.005)
    add('F099: word near %', 'findings.csv:100', '+0.1%', values['Chant word, interval,near'], '%+.3f',
        ('Chant word, interval', 'near'), 0.05)
    add('F099: neume near %', 'findings.csv:100', '-0.1%', values['Chant neume, interval,near'], '%+.3f',
        ('Chant neume, interval', 'near'), 0.05)
    s = [values['Chant %s, interval,score' % u] for u in ('word', 'neume')]
    r = [values['Chant %s, interval,R' % u] for u in ('word', 'neume')]
    nv = [values['Chant %s, interval,near' % u] for u in ('word', 'neume')]
    for u, a, b in zip(('word', 'neume'), s, r):
        add('T101 gate: %s refuted (compare8 <= 4 or R >= 0.28)' % u, 'tasks.csv:102', 'True',
            str(a <= 4 or b >= 0.28), '%s')
    add('T102 gate: not shared (all excesses <= +0.5%)', 'tasks.csv:103', 'True', str(all(x <= 0.5 for x in nv)), '%s')
    add('chant sample size', 'results/t095_100.md:1', '1659', values['chant,sample'], '%d', deciding=False)
    add('chant word units', 'results/t095_100.md', '27778', values['Chant word, pitch,units'], '%d', deciding=False)
    add('chant neume units', 'results/t095_100.md', '72340', values['Chant neume, pitch,units'], '%d', deciding=False)
    add('Voynich A units', 'results/t095_100.md', '11232', values['Voynich A,units'], '%d', deciding=False)
    add('Voynich B units', 'results/t095_100.md', '23039', values['Voynich B,units'], '%d', deciding=False)
    with open(OUT + '/checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'T101', 'recount', 'tolerance', 'deciding', 'pass', 'source'])
        w.writerows(checks)
    bad = [c for c in checks if c[5] == 'FAIL']
    print(len(checks), 'rows,', sum(c[4] == 'yes' for c in checks), 'deciding,', len(bad), 'failing')
    for c in bad:
        print(c)


if __name__ == '__main__':
    main()
