import hashlib, os, random, re, sys
from collections import defaultdict

LOCUS = re.compile(r'^<([^.>]+)\.[^,>]+,.(..)[^>]*>\s*(.*)$')
UNIT = re.compile(r'cth|ckh|cph|cfh|ch|sh|@\d+;|.')
DRAWS = 5000


def opening(text):
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').lstrip('., ')
    m = UNIT.match(text)
    return None if not m or m.group() == '?' else m.group()


def read(path):
    pairs, prev, page_of_prev, inside, line_id = [], None, None, False, 0
    for raw in open(path, encoding='utf-8'):
        m = LOCUS.match(raw.rstrip('\n'))
        if not m or not m[2].startswith('P'):
            continue
        page, kind, text = m.groups()
        line_id += 1
        if '<%>' in text or page != page_of_prev:
            prev = None
            inside = '<%>' in text
        cur = (line_id, kind, opening(text))
        if inside and prev and prev[2] and cur[2]:
            pairs.append((page, prev, cur))
        prev, page_of_prev = cur, page
        if '<$>' in text:
            inside, prev = False, None
    return pairs


def expected(pairs):
    groups = defaultdict(list)
    for page, _, low in pairs:
        groups[page, low[1]].append(low)
    out = []
    for page, up, low in pairs:
        pool = [x for x in groups[page, low[1]] if x[0] != up[0]]
        out.append(sum(x[2] == up[2] for x in pool) / len(pool) if pool else 0.0)
    return out


def pct(values, p):
    return values[int(p / 100 * len(values))]


for path in sys.argv[1:]:
    name = os.path.basename(path)
    print(name, hashlib.sha256(open(path, 'rb').read()).hexdigest())
    pairs = read(path)
    rows = [(int(u[2] == l[2]), e, u[1], l[1]) for (_, u, l), e in zip(pairs, expected(pairs))]
    sets = {'stacked': [r for r in rows if r[2] == r[3] == 'P0'],
            'displaced': [r for r in rows if r[3] == 'P1'], 'all': rows}
    for label, s in sets.items():
        obs, exp = sum(r[0] for r in s), sum(r[1] for r in s)
        print(f'{label} n={len(s)} obs={obs} exp={exp:.4f} oe={obs / exp:.4f}')
    rng = random.Random(1312)
    n, stacked = len(sets['displaced']), sets['stacked']
    draws = []
    for _ in range(DRAWS):
        s = rng.sample(stacked, n)
        draws.append(sum(r[0] for r in s) / sum(r[1] for r in s))
    draws.sort()
    boot = defaultdict(list)
    rb = random.Random(13120)
    for _ in range(2000):
        b = sorted(rb.choices(draws, k=DRAWS))
        for p in (5, 50, 95):
            boot[p].append(pct(b, p))
    for p in (5, 50, 95):
        mean = sum(boot[p]) / len(boot[p])
        se = (sum((x - mean) ** 2 for x in boot[p]) / (len(boot[p]) - 1)) ** 0.5
        print(f'p{p}={pct(draws, p):.4f} se={se:.4f}')
    d = sum(r[0] for r in sets['displaced']) / sum(r[1] for r in sets['displaced'])
    verdict = 'supported' if d >= pct(draws, 95) else 'refuted' if d <= pct(draws, 50) else 'undecided'
    print(f'rule={verdict}')
