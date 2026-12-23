"""T1500, exploratory: take each page's actual first and last paragraph, then require 20 words.
Usage: t1500_explore.py ZL.txt SEED OUT.json"""
import json, random, re, statistics, sys

from t1500_conv import DRAWS, glyphs, one_edit


def voynich(path, lang):
    order, strata, langs, pages, last = [], {}, {}, {}, None
    for raw in open(path, encoding='utf-8'):
        head = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if head:
            order.append(head[1])
            meta = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            strata[head[1]] = (meta.get('I'), meta.get('H'))
            langs[head[1]] = meta.get('L')
            continue
        loc = re.match(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not loc or langs.get(loc[1]) != lang:
            continue
        page, mark, t = loc.groups()
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t).replace('<->', '.')
        start = '<%>' in t or mark == '@'
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        words = [glyphs(x) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if not words:
            continue
        if start or page != last:
            pages.setdefault(page, []).append([])
        pages[page][-1].extend(words)
        last = page
    return pages, order, strata


def count(pages, order, strata, rng):
    pos = {p: i for i, p in enumerate(order)}
    tail = {p: set(v[-1]) for p, v in pages.items() if len(v[-1]) >= 20}
    head = {p: set(v[0]) for p, v in pages.items() if len(v[0]) >= 20}
    xs, ys = {}, {}
    for side, out in ((tail, xs), (head, ys)):
        for p in side:
            out.setdefault(strata[p], []).append(p)

    def apart(x, y):
        return x != y and abs(pos[x] - pos[y]) > 1

    turns = [(a, b) for a, b in zip(order, order[1:]) if a in tail and b in head
             and sum(apart(x, y) for x in xs[strata[a]] for y in ys[strata[b]]) >= 3]

    def pair(x, y):
        a, b = tail[x], head[y]
        return len(a & b), sum(any(one_edit(t, u) for u in a) for t in b - a)

    obs = [sum(pair(a, b)[k] for a, b in turns) for k in (0, 1)]
    null = [[], []]
    for _ in range(DRAWS):
        s = [0, 0]
        for a, b in turns:
            while True:
                x, y = rng.choice(xs[strata[a]]), rng.choice(ys[strata[b]])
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
        out[name] = {'obs': obs[k], 'null': m, 'excess': obs[k] / m - 1, 'z': (obs[k] - m) / sd}
    e, v = out['exact'], out['variant']
    out['reading'] = ('copying' if v['z'] >= 3 and v['excess'] >= e['excess'] else
                      'topical' if e['z'] >= 3 and v['excess'] < e['excess'] / 2 else 'unclear')
    return out


if __name__ == '__main__':
    path, seed, dest = sys.argv[1:]
    res = {f'voynich_{lang.lower()}': count(*voynich(path, lang), random.Random(int(seed))) for lang in 'AB'}
    with open(dest, 'w') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
