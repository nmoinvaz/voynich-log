"""Recount herbal B hand habits from the transcription."""
import argparse
import collections
import hashlib
import json
import math
import random
import re
from operator import itemgetter
from pathlib import Path

SHA = 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
HABITS = ('o', 'a', 'erun', 'final')
CELLS = [(h, f) for h in HABITS for f in (0.0, 0.10)] + \
        [(h, f) for h in ('erun', 'final') for f in (0.15, 0.20)]


def clean(text):
    text = text.replace('<->', '.').replace('<~>', '.')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
    text = text.replace('{', '').replace('}', '').replace("'", '')
    text = re.sub(r'@\d+;', '?', text)
    return [w for w in re.split(r'[.,\s]+', text) if w]


def load(path):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    heads, loci = {}, collections.defaultdict(list)
    for line in raw.decode('utf-8').splitlines():
        head = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if head:
            heads[head[1]] = dict(re.findall(r'\$(\w)=(\S+)', head[2]))
            continue
        locus = re.match(r'<(f\w+)\.\w+,[@+=*&~/!]([A-Z])\w>\s+(.*)$', line)
        if locus and locus[2] == 'P':
            words = clean(locus[3])
            if words:
                loci[locus[1]].append(words)
    return [dict(name=p, hand=v['H'], quire=v['Q'], lines=loci[p])
            for p, v in heads.items()
            if v.get('I') == 'H' and v.get('L') == 'B' and loci[p]]


def final_classes(pages):
    ends = collections.Counter(line[-1][-1] for p in pages for line in p['lines'])
    total = sum(ends.values())
    return sorted(c for c, n in ends.items() if n >= 0.03 * total)


def page_counts(lines, classes):
    """Column name -> context -> [positions, hits]."""
    cols = {k: collections.defaultdict(lambda: [0, 0]) for k in ('o', 'a', 'erun')}
    for line in lines:
        for word in line:
            prev = '^'
            for glyph in word:
                for k in ('o', 'a'):
                    cell = cols[k][prev]
                    cell[0] += 1
                    cell[1] += glyph == k
                prev = glyph
            for run in re.finditer('e+', word):
                cell = cols['erun'][word[run.start() - 1] if run.start() else '^']
                cell[0] += 1
                cell[1] += len(run[0])
    for c in classes:
        cols['final:' + c] = {'': [len(lines), sum(line[-1][-1] == c for line in lines)]}
    return {k: {x: tuple(v) for x, v in col.items()} for k, col in cols.items()}


def page_values(counts):
    """Column name -> one value per page: rate minus the other pages' rate in the same context."""
    out = {}
    for col in counts[0]:
        total = collections.defaultdict(lambda: [0, 0])
        for page in counts:
            for ctx, (n, x) in page[col].items():
                total[ctx][0] += n
                total[ctx][1] += x
        all_n = sum(v[0] for v in total.values())
        all_x = sum(v[1] for v in total.values())
        values = []
        for page in counts:
            own_n = sum(v[0] for v in page[col].values())
            own_x = sum(v[1] for v in page[col].values())
            diff = 0.0
            for ctx, (n, x) in page[col].items():
                rest_n, rest_x = total[ctx][0] - n, total[ctx][1] - x
                if not rest_n:
                    rest_n, rest_x = all_n - own_n, all_x - own_x
                diff += x - n * rest_x / rest_n
            values.append(diff / own_n if own_n else 0.0)
        out[col] = values
    return out


def columns(values, habit):
    if habit == 'final':
        return [values[k] for k in sorted(values) if k.startswith('final:')]
    return [values[habit]]


def gap(col, group):
    inside = set(group)
    return (sum(col[i] for i in group) / len(group)
            - sum(v for i, v in enumerate(col) if i not in inside) / (len(col) - len(group)))


def t2_many(cols, getters, size):
    """Summed squared Welch t over the columns, one number per relabeling."""
    stats = [0.0] * len(getters)
    for col in cols:
        n, m = size, len(col) - size
        sq = [v * v for v in col]
        total, total_sq = sum(col), sum(sq)
        for i, get in enumerate(getters):
            s1, q1 = sum(get(col)), sum(get(sq))
            s2, q2 = total - s1, total_sq - q1
            m1, m2 = s1 / n, s2 / m
            var = (q1 - s1 * m1) / (n - 1) / n + (q2 - s2 * m2) / (m - 1) / m
            if var > 0:
                stats[i] += (m1 - m2) * (m1 - m2) / var
    return stats


def test(cols, group, getters, order):
    """Observed statistic and null, with the pages shuffled by `order` under fixed getters."""
    observed = t2_many(cols, [itemgetter(*group)], len(group))[0]
    shuffled = [[col[i] for i in order] for col in cols]
    null = t2_many(shuffled, getters, len(group))
    return observed, null


def p_and_z(observed, null):
    p = (1 + sum(v >= observed - 1e-12 for v in null)) / (len(null) + 1)
    mean = sum(null) / len(null)
    sd = math.sqrt(sum((v - mean) ** 2 for v in null) / len(null))
    return p, (observed - mean) / sd


