"""T1500: page-turn overlap under the reviewed code's conventions, written without its modules.
Usage: t1500_conv.py ZL.txt Latin.xml timm.txt SEED keep|drop OUT.json"""
import html, json, random, re, statistics, sys
from collections import Counter

DRAWS = 200
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')


def glyphs(w):
    return tuple(GLYPH.findall(w))


def voynich(path, lang, braces):
    """Pages in header order, and per page the paragraphs of 20 words or more."""
    order, strata, langs, paras, last = [], {}, {}, [], None
    for raw in open(path, encoding='utf-8'):
        head = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if head:
            order.append(head[1])
            strata[head[1]] = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            if 'L' in strata[head[1]]:
                langs[head[1]] = strata[head[1]]['L']
            continue
        loc = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not loc:
            continue
        page, mark, t = loc.groups()
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t).replace('<->', '.')
        start = '<%>' in t or mark == '@'
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\{([^}]*)\}', r'\1' if braces == 'keep' else '', t).replace(',', '.')
        words = [glyphs(x) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if not words or langs.get(page) != lang:
            continue
        if start or not paras or page != last:
            paras.append((page, []))
        paras[-1][1].extend(words)
        last = page
    pages = {}
    for page, words in paras:
        if len(words) >= 20:
            pages.setdefault(page, []).append(words)
    return pages, order, {p: (s.get('I'), s.get('H')) for p, s in strata.items()}


def latin(path):
    raw = open(path, encoding='utf-8').read()
    books = {}
    for book, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        books.setdefault(book, []).extend(re.findall(r'[a-z]+', html.unescape(seg).lower()))
    pages, order = {}, []
    for book, words in books.items():
        chunks = [words[i:i + 40] for i in range(0, len(words) - 39, 40)]
        for k in range(0, len(chunks) - 4, 5):
            pages[book, k // 5] = chunks[k:k + 5]
            order.append((book, k // 5))
        if len(order) >= 400:
            break
    return pages, order, {p: p[0] for p in order}


def timm(path):
    words = [glyphs(''.join(GLYPH.findall(w))) for line in open(path, encoding='utf-8')
             if not line.startswith('#') for w in line.split()]
    pages = {i: [words[i * 200 + j * 40:i * 200 + (j + 1) * 40] for j in range(5)]
             for i in range(len(words) // 200)}
    return pages, sorted(pages), {p: 0 for p in pages}


def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


def count(pages, order, strata, rng):
    pos = {p: i for i, p in enumerate(order)}
    by = {}
    for p in pages:
        by.setdefault(strata[p], []).append(p)

    def apart(x, y):
        return x != y and abs(pos[x] - pos[y]) > 1

    turns = [(a, b) for a, b in zip(order, order[1:]) if a in pages and b in pages
             and sum(apart(x, y) for x in by[strata[a]] for y in by[strata[b]]) >= 3]
    cache = {}

    def pair(x, y):
        if (x, y) not in cache:
            a, b = set(pages[x][-1]), set(pages[y][0])
            cache[x, y] = (len(a & b), sum(any(one_edit(t, u) for u in a) for t in b - a))
        return cache[x, y]

    obs = [sum(pair(a, b)[k] for a, b in turns) for k in (0, 1)]
    null = [[], []]
    for _ in range(DRAWS):
        s = [0, 0]
        for a, b in turns:
            while True:
                x, y = rng.choice(by[strata[a]]), rng.choice(by[strata[b]])
                if apart(x, y):
                    break
            e, v = pair(x, y)
            s[0] += e
            s[1] += v
        null[0].append(s[0])
        null[1].append(s[1])
    out = {'turns': len(turns)}
    for k, name in enumerate(('exact', 'variant')):
        m, sd = statistics.mean(null[k]), statistics.pstdev(null[k])
        out[name] = {'obs': obs[k], 'null': m, 'sd': sd, 'excess': obs[k] / m - 1, 'z': (obs[k] - m) / sd}
    e, v = out['exact'], out['variant']
    if v['z'] >= 3 and v['excess'] >= e['excess']:
        out['reading'] = 'copying'
    elif e['z'] >= 3 and v['excess'] < e['excess'] / 2:
        out['reading'] = 'topical'
    else:
        out['reading'] = 'unclear'
    return out


def main():
    ivtff, bible, gen, seed, braces, dest = sys.argv[1:]
    rng = random.Random(int(seed))  # one stream across the four texts, in this order
    res = {'latin': count(*latin(bible), rng), 'timm': count(*timm(gen), rng),
           'voynich_a': count(*voynich(ivtff, 'A', braces), rng),
           'voynich_b': count(*voynich(ivtff, 'B', braces), rng)}
    with open(dest, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')


if __name__ == '__main__':
    main()
