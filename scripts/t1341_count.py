"""Count T644's line-pair statistics: t1341_count.py <ivtff dir> <out.json>"""
import itertools
import json
import math
import random
import re
import sys
from collections import Counter

READINGS = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}
PAIRS = [('q', 'ch'), ('o', 'q'), ('d', 'q')]
DRAWS = 5000


def first_word(text):
    text = re.sub(r'<!.*?>', '', text).replace('<%>', '').replace('<$>', '')
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'\[([^\]:]*)(?::[^\]]*)*\]', r'\1', text)
    text = re.sub(r"[{}']", '', text)
    text = re.sub(r'@\d+;', '*', text)
    words = [w for w in re.split(r'[.,\s]+', text) if w]
    return words[0] if words else ''


def load(path):
    paragraphs, page, quire, keep, current = [], None, None, False, None
    for number, raw in enumerate(open(path, encoding='utf-8', errors='replace'), 1):
        if raw.startswith('#'):
            continue
        head = re.match(r'<(f[A-Za-z0-9]+)>\s*(<!.*?>)?', raw)
        if head:
            page, current = head.group(1), None
            meta = head.group(2) or ''
            found = re.search(r'\$Q=(\w)', meta)
            quire = found.group(1) if found else '?'
            keep = re.search(r'\$L=[AB]\b', meta) is not None
            continue
        locus = re.match(r'<([A-Za-z0-9]+)\.\d+[a-z]?,(.)(\w)(\w)[^>]*>\s*(.*)', raw)
        if not locus or not keep or locus.group(3) != 'P':
            continue
        text = locus.group(5)
        if '<%>' in text or current is None:
            current = {'page': page, 'quire': quire, 'words': [], 'lines': []}
            paragraphs.append(current)
        current['words'].append(first_word(text))
        current['lines'].append(number)
        if '<$>' in text:
            current = None
    return paragraphs


def labels(words, above, below):
    return [1 if w.startswith(above) else 2 if w.startswith(below) else 0 for w in words]


def split(seq):
    """Positions that stay put and positions that move."""
    n = len(seq)
    return list(seq[:2]), list(seq[2:n - 1]), list(seq[n - 1:]) if n > 2 else []


def forward_reverse(seq, lag=1):
    f = r = 0
    for x, y in zip(seq, seq[lag:]):
        if x == 1 and y == 2:
            f += 1
        elif x == 2 and y == 1:
            r += 1
    return f, r


def arrangement_counts(seq):
    """Counter of (F, R) over distinct arrangements of the middle labels."""
    head, middle, tail = split(seq)
    states = {(middle.count(0), middle.count(1), middle.count(2), head[-1]): Counter({forward_reverse(head): 1})}
    for _ in middle:
        step = {}
        for (n0, n1, n2, prev), dist in states.items():
            for lab, left in enumerate((n0, n1, n2)):
                if not left:
                    continue
                key = (n0 - (lab == 0), n1 - (lab == 1), n2 - (lab == 2), lab)
                target = step.setdefault(key, Counter())
                df, dr = prev == 1 and lab == 2, prev == 2 and lab == 1
                for (f, r), c in dist.items():
                    target[f + df, r + dr] += c
        states = step
    total = Counter()
    for key, dist in states.items():
        prev = key[3]
        df = bool(tail) and prev == 1 and tail[0] == 2
        dr = bool(tail) and prev == 2 and tail[0] == 1
        for (f, r), c in dist.items():
            total[f + df, r + dr] += c
    return total


def conditional_f(seq, cache={}):
    key = tuple(seq)
    if key not in cache:
        f, r = forward_reverse(seq)
        dist = {a: c for (a, b), c in arrangement_counts(seq).items() if a + b == f + r}
        total = sum(dist.values())
        cache[key] = {a: c / total for a, c in dist.items()}
    return cache[key]


def convolve(dists):
    out = {0: 1.0}
    for dist in dists:
        step = {}
        for a, p in out.items():
            for b, q in dist.items():
                step[a + b] = step.get(a + b, 0.0) + p * q
        out = step
    return out


def tail(dist, at):
    return math.fsum(p for v, p in dist.items() if v >= at)