def score(pages, values, n_perm, seed):
    two = [i for i, p in enumerate(pages) if p['hand'] == '2']
    other = [i for i, p in enumerate(pages) if p['hand'] in ('3', '5')]
    assert len(two) + len(other) == len(pages)
    rng = random.Random(seed)
    getters = [itemgetter(*rng.sample(range(len(pages)), len(two))) for _ in range(n_perm)]
    out = {}
    for habit in HABITS:
        cols = columns(values, habit)
        observed, null = test(cols, two, getters, range(len(pages)))
        p, z = p_and_z(observed, null)
        step = len(null) // 20
        zs = [p_and_z(observed, null[k * step:(k + 1) * step])[1] for k in range(20)]
        mz = sum(zs) / 20
        out[habit] = dict(
            stat=observed, p=p, z=z,
            z_se=math.sqrt(sum((v - mz) ** 2 for v in zs) / 19 / 20),
            gap=[gap(c, two) for c in cols],
            mean_hand2=[sum(c[i] for i in two) / len(two) for c in cols],
            mean_hand35=[sum(c[i] for i in other) / len(other) for c in cols])
    return out


def raw_rates(pages, counts):
    out = {}
    for name, hands in (('hand2', ('2',)), ('hand35', ('3', '5'))):
        for col in counts[0]:
            n = sum(v[0] for p, c in zip(pages, counts) if p['hand'] in hands
                    for v in c[col].values())
            x = sum(v[1] for p, c in zip(pages, counts) if p['hand'] in hands
                    for v in c[col].values())
            out[f'{name} {col}'] = x / n
    return out


def plant(lines, habit, f, rng):
    if habit in ('o', 'a'):
        return [[''.join('a' if g == 'o' and rng.random() < f else g for g in w) for w in line]
                for line in lines]
    if habit == 'erun':
        def longer(run):
            return run[0] + ('e' if rng.random() < f else '')
        return [[re.sub('e+', longer, w) for w in line] for line in lines]
    out = []
    for line in lines:
        last = line[-1]
        if last[-1] != 'm' and rng.random() < f:
            last = last[:-1] + 'm'
        out.append(line[:-1] + [last])
    return out


def controls(pages, counts, classes, draws, n_perm, tag):
    n = len(pages)
    base = page_values(counts)
    rng = random.Random(f'{tag}-getters')
    getters = [itemgetter(*rng.sample(range(n), 12)) for _ in range(n_perm)]
    hits = collections.Counter()
    shifts = collections.defaultdict(list)
    for draw in range(draws):
        rng = random.Random(f'{tag}-draw-{draw}')
        group = sorted(rng.sample(range(n), 12))
        order = rng.sample(range(n), n)
        planted = {}
        for habit, f in CELLS:
            kind = 'o' if habit == 'a' else habit
            if (kind, f) not in planted:
                if f:
                    prng = random.Random(f'{tag}-plant-{draw}-{kind}-{f}')
                    changed = list(counts)
                    for i in group:
                        changed[i] = page_counts(plant(pages[i]['lines'], kind, f, prng), classes)
                    planted[kind, f] = page_values(changed)
                else:
                    planted[kind, f] = base
            values = planted[kind, f]
            cols = columns(values, habit)
            observed, null = test(cols, group, getters, order)
            hits[habit, f] += p_and_z(observed, null)[0] < 0.01
            if habit != 'final':
                shifts[habit, f].append(gap(cols[0], group) - gap(base[habit], group))
    out = {}
    for habit, f in CELLS:
        cell = dict(hits=hits[habit, f], draws=draws)
        s = shifts.get((habit, f))
        if s:
            mean = sum(s) / len(s)
            cell['shift_mean'] = mean
            cell['shift_sd'] = math.sqrt(sum((v - mean) ** 2 for v in s) / (len(s) - 1))
        out[f'{habit} {f:.2f}'] = cell
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=str(Path.home() / 'Source/voynich-log/dl/ivtff/ZL3b-n.txt'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--draws', type=int, default=200)
    args = ap.parse_args()

    pages = load(args.data)
    classes = final_classes(pages)
    counts = [page_counts(p['lines'], classes) for p in pages]
    result = dict(
        pages=len(pages), lines=sum(len(p['lines']) for p in pages),
        hand_quire=dict(sorted(collections.Counter(
            f"{p['hand']} {p['quire']}" for p in pages).items())),
        classes=classes, raw_rates=raw_rates(pages, counts),
        score=score(pages, page_values(counts), 100_000, 'T1260-score'),
        control=controls(pages, counts, classes, args.draws, 20_000, 'T1260'))
    Path(args.out).write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
    for key in ('pages', 'lines', 'hand_quire', 'classes'):
        print(key, result[key])
    for habit, row in result['score'].items():
        print(f"score {habit}: gap {['%+.5f' % g for g in row['gap']]} stat {row['stat']:.4f} "
              f"p {row['p']:.4f} z {row['z']:+.3f} (se {row['z_se']:.3f})")
    for name, row in result['control'].items():
        extra = (f" shift {row['shift_mean']:+.5f} sd {row['shift_sd']:.5f}"
                 if 'shift_mean' in row else '')
        print(f"control {name}: {row['hits']}/{row['draws']}{extra}")


if __name__ == '__main__':
    main()
