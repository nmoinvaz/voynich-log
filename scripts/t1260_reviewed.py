"""Recount under the conventions found in the reviewed code, and each one undone alone."""
import argparse
import collections
import hashlib
import json
import math
import random
import re
import sys
from operator import itemgetter
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from t1260_recount import CELLS, HABITS, SHA, columns, gap, p_and_z, test  # noqa: E402

REVIEWED = dict(words='letters', tilde='join', compound=True, oa='full', erun='full',
                final='full', minn=20, shift='group-rest')
UNDO = dict(words='keep', tilde='break', compound=False, oa='prev', erun='prev',
            final='none', minn=1, shift='minus-unplanted')
BENCH = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')


def clean(text, conv):
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', text).replace('<->', '.')
    start, end = '<%>' in text, '<$>' in text
    if conv['tilde'] == 'break':
        text = text.replace('<~>', '.')
    text = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', text)).replace(',', '.')
    if conv['words'] == 'letters':
        words = [w for w in text.split('.') if re.fullmatch('[a-z]+', w)]
    else:
        text = re.sub(r'@\d+;', '?', text.replace("'", ''))
        words = [w for w in re.split(r'[.\s]+', text) if w]
    split = BENCH.findall if conv['compound'] else list
    return [split(w) for w in words], start, end


def load(path, conv):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    heads, loci = {}, collections.defaultdict(list)
    for line in raw.decode('utf-8').splitlines():
        head = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if head:
            heads[head[1]] = dict(re.findall(r'\$(\w)=([^\s>]+)', head[2]))
            continue
        locus = re.match(r'<(f\w+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)', line)
        if locus:
            words, start, end = clean(locus[3], conv)
            if words:
                loci[locus[1]].append((words, start or locus[2] == '@', end))
    return [dict(name=p, hand=v['H'], quire=v['Q'], lines=loci[p])
            for p, v in sorted(heads.items())
            if v.get('I') == 'H' and v.get('L') == 'B' and v.get('H') in ('2', '3', '5') and loci[p]]


def final_classes(pages):
    ends = collections.Counter(w[-1][-1] for p in pages for w, _, _ in p['lines'])
    total = sum(ends.values())
    return sorted(c for c, n in ends.items() if n / total >= 0.03)


def where(n, i):
    return 0 if i == 0 else (2 if i == n - 1 else 1)


def page_counts(lines, classes, conv):
    """Column name -> full context -> [positions, hits]."""
    names = ['o', 'a', 'erun'] + ['final:' + c for c in classes]
    cols = {k: collections.defaultdict(lambda: [0, 0]) for k in names}

    def add(name, key, hit):
        cell = cols[name][key]
        cell[0] += 1
        cell[1] += hit

    for words, start, end in lines:
        for wi, word in enumerate(words):
            padded = ['^'] + word + ['$']
            for k in range(1, len(padded) - 1):
                if conv['oa'] == 'full':
                    key = (start, where(len(words), wi), where(len(word), k - 1),
                           padded[k - 1], padded[k + 1])
                else:
                    key = (padded[k - 1],)
                add('o', key, padded[k] == 'o')
                add('a', key, padded[k] == 'a')
            i = 1
            while i < len(padded) - 1:
                if padded[i] == 'e':
                    j = i
                    while padded[j + 1] == 'e':
                        j += 1
                    key = (padded[i - 1], padded[j + 1]) if conv['erun'] == 'full' \
                        else (padded[i - 1],)
                    add('erun', key, j - i + 1)
                    i = j
                i += 1
        last = words[-1]
        key = (end, last[-2] if len(last) > 1 else '^') if conv['final'] == 'full' else ()
        for c in classes:
            add('final:' + c, key, last[-1] == c)
    return {k: {x: tuple(v) for x, v in col.items()} for k, col in cols.items()}


def backoff(name, conv):
    """Context levels from narrowest to widest, each a function of the full key."""
    every = [lambda k: k, lambda k: ()]
    if name in ('o', 'a') and conv['oa'] == 'full':
        return [every[0], lambda k: (k[3], k[4]), lambda k: (k[3],), every[1]]
    if name.startswith('final') and conv['final'] == 'full':
        return [every[0], lambda k: (k[1],), every[1]]
    return every


