import json, math, collections
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
TEXTS = None
def texts():
    global TEXTS
    if TEXTS is None: TEXTS = json.load(open(W + 'texts.json'))
    return TEXTS
BENCH_SPLIT = {'cth': ['t', 'ch'], 'ckh': ['k', 'ch'], 'cph': ['p', 'ch'], 'cfh': ['f', 'ch']}

def parse(name, marks, mode='count', before=True, nulls=(), splitbench=False, part='train'):
    """Units per line for one parsing. A unit is 'base|marks'; marks with no base stand alone as '_|marks'."""
    T = texts()[name]; marks = set(marks); nulls = set(nulls); out = []
    tag = (lambda p: str(len(p))) if mode == 'count' else (lambda p: '+'.join(p))
    for line, sp in zip(T['lines'], T['split']):
        if sp != part: continue
        units = []
        for word in line:
            if splitbench: word = [x for s in word for x in BENCH_SPLIT.get(s, [s])]
            pend = []; cur = None
            for s in word:
                if s in nulls: continue
                if s in marks: pend.append(s); continue
                if before: units.append(s + '|' + tag(pend)); pend = []
                else:
                    if cur is not None: units.append(cur + '|' + tag(pend))
                    elif pend: units.append('_|' + tag(pend))
                    cur = s; pend = []
            if not before and cur is not None: units.append(cur + '|' + tag(pend)); pend = []
            if pend: units.append('_|' + tag(pend))
        out.append(units)
    return out

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0.0
def metrics(lines):
    uni = collections.Counter(u for l in lines for u in l)
    bi = collections.Counter(p for l in lines for p in zip(l, l[1:]))
    n = sum(uni.values()); cov = 0; k99 = 0
    for _, v in uni.most_common():
        cov += v; k99 += 1
        if cov >= 0.99 * n: break
    h2 = H(bi) - H(collections.Counter(a for a, _ in bi.elements())) if bi else 0.0
    by = collections.defaultdict(collections.Counter); cls = collections.Counter()
    for u, v in uni.items():
        b, q = u.split('|'); by[b][q] += v; cls[q] += v
    classes = [q for q, v in cls.items() if v >= 20]
    bases = [b for b in by if b != '_' and sum(by[b].values()) >= 0.01 * n]
    if len(classes) > 1:
        top = min(classes, key=lambda q: cls[q]); lower = [q for q in classes if q != top]
        cells = [(b, q) for b in bases for q in lower]
        fill = sum(by[b][q] >= 5 for b, q in cells) / len(cells) if cells else 0.0
    else: fill = 0.0
    return dict(units=n, types=len(uni), k99=k99, h2=round(h2, 3), fill=round(fill, 3), classes=len(classes))

def sign_rank(name):
    T = texts()[name]
    c = collections.Counter(s for l, sp in zip(T['lines'], T['split']) if sp == 'train' for w in l for s in w)
    return [s for s, _ in c.most_common()], c
