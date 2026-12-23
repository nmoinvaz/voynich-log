"""Recount of T668: seven opening pairs by scribal hand."""
import json, math, os, random, re, sys
from collections import Counter

DATA = os.path.expanduser('~/Source/voynich-log/dl/ivtff')
PAIRS = [('y', 'o'), ('y', 'd'), ('o', 'q'), ('d', 'q'), ('s', 'q'), ('q', 'ch'), ('q', 'sh')]
PAIRSET = set(PAIRS)
NAMES = [a + '>' + b for a, b in PAIRS]
DRAWS = 10000


# Steps T668 leaves unstated: False is the reviewed code's convention, True the blind first reading.
STEPS = ('any_sign', 'no_language_filter', 'end_marker', 'no_at_start', 'all_page_names',
         'start_kept_on_empty')
TOKEN = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
ALL_BLIND = ('any_sign', 'no_language_filter', 'end_marker', 'no_at_start', 'all_page_names',
             'start_kept_on_empty', 'file_order')


def opening(text, any_sign):
    text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', text)
    if not any_sign:
        text = text.replace('<->', '.')
        text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text)).replace(',', '.')
        words = [w for w in text.split('.') if re.fullmatch('[a-z]+', w)]
        if not words:
            return None
        first = TOKEN.match(words[0]).group()
    else:
        text = re.sub(r"<[^>]*>|@\d+;|[{}']", '', text).strip().lstrip('.,')
        first = text[:2] if text[:2] in ('ch', 'sh') else text[:1]
    return first if first in ('q', 'ch', 'sh', 'o', 'd', 'y', 's') else '-'


def load(name, on=()):
    page_re = r'f\w+' if 'all_page_names' in on else r'f\d+[rv]\d?'
    paras, cur, head = [], None, {}
    with open(os.path.join(DATA, name), encoding='utf-8') as fh:
        for raw in fh:
            raw = raw.rstrip('\n')
            m = re.match(r'<(' + page_re + r')>\s*<!(.*)>', raw)
            if m:
                head[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
                cur = None
                continue
            m = re.match(r'<(' + page_re + r')\.\d+,([@+*=~&/!]?)P\w?>\s*(.*)', raw)
            if not m:
                continue
            page, locator, text = m.groups()
            lang = head.get(page, {}).get('L')
            if 'no_language_filter' not in on and lang not in ('A', 'B'):
                continue
            start = '<%>' in text or (locator == '@' and 'no_at_start' not in on)
            first = opening(text, 'any_sign' in on)
            if first is None:
                if start and 'start_kept_on_empty' in on:
                    cur = None
                continue
            if start or cur is None or cur['page'] != page:
                cur = {'page': page, 'hand': head[page].get('H'), 'lang': lang, 'lines': []}
                paras.append(cur)
            cur['lines'].append(first)
            if '<$>' in text and 'end_marker' in on:
                cur = None
    # the reviewed loader lists every Currier A paragraph before every B paragraph
    return paras if 'file_order' in on else sorted(paras, key=lambda p: str(p['lang']))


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
    on = ALL_BLIND if "--blind" in sys.argv else ()
    out = {}
    for reading, name in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'), ('ZL3b_davis', 'ZL3b-n.txt')):
        paras = load(name, on)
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
        out[reading]['hand4_pages'] = sorted({p['page'] for p in sel['4']})
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


if __name__ == '__main__':
    main()