def block_lengths(m, offset):
    out = [offset] if offset else []
    left = m - offset
    while left > 0:
        out.append(3)
        left -= 3
    used, clipped = 0, []
    for size in out:
        size = min(size, m - used)
        if size:
            clipped.append(size)
            used += size
    return clipped


def block_exact(seq, cache={}):
    """Exact distribution of adjacent D under the block shuffle."""
    key = tuple(seq)
    if key in cache:
        return cache[key]
    head, middle, end = split(seq)
    total = {}
    for offset in range(3):
        f, r = forward_reverse(head)
        states = {(head[-1], f - r): 1 / 3}
        at = 0
        for size in block_lengths(len(middle), offset):
            block = middle[at:at + size]
            at += size
            orders = list(itertools.permutations(block))
            step = {}
            for (prev, d), p in states.items():
                for order in orders:
                    f, r = forward_reverse([prev, *order])
                    k = (order[-1], d + f - r)
                    step[k] = step.get(k, 0.0) + p / len(orders)
            states = step
        for (prev, d), p in states.items():
            f, r = forward_reverse([prev, *end])
            total[d + f - r] = total.get(d + f - r, 0.0) + p
    cache[key] = total
    return total


def permutations_for(sizes, blocks):
    rng = random.Random(644)
    out = [[] for _ in sizes]
    for _ in range(DRAWS):
        for i, m in enumerate(sizes):
            if m < 2:
                continue
            order = list(range(m))
            if blocks:
                at = 0
                for size in block_lengths(m, rng.randrange(3)):
                    part = order[at:at + size]
                    rng.shuffle(part)
                    order[at:at + size] = part
                    at += size
            else:
                rng.shuffle(order)
            out[i].append(bytes(order))
    return out


def simulate(seqs, perms, lag):
    """D per draw for each paragraph that holds both glyphs, else None."""
    out = []
    for seq, orders in zip(seqs, perms):
        if 1 not in seq or 2 not in seq:
            out.append(None)
            continue
        head, middle, end = split(seq)
        if len(middle) < 2:
            f, r = forward_reverse(seq, lag)
            out.append([f - r] * DRAWS)
            continue
        ds = []
        for order in orders:
            f, r = forward_reverse(head + [middle[j] for j in order] + end, lag)
            ds.append(f - r)
        out.append(ds)
    return out


def p_draws(columns, observed):
    total = [sum(row) for row in zip(*columns)] if columns else [0] * DRAWS
    hits = sum(d >= observed for d in total)
    return hits, (hits + 1) / (DRAWS + 1), total


def lag_counts(seqs, lag):
    f = r = n = 0
    for seq in seqs:
        a, b = forward_reverse(seq, lag)
        f, r, n = f + a, r + b, n + max(0, len(seq) - lag)
    return f, r, n


def omissions(paragraphs, seqs, sims, observed, unit):
    """Largest p for each test after leaving out one page or quire."""
    groups = sorted({p[unit] for p in paragraphs})
    totals = {name: [sum(row) for row in zip(*[c for c in cols if c])] for name, cols in sims.items()}
    worst = {}
    for group in groups:
        inside = [i for i, p in enumerate(paragraphs) if p[unit] == group]
        kept = [s for i, s in enumerate(seqs) if paragraphs[i][unit] != group]
        ps = {}
        f = sum(forward_reverse(s)[0] for s in kept)
        ps['orientation'] = tail(convolve(conditional_f(s) for s in kept if 1 in s and 2 in s), f)
        for name, lag in (('block', 1), ('distance2', 2), ('distance3', 3)):
            gone = [sims[name][i] for i in inside if sims[name][i]]
            total = totals[name]
            if gone:
                total = [t - sum(row) for t, *row in zip(total, *gone)]
            a, b, _ = lag_counts(kept, lag)
            ps[name] = (sum(d >= a - b for d in total) + 1) / (DRAWS + 1)
        exact = convolve(block_exact(s) for s in kept if 1 in s and 2 in s)
        a, b, _ = lag_counts(kept, 1)
        ps['block_exact'] = tail(exact, a - b)
        for name, p in ps.items():
            if name not in worst or p > worst[name][0]:
                worst[name] = [p, group]
    return {'groups': len(groups), 'worst': worst}


