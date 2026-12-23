"""Recount of T668: seven opening pairs by scribal hand."""
import json, math, os, random, re, sys
from collections import Counter

DATA = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
PAIRS = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]
PAIRSET = set(PAIRS)
NAMES = [a + '>' + b for a, b in PAIRS]
DRAWS = 10000


def opening(text):
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = re.sub(r"@\d+;|[{}']", '', text)
    text = text.strip().lstrip('.,')
    if text[:2] in ('ch', 'sh'):
        return text[:2]
    return text[:1] if text[:1] and text[0] in 'odysq' else '-'


def load(name):
    paras, cur, page, head = [], None, None, {}
    with open(os.path.join(DATA, name), encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            raw = raw.rstrip('\n')
            if raw.startswith('#'):
                continue
            m = re.match(r'<(f\w+)>\s', raw)
            if m:
                page = m.group(1)
                head[page] = dict(re.findall(r'\$(\w)=(\w)', raw))
                cur = None
                continue
            m = re.match(r'<(f\w+)\.[^,>]+,.(\w)\w*[^>]*>\s*(.*)', raw)
            if not m or m.group(2) != 'P':
                continue
            text = m.group(3)
            if cur is None or '<%>' in text:
                cur = {'page': page, 'hand': head[page].get('H'), 'lang': head[page].get('L'), 'lines': []}
                paras.append(cur)
            cur['lines'].append(opening(text))
            if '<$>' in text:
                cur = None
    return paras


def observed(groups):
    c = Counter()
    for g in groups:
        for a, b in zip(g, g[1:]):
            if (a, b) in PAIRSET:
                c[a, b] += 1
    return c


def expected(groups):
    e = Counter()
    for g in groups:
        n = len(g)
        free = list(range(2, n - 1))
        middle = Counter(g[i] for i in free)
        k = len(free)
        for i in range(n - 1):
            a_free, b_free = i in free, i + 1 in free
            for a, b in PAIRS:
                if a_free and b_free:
                    p = middle[a] * (middle[b] - (a == b)) / (k * (k - 1))
                elif a_free:
                    p = middle[a] / k * (g[i + 1] == b)
                elif b_free:
                    p = (g[i] == a) * middle[b] / k
                else:
                    p = float(g[i] == a and g[i + 1] == b)
                e[a, b] += p
    return e


def shuffled(groups, rng):
    out = []
    for g in groups:
        if len(g) > 4:
            mid = g[2:-1]
            rng.shuffle(mid)
            g = g[:2] + mid + g[-1:]
        out.append(g)
    return out


def total(groups):
    return sum(1 for g in groups for i in range(len(g) - 1) if (g[i], g[i + 1]) in PAIRSET)


def plant(groups, target, rng):
    groups = [list(g) for g in groups]
    slots = [j for j, g in enumerate(groups) if len(g) > 4]
    now = total(groups)
    for _ in range(400000):
        if now == target:
            return groups, True
        j = rng.choice(slots)
        g = groups[j]
        a, b = rng.sample(range(2, len(g) - 1), 2)
        before = total([g])
        g[a], g[b] = g[b], g[a]
        new = now - before + total([g])
        if (now < target and now <= new <= target) or (now > target and target <= new <= now):
            now = new
        else:
            g[a], g[b] = g[b], g[a]
    return groups, False


def hand_result(paras, gate):
    groups = [p['lines'] for p in paras]
    obs, exp = observed(groups), expected(groups)
    res = {'paragraphs': len(groups), 'lines': sum(map(len, groups)),
           'pairs': sum(len(g) - 1 for g in groups),
           'O': sum(obs.values()), 'E': sum(exp.values()),
           'per_pair': {n: [obs[k], exp[k]] for n, k in zip(NAMES, PAIRS)}}
    rng = random.Random(1346)
    null = sorted(total(shuffled(groups, rng)) for _ in range(DRAWS))
    mean = sum(null) / DRAWS
    res['null_mean'] = mean
    res['null_sd'] = math.sqrt(sum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    tail = Counter(null)
    pv, acc = {}, 0
    for t in range(max(null + [res['O']]) + 60, -1, -1):
        acc += tail[t]
        pv[t] = (1 + acc) / (DRAWS + 1)
    res['p'] = pv[res['O']]
    res['null_max'] = null[-1]
    if gate and res['lines'] >= 50:
        target = round(1.3701 * res['E'])
        plants = [plant(shuffled(groups, rng), target, rng) for _ in range(20)]
        res['planted'] = target
        res['cut'] = min(t for t in pv if pv[t] < .01)
        res['completed'] = sum(ok for _, ok in plants)
        res['detected'] = sum(pv[total(g)] < .01 for g, ok in plants if ok)
        res['false'] = sum(pv[total(shuffled(groups, rng))] < .01 for _ in range(20))
    return res


def main():
    out = {}
    for reading, name in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'), ('ZL3b_davis', 'ZL3b-n.txt')):
        paras = load(name)
        if reading == 'ZL3b_davis':
            for p in paras:
                if p['page'] == 'f85r2':
                    p['hand'] = '4'
        sel = {h: [p for p in paras if p['hand'] == h] for h in '12345'}
        sel['A-1'] = [p for p in paras if p['lang'] == 'A' and p['hand'] not in (None, '1')]
        res = {h: hand_result(v, True) for h, v in sel.items() if v}
        pooled = observed([p['lines'] for p in paras])
        out[reading] = {'hands': res, 'pooled': {n: pooled[k] for n, k in zip(NAMES, PAIRS)},
                        'pooled_E': sum(expected([p['lines'] for p in paras]).values())}
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


if __name__ == '__main__':
    main()