def collapse(contexts, level):
    out = {}
    for key, (n, x) in contexts.items():
        cell = out.setdefault(level(key), [0, 0])
        cell[0] += n
        cell[1] += x
    return out


def page_values(counts, conv):
    out = {}
    for name in counts[0]:
        levels = backoff(name, conv)
        own = [[collapse(page[name], f) for f in levels] for page in counts]
        total = [collections.defaultdict(lambda: [0, 0]) for _ in levels]
        for page in own:
            for L, cells in enumerate(page):
                for key, (n, x) in cells.items():
                    total[L][key][0] += n
                    total[L][key][1] += x
        values = []
        for page, mine in zip(counts, own):
            diff, size = 0.0, 0
            for key, (n, x) in page[name].items():
                size += n
                for L, level in enumerate(levels):
                    short = level(key)
                    rest_n = total[L][short][0] - mine[L][short][0]
                    if rest_n >= conv['minn'] or L == len(levels) - 1:
                        rest_x = total[L][short][1] - mine[L][short][1]
                        diff += x - n * rest_x / max(rest_n, 1)
                        break
            values.append(diff / max(size, 1))
        out[name] = values
    return out


def groups(pages):
    two = [i for i, p in enumerate(pages) if p['hand'] == '2']
    other = [i for i, p in enumerate(pages) if p['hand'] != '2']
    return two, other


def score(pages, values, getters):
    two, other = groups(pages)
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
    two, other = groups(pages)
    out = {}
    for name, rows in (('hand2', two), ('hand35', other)):
        for col in counts[0]:
            n = sum(v[0] for i in rows for v in counts[i][col].values())
            x = sum(v[1] for i in rows for v in counts[i][col].values())
            out[f'{name} {col}'] = x / n
    return out


def plant(lines, habit, f, rng):
    out = []
    for words, start, end in lines:
        words = [list(w) for w in words]
        if habit == 'o':
            words = [['a' if g == 'o' and rng.random() < f else g for g in w] for w in words]
        elif habit == 'erun':
            for w, word in enumerate(words):
                new = []
                for i, g in enumerate(word):
                    new.append(g)
                    if g == 'e' and (i + 1 == len(word) or word[i + 1] != 'e') and rng.random() < f:
                        new.append('e')
                words[w] = new
        elif words[-1][-1] != 'm' and rng.random() < f:
            words[-1][-1] = 'm'
        out.append((words, start, end))
    return out


def planted_values(pages, counts, classes, conv, group, habit, f, rng):
    changed = list(counts)
    for i in group:
        changed[i] = page_counts(plant(pages[i]['lines'], habit, f, rng), classes, conv)
    return page_values(changed, conv)


def controls(pages, counts, classes, conv, draws, n_perm, tag, cells):
    n = len(pages)
    base = page_values(counts, conv)
    rng = random.Random(f'{tag}-getters')
    getters = [itemgetter(*rng.sample(range(n), 12)) for _ in range(n_perm)]
    hits = collections.Counter()
    shifts = collections.defaultdict(list)
    for draw in range(draws):
        rng = random.Random(f'{tag}-draw-{draw}')
        group = sorted(rng.sample(range(n), 12))
        order = rng.sample(range(n), n)
        cache = {}
        for habit, f in cells:
            kind = 'o' if habit == 'a' else habit
            if (kind, f) not in cache:
                prng = random.Random(f'{tag}-plant-{draw}-{kind}-{f}')
                cache[kind, f] = planted_values(pages, counts, classes, conv, group, kind, f,
                                                prng) if f else base
            cols = columns(cache[kind, f], habit)
            observed, null = test(cols, group, getters, order)
            hits[habit, f] += p_and_z(observed, null)[0] < 0.01
            if habit != 'final':
                shift = gap(cols[0], group)
                if conv['shift'] == 'minus-unplanted':
                    shift -= gap(base[habit], group)
                shifts[habit, f].append(shift)
    out = {}
    for habit, f in cells:
        cell = dict(hits=hits[habit, f], draws=draws)
        s = shifts.get((habit, f))
        if s:
            mean = sum(s) / len(s)
            cell['shift_mean'] = mean
            cell['shift_sd'] = math.sqrt(sum((v - mean) ** 2 for v in s) / (len(s) - 1))
        out[f'{habit} {f:.2f}'] = cell
    return out