def measure(paragraphs, pair, perms, full):
    seqs = [labels(p['words'], *pair) for p in paragraphs]
    both = [s for s in seqs if 1 in s and 2 in s]
    out = {}
    for lag in (1, 2, 3):
        f, r, n = lag_counts(seqs, lag)
        out[f'F{lag}'], out[f'R{lag}'], out[f'D{lag}'], out[f'pairs{lag}'] = f, r, f - r, n
        out[f'rate{lag}'] = (f - r) / n
    out['p_orient'] = tail(convolve(conditional_f(s) for s in both), out['F1'])
    sims = {'block': simulate(seqs, perms['block'], 1),
            'distance2': simulate(seqs, perms['shuffle'], 2),
            'distance3': simulate(seqs, perms['shuffle'], 3)}
    for name, lag in (('block', 1), ('distance2', 2), ('distance3', 3)):
        hits, p, _ = p_draws([c for c in sims[name] if c], out[f'D{lag}'])
        out[f'hits_{name}'], out[f'p_{name}'] = hits, p
    out['p_block_exact'] = tail(convolve(block_exact(s) for s in both), out['D1'])
    if full:
        out['omit_page'] = omissions(paragraphs, seqs, sims, out['D1'], 'page')
        out['omit_quire'] = omissions(paragraphs, seqs, sims, out['D1'], 'quire')
    return out


def sample_total_f(seqs, target, rng, count):
    """Uniform middle shuffles conditioned on the summed forward count."""
    dists = []
    for seq in seqs:
        counts = Counter()
        for (f, _), c in arrangement_counts(seq).items():
            counts[f] += c
        total = sum(counts.values())
        dists.append({f: c / total for f, c in sorted(counts.items())})
    suffix = [{0: 1.0}]
    for dist in reversed(dists):
        suffix.append(convolve([suffix[-1], dist]))
    suffix.reverse()
    memos = [{} for _ in seqs]

    def ways(i, n0, n1, n2, prev, at, need):
        key = (n0, n1, n2, prev, need)
        if key not in memos[i]:
            head, middle, end = split(seqs[i])
            if at == len(middle):
                memos[i][key] = int((bool(end) and prev == 1 and end[0] == 2) == need)
            else:
                memos[i][key] = sum(
                    ways(i, n0 - (lab == 0), n1 - (lab == 1), n2 - (lab == 2), lab, at + 1,
                         need - (prev == 1 and lab == 2))
                    for lab, left in enumerate((n0, n1, n2)) if left and need >= (prev == 1 and lab == 2))
        return memos[i][key]

    texts = []
    for _ in range(count):
        text, left = [], target
        for i, seq in enumerate(seqs):
            options = [(f, p * suffix[i + 1].get(left - f, 0.0)) for f, p in dists[i].items()]
            f = rng.choices([o[0] for o in options], [o[1] for o in options])[0]
            left -= f
            head, middle, end = split(seq)
            have = [middle.count(0), middle.count(1), middle.count(2)]
            prev, need, order = head[-1], f - forward_reverse(head)[0], []
            for at in range(len(middle)):
                weights = [0, 0, 0]
                for lab in range(3):
                    step = prev == 1 and lab == 2
                    if have[lab] and need >= step:
                        rest = [h - (j == lab) for j, h in enumerate(have)]
                        weights[lab] = ways(i, *rest, lab, at + 1, need - step)
                lab = rng.choices(range(3), weights)[0]
                need -= prev == 1 and lab == 2
                have[lab] -= 1
                prev = lab
                order.append(lab)
            text.append(head + order + end)
        assert left == 0 and lag_counts(text, 1)[0] == target
        texts.append(text)
    return texts


def drift_keys(seqs, rng):
    out = []
    for seq in seqs:
        middle = split(seq)[1]
        rng.shuffle(middle)
        out.append([(rng.random(), lab) for lab in middle])
    return out


def drifted(seqs, keys, strength):
    text = []
    for seq, pairs in zip(seqs, keys):
        head, _, end = split(seq)
        moved = sorted((k - strength * (lab == 1) + strength * (lab == 2), lab) for k, lab in pairs)
        text.append(head + [lab for _, lab in moved] + end)
    return text


def call(text, perms):
    both = [s for s in text if 1 in s and 2 in s]
    f, r, n = lag_counts(text, 1)
    orient = tail(convolve(conditional_f(s) for s in both), f) < .01
    block = p_draws([c for c in simulate(text, perms['block'], 1) if c], f - r)[1] < .01
    rates = [(a - b) / m for a, b, m in (lag_counts(text, k) for k in (1, 2, 3))]
    distance = rates[0] > rates[1] and rates[0] > rates[2]
    return {'orientation': orient, 'blocks': block, 'distance': distance,
            'joint': orient and block and distance}


def controls(paragraphs, observed, perms):
    seqs = [labels(p['words'], 'q', 'ch') for p in paragraphs]
    rng = random.Random(644)
    out = {}
    ordered = sample_total_f(seqs, observed['F1'], rng, 20)
    out['ordered'] = Counter()
    for text in ordered:
        out['ordered'].update({k: int(v) for k, v in call(text, perms).items()})
    strengths = [i / 10 for i in range(11)]
    sets = [drift_keys(seqs, rng) for _ in range(500)]
    table = []
    for s in strengths:
        fs, ds = [], []
        for keys in sets:
            f, r, _ = lag_counts(drifted(seqs, keys, s), 1)
            fs.append(f)
            ds.append(f - r)
        mean = sum(ds) / len(ds)
        sd = math.sqrt(sum((d - mean) ** 2 for d in ds) / (len(ds) - 1))
        table.append({'strength': s, 'mean_F': sum(fs) / len(fs), 'mean_D': mean, 'se_D': sd / math.sqrt(len(ds))})
    chosen = min(table, key=lambda row: (abs(row['mean_D'] - observed['D1']), -row['strength']))
    out['drift_table'] = table
    out['drift_chosen'] = chosen['strength']
    out['drift'] = Counter()
    for _ in range(20):
        out['drift'].update({k: int(v) for k, v in call(drifted(seqs, drift_keys(seqs, rng), chosen['strength']), perms).items()})
    return out


def selftest():
    rng = random.Random(1)
    for _ in range(300):
        seq = [rng.randrange(3) for _ in range(rng.randrange(1, 10))]
        head, middle, end = split(seq)
        assert head + middle + end == seq
        brute = Counter(forward_reverse(head + list(o) + end) for o in set(itertools.permutations(middle)))
        assert brute == arrangement_counts(seq), seq
        exact = {}
        for offset in range(3):
            at, parts = 0, []
            for size in block_lengths(len(middle), offset):
                parts.append(list(itertools.permutations(middle[at:at + size])))
                at += size
            assert at == len(middle)
            orders = list(itertools.product(*parts))
            for order in orders:
                f, r = forward_reverse(head + [x for part in order for x in part] + end)
                exact[f - r] = exact.get(f - r, 0) + 1 / 3 / len(orders)
        got = block_exact(seq)
        assert set(got) == set(exact) and all(abs(got[k] - exact[k]) < 1e-12 for k in got), seq
    assert block_lengths(8, 2) == [2, 3, 3] and block_lengths(8, 0) == [3, 3, 2] and block_lengths(1, 2) == [1]
    assert forward_reverse([1, 0, 2, 1], 2) == (1, 0) and forward_reverse([2, 0, 0, 1], 3) == (0, 1)


def main(data, out):
    selftest()
    result = {}
    for reading, name in READINGS.items():
        paragraphs = load(f'{data}/{name}')
        sizes = [len(split(p['words'])[1]) for p in paragraphs]
        perms = {'block': permutations_for(sizes, True), 'shuffle': permutations_for(sizes, False)}
        entry = {'paragraphs': len(paragraphs), 'lines': sum(len(p['words']) for p in paragraphs)}
        for pair in PAIRS:
            entry['-'.join(pair)] = measure(paragraphs, pair, perms, pair == ('q', 'ch'))
        entry['controls'] = controls(paragraphs, entry['q-ch'], perms)
        result[reading] = entry
    with open(out, 'w') as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
        handle.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