def reviewed_seed_shifts(pages, counts, classes, conv):
    """Planted shift on the reviewed code's own 20 page draws and planting draws."""
    out = {}
    for habit, kind in (('o', 'o'), ('a', 'o'), ('erun', 'erun')):
        total = 0.0
        for d in range(20):
            names = random.Random(520000 + d).sample([p['name'] for p in pages], 12)
            group = [i for i, p in enumerate(pages) if p['name'] in set(names)]
            values = planted_values(pages, counts, classes, conv, group, kind, 0.10,
                                    random.Random(52000 + d))
            total += gap(values[habit], group)
        out[habit] = total / 20
    return out


def build(path, conv):
    pages = load(path, conv)
    classes = final_classes(pages)
    counts = [page_counts(p['lines'], classes, conv) for p in pages]
    return pages, classes, counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=str(Path.home() / 'Source/voynich-log/dl/ivtff/ZL3b-n.txt'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--draws', type=int, default=200)
    args = ap.parse_args()

    rng = random.Random('T1260-score')
    getters = [itemgetter(*rng.sample(range(32), 20)) for _ in range(100_000)]
    pages, classes, counts = build(args.data, REVIEWED)
    assert len(pages) == 32
    result = dict(
        pages=len(pages), lines=sum(len(p['lines']) for p in pages),
        hand_quire=dict(sorted(collections.Counter(
            f"{p['hand']} {p['quire']}" for p in pages).items())),
        classes=classes, raw_rates=raw_rates(pages, counts),
        score=score(pages, page_values(counts, REVIEWED), getters),
        control=controls(pages, counts, classes, REVIEWED, args.draws, 20_000, 'T1260', CELLS),
        reviewed_seed_shifts=reviewed_seed_shifts(pages, counts, classes, REVIEWED),
        variants={})

    cells = [c for c in CELLS if c[1] in (0.0, 0.10)]
    for step, value in UNDO.items():
        conv = dict(REVIEWED, **{step: value})
        p, c, n = build(args.data, conv)
        row = dict(lines=sum(len(x['lines']) for x in p))
        if step != 'shift':
            scored = score(p, page_values(n, conv), getters)
            row['score'] = {h: {k: scored[h][k] for k in ('gap', 'stat', 'p')} for h in HABITS}
        row['control'] = controls(p, n, c, conv, args.draws, 20_000, 'T1260', cells)
        result['variants'][step] = row

    Path(args.out).write_text(json.dumps(result, indent=1, sort_keys=True) + '\n')
    for key in ('pages', 'lines', 'hand_quire', 'classes'):
        print(key, result[key])
    for habit, row in result['score'].items():
        print(f"score {habit}: gap {['%+.5f' % g for g in row['gap']]} stat {row['stat']:.5f} "
              f"p {row['p']:.5f} z {row['z']:+.5f} (se {row['z_se']:.3f})")
    for name, row in result['control'].items():
        extra = (f" shift {row['shift_mean']:+.5f} sd {row['shift_sd']:.5f}"
                 if 'shift_mean' in row else '')
        print(f"control {name}: {row['hits']}/{row['draws']}{extra}")
    print('reviewed-seed shifts', {k: '%+.12f' % v for k, v in
                                   result['reviewed_seed_shifts'].items()})
    for step, row in result['variants'].items():
        gaps = ' '.join(f"{h} {row['score'][h]['gap'][0]:+.5f} p {row['score'][h]['p']:.3f}"
                        for h in ('o', 'a', 'erun')) if 'score' in row else ''
        hits = ' '.join(f"{k}:{v['hits']}" for k, v in row['control'].items()
                        if k.endswith('0.10'))
        print(f"undo {step}: lines {row['lines']} {gaps} | {hits}")


main()
